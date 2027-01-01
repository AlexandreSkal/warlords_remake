#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "UObject/Package.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/IConsoleManager.h"
#include "Misc/AutomationTest.h"
#include "RTSUnitClips.h"
#include "RTSUnitMovement.h"
#include "RTSUnitRenderer.h"
#include "RTSUnitTestKeys.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitChoiceTest, "Warlords.RTSUnits.Choice",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitChoiceTest::RunTest(const FString&)
{
	using namespace RTSUnitAnimation;
	URTSUnitClips* Clips = NewObject<URTSUnitClips>();
	Clips->Idle = NewObject<UAnimSequence>();
	Clips->Move = NewObject<UAnimSequence>();
	Clips->MoveSpeed = 200.f;
	UAnimSequence* Attack = NewObject<UAnimSequence>();

	// Two blows that follow each other are one movement (T727).
	Clips->Attack = NewObject<UAnimSequence>();
	Clips->AttackBack = NewObject<UAnimSequence>();
	Clips->BlowBlend = 0.4f;
	TestEqual(TEXT("a blow goes straight into the next"), BlendSeconds(*Clips, Clips->Attack, Clips->AttackBack), 0.f);
	TestEqual(TEXT("and back"), BlendSeconds(*Clips, Clips->AttackBack, Clips->Attack), 0.f);
	TestEqual(TEXT("the first comes from standing"), BlendSeconds(*Clips, Clips->Idle, Clips->Attack), 0.4f);
	TestEqual(TEXT("the last goes back to it"), BlendSeconds(*Clips, Clips->AttackBack, Clips->Idle), 0.4f);
	TestEqual(TEXT("a walk begins as always"), BlendSeconds(*Clips, Clips->Idle, Clips->Move), 0.2f);

	TestTrue(TEXT("stands"), Choose(*Clips, 0.f, nullptr, nullptr).Clip == Clips->Idle);
	const FPlay Walk = Choose(*Clips, 200.f, nullptr, nullptr);
	TestTrue(TEXT("walks"), Walk.Clip == Clips->Move && Walk.bLoop);
	TestEqual(TEXT("at the clip's own speed"), Walk.Rate, 1.f);
	TestEqual(TEXT("faster steps when faster"), Choose(*Clips, 300.f, Clips->Move, nullptr).Rate, 1.5f);
	TestTrue(TEXT("never in slow motion"), Choose(*Clips, 25.f, Clips->Move, nullptr).Rate >= 0.5f);
	TestTrue(TEXT("a nudge does not start a walk"), Choose(*Clips, 20.f, nullptr, nullptr).Clip == Clips->Idle);
	TestTrue(TEXT("slowing down does not end it yet"), Choose(*Clips, 20.f, Clips->Move, nullptr).Clip == Clips->Move);
	// Two ways to move (T189): 100 and 400 meet at 200.
	Clips->MoveSpeed = 100.f;
	Clips->MoveFast = NewObject<UAnimSequence>();
	Clips->MoveFastSpeed = 400.f;
	TestTrue(TEXT("walks when slow"), Choose(*Clips, 150.f, nullptr, nullptr).Clip == Clips->Move);
	const FPlay Run = Choose(*Clips, 300.f, nullptr, nullptr);
	TestTrue(TEXT("runs when fast"), Run.Clip == Clips->MoveFast && Run.bLoop);
	TestEqual(TEXT("at the speed of the run"), Run.Rate, 0.75f);
	TestTrue(TEXT("a little faster does not end the walk"), Choose(*Clips, 210.f, Clips->Move, nullptr).Clip == Clips->Move);
	TestTrue(TEXT("a little slower does not end the run"), Choose(*Clips, 190.f, Clips->MoveFast, nullptr).Clip == Clips->MoveFast);
	TestTrue(TEXT("a slow run becomes a walk"), Choose(*Clips, 120.f, Clips->MoveFast, nullptr).Clip == Clips->Move);
	TestTrue(TEXT("a runner that stops does not flicker"), Choose(*Clips, 20.f, Clips->MoveFast, nullptr).Clip == Clips->Move);
	Clips->MoveFast = nullptr;
	Clips->MoveSpeed = 200.f;
	const FPlay Hit = Choose(*Clips, 200.f, Clips->Move, Attack);
	TestTrue(TEXT("an attack comes first, once"), Hit.Clip == Attack && !Hit.bLoop);
	TestEqual(TEXT("an attack keeps its speed"), Hit.Rate, 1.f);
	Clips->Action = NewObject<UAnimSequence>();
	TestTrue(TEXT("an order comes before all"), Choose(*Clips, 200.f, Clips->Move, Attack).Clip == Clips->Action);
	TestFalse(TEXT("once"), Choose(*Clips, 0.f, nullptr, nullptr).bLoop);
	Clips->bActionLoops = true;
	TestTrue(TEXT("or on and on"), Choose(*Clips, 0.f, nullptr, nullptr).bLoop);
	return true;
}

static UAnimSequence* Clip(const TCHAR* Name)
{
	return LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/Warlords/DwarfRunner/A_DwarfRunner_%s.A_DwarfRunner_%s"), Name, Name));
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitRendererTest, "Warlords.RTSUnits.Renderer",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitRendererTest::RunTest(const FString&)
{
	USkeletalMesh* Body = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Warlords/DwarfRunner/SK_DwarfRunner.SK_DwarfRunner"));
	UAnimSequence* Idle = Clip(TEXT("Idle"));
	UAnimSequence* Walk = Clip(TEXT("Walk"));
	UAnimSequence* Attack = Clip(TEXT("Attack"));
	UAnimSequence* Stretch = Clip(TEXT("IdleStretch"));
	if (!TestTrue(TEXT("Runner content"), Body && Idle && Walk && Attack && Stretch))
	{
		return false;
	}
	// A light unit is one mesh; a hero's loose gear is a second one.
	USkeletalMesh* Axe = DuplicateObject<USkeletalMesh>(Body, GetTransientPackage(), TEXT("Axe"));

	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	World->GetWorldSettings()->NotifyBeginPlay(); // a world without a game mode does not start its actors
	URTSUnitRenderer* Renderer = World->GetSubsystem<URTSUnitRenderer>();
	const auto Tick = [&] { World->Tick(LEVELTICK_All, 0.05f); Renderer->Tick(0.05f); };
	const auto Spawn = [&](double X)
	{
		ACharacter* Unit = World->SpawnActorDeferred<ACharacter>(ACharacter::StaticClass(), FTransform(FVector(X, 0, 0)));
		Unit->GetCharacterMovement()->GravityScale = 0.f;
		Unit->GetMesh()->SetSkeletalMeshAsset(Body);
		USkeletalMeshComponent* Weapon = NewObject<USkeletalMeshComponent>(Unit, TEXT("Weapon"));
		Weapon->SetupAttachment(Unit->GetMesh());
		Weapon->SetSkeletalMeshAsset(Axe);
		Weapon->RegisterComponent();
		Unit->AddInstanceComponent(Weapon);
		URTSUnitClips* Clips = NewObject<URTSUnitClips>(Unit, TEXT("Clips"));
		Clips->Idle = Idle;
		Clips->Move = Walk;
		Clips->RegisterComponent();
		Unit->AddInstanceComponent(Clips);
		Unit->FinishSpawning(FTransform(FVector(X, 0, 0)));
		return Unit;
	};
	const auto ClipsOf = [](const ACharacter* Unit) { return Unit->FindComponentByClass<URTSUnitClips>(); };
	const auto DrawnAt = [&](const USkeletalMesh* Mesh, const FVector& At)
	{
		const UInstancedSkinnedMeshComponent* Drawn = Renderer->Drawn(Mesh);
		for (int32 Index = 0; Drawn && Index < Drawn->GetInstanceCount(); ++Index)
		{
			FTransform Transform;
			if (Drawn->GetInstanceTransform(Drawn->GetInstanceId(Index), Transform, true) && Transform.GetLocation().Equals(At, 1.0))
			{
				return true;
			}
		}
		return false;
	};

	ACharacter* A = Spawn(0);
	ACharacter* B = Spawn(500);
	ACharacter* C = Spawn(1000);
	Tick();
	TestEqual(TEXT("one body per unit"), Renderer->Num(Body), 3);
	TestEqual(TEXT("one axe per unit"), Renderer->Num(Axe), 3);
	TestFalse(TEXT("own mesh hidden"), B->GetMesh()->IsVisible());
	// Where its chest is, for what strikes it there: the own mesh is not posed and cannot tell (T691).
	FVector Chest = FVector::ZeroVector;
	TestTrue(TEXT("its chest is known"), Renderer->Chest(*B, Chest));
	const FVector Off = Chest - B->GetMesh()->GetComponentLocation();
	TestTrue(FString(TEXT("over its feet, at the height of a dwarf: ")) + Off.ToString(), Off.Size2D() < 60.0 && Off.Z > 50.0 && Off.Z < 170.0);
	const double Began = FPlatformTime::Seconds();
	for (int32 Index = 0; Index < 1000; ++Index)
	{
		Renderer->Chest(*B, Chest);
	}
	const double Each = (FPlatformTime::Seconds() - Began) * 1000.0; // of 1000: microseconds
	TestTrue(FString::Printf(TEXT("asked once for each strike, it costs a battle nothing: %.1f microseconds"), Each * 1.0), Each < 50.0);
	AddInfo(FString::Printf(TEXT("chest: %.1f microseconds, at %s"), Each, *Off.ToString()));
	TestFalse(TEXT("own mesh not posed"), B->GetMesh()->IsComponentTickEnabled());
	TestFalse(TEXT("no physics bodies dragged along"), B->GetMesh()->IsCollisionEnabled());
	TestTrue(TEXT("still found by its capsule"), B->GetCapsuleComponent()->IsQueryCollisionEnabled());
	TestTrue(TEXT("stands"), Renderer->Playing(*ClipsOf(B)) == Idle);
	if (const UInstancedSkinnedMeshComponent* Drawn = Renderer->Drawn(Body))
	{
		TestTrue(TEXT("gets the unit light"), Drawn->LightingChannels.bChannel1);
		TestTrue(TEXT("animated on the GPU"), Drawn->GetTransformProvider() && Drawn->GetTransformProvider()->IsEnabled());
	}

	// Most of an army stands: the meshes of a standing unit are looked at now and then, not in every frame (T368).
	{
		Tick();
		int32 Looked = 0;
		for (int32 i = 0; i < 8; ++i)
		{
			Renderer->Tick(0.05f);
			Looked += Renderer->Looked();
		}
		TestEqual(TEXT("three standing units, eight frames: each looked at once"), Looked, 3);
		A->SetActorLocation(FVector(0, 50, 0));
		Renderer->Tick(0.05f);
		TestTrue(TEXT("one that moved is looked at in that frame"), Renderer->Looked() >= 1 && DrawnAt(Body, A->GetMesh()->GetComponentLocation()));
		A->SetActorLocation(FVector(0, 0, 0));
		Renderer->Tick(0.05f);
		Renderer->Tick(0.05f);
		// Something else moved a mesh on a unit that stands.
		USkeletalMeshComponent* Weapon = nullptr;
		A->ForEachComponent<USkeletalMeshComponent>(false, [&](USkeletalMeshComponent* Each) { Weapon = Each != A->GetMesh() ? Each : Weapon; });
		const FVector Before = Weapon->GetRelativeLocation();
		Weapon->SetRelativeLocation(Before + FVector(0, 0, 70));
		bool bFollowed = false;
		for (int32 i = 0; i < 8 && !bFollowed; ++i)
		{
			Renderer->Tick(0.05f);
			bFollowed = DrawnAt(Axe, Weapon->GetComponentLocation());
		}
		TestTrue(TEXT("a mesh moved on a standing unit is drawn there within eight frames"), bFollowed);
		Weapon->SetRelativeLocation(Before);
		for (int32 i = 0; i < 9; ++i)
		{
			Renderer->Tick(0.05f);
		}
	}

	// One batch for all sides: the colour of the cloth goes with each instance (T278).
	const FLinearColor Red(0.2f, 0.03f, 0.02f);
	const auto Wearing = [&](const USkeletalMesh* Mesh, const FLinearColor& Cloth)
	{
		const UInstancedSkinnedMeshComponent* Drawn = Renderer->Drawn(Mesh);
		int32 Count = 0;
		for (int32 Index = 0; Drawn && Drawn->GetNumCustomDataFloats() == 3 && Index < Drawn->GetInstanceCount(); ++Index)
		{
			float Data[3];
			Count += Drawn->GetCustomData(Drawn->GetInstanceId(Index), MakeArrayView(Data)) && FLinearColor(Data[0], Data[1], Data[2]).Equals(Cloth, 0.001f);
		}
		return Count;
	};
	const FLinearColor Usual = ClipsOf(A)->GetCloth();
	TestEqual(TEXT("all begin in the usual cloth"), Wearing(Body, Usual), 3);
	ClipsOf(B)->SetCloth(Red);
	TestEqual(TEXT("one is dyed"), Wearing(Body, Red), 1);
	TestEqual(TEXT("with its gear"), Wearing(Axe, Red), 1);
	TestEqual(TEXT("the others are not"), Wearing(Body, Usual), 2);
	const TArray<float>& Own = B->GetMesh()->GetCustomPrimitiveData().Data;
	TestTrue(TEXT("its own mesh too"), Own.Num() >= 3 && FLinearColor(Own[0], Own[1], Own[2]).Equals(Red, 0.001f));

	B->SetActorLocation(FVector(500, 300, 0));
	B->GetCharacterMovement()->Velocity = FVector(0, 200, 0);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("body follows its unit"), DrawnAt(Body, B->GetMesh()->GetComponentLocation()));
	TestTrue(TEXT("axe follows its unit"), DrawnAt(Axe, B->GetMesh()->GetComponentLocation()));
	const auto Size = [&]
	{
		const UInstancedSkinnedMeshComponent* Drawn = Renderer->Drawn(Body);
		double Least = 1.0;
		for (int32 Index = 0; Drawn && Index < Drawn->GetInstanceCount(); ++Index)
		{
			FTransform Transform;
			Drawn->GetInstanceTransform(Drawn->GetInstanceId(Index), Transform, true);
			Least = FMath::Min(Least, Transform.GetScale3D().GetMax());
		}
		return Least;
	};
	ClipsOf(B)->bUnseen = true;
	Renderer->Tick(0.05f);
	TestEqual(TEXT("in the fog of war nothing of it is drawn"), Size(), 0.0);
	ClipsOf(B)->bUnseen = false;
	Renderer->Tick(0.05f);
	TestTrue(TEXT("seen again it is"), Size() > 0.5 && DrawnAt(Body, B->GetMesh()->GetComponentLocation()));
	TestTrue(TEXT("walks"), Renderer->Playing(*ClipsOf(B)) == Walk);
	TestTrue(TEXT("the others stand"), Renderer->Playing(*ClipsOf(C)) == Idle);

	// As BP_StrategyUnit does when it interacts.
	C->GetMesh()->PlayAnimation(Attack, false);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("attacks"), Renderer->Playing(*ClipsOf(C)) == Attack);
	C->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("stands again"), Renderer->Playing(*ClipsOf(C)) == Idle);

	// Now and then a standing unit stretches, once.
	ClipsOf(C)->IdleExtra = Stretch;
	const auto Until = [&](const UAnimSequence* Wanted, float Most)
	{
		float Time = 0.f;
		for (; Time < Most && Renderer->Playing(*ClipsOf(C)) != Wanted; Time += 0.05f)
		{
			Renderer->Tick(0.05f);
		}
		return Time;
	};
	TestTrue(TEXT("stretches after a while"), Until(Stretch, 20.f) < 20.f);
	TestEqual(TEXT("once, whole"), Until(Idle, 20.f), Stretch->GetPlayLength(), 0.15f);
	Until(Stretch, 20.f);
	C->GetCharacterMovement()->Velocity = FVector(0, 200, 0);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("a move ends the stretch"), Renderer->Playing(*ClipsOf(C)) == Walk);
	C->GetCharacterMovement()->Velocity = FVector::ZeroVector;
	Renderer->Tick(0.05f);
	TestTrue(TEXT("and it does not go on after"), Renderer->Playing(*ClipsOf(C)) == Idle);
	ClipsOf(C)->IdleExtra = nullptr;

	const FVector Last = C->GetMesh()->GetComponentLocation();
	A->Destroy();
	Renderer->Tick(0.05f);
	TestEqual(TEXT("a dead unit is gone"), Renderer->Num(Body), 2);
	TestTrue(TEXT("the last one keeps its place"), DrawnAt(Body, Last));

	IConsoleVariable* Switch = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.GpuUnits"));
	if (TestNotNull(TEXT("switch"), Switch))
	{
		Switch->Set(0);
		Renderer->Tick(0.05f);
		TestEqual(TEXT("off: nothing on the GPU"), Renderer->Num(Body), 0);
		TestTrue(TEXT("off: own mesh back"), B->GetMesh()->IsVisible() && B->GetMesh()->IsComponentTickEnabled());
		TestTrue(TEXT("off: own bodies back"), B->GetMesh()->IsCollisionEnabled());
		Switch->Set(1);
		Renderer->Tick(0.05f);
		TestEqual(TEXT("on again"), Renderer->Num(Body), 2);
		TestFalse(TEXT("on again: own mesh hidden"), B->GetMesh()->IsVisible());
		TestEqual(TEXT("on again: still dyed"), Wearing(Body, Red), 1);
	}

	// A unit that walks by URTSUnitMovement is drawn where it is, not where its actor still stands.
	{
		URTSUnitMovement* Army = World->GetSubsystem<URTSUnitMovement>();
		ACharacter* Walker = Spawn(3000);
		Walker->SpawnDefaultController();
		Walker->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
		Walker->GetCharacterMovement()->MaxWalkSpeed = 300.f;
		Renderer->Tick(0.05f);
		const FVector Offset = Walker->GetMesh()->GetComponentLocation() - Walker->GetActorLocation();
		TestTrue(TEXT("it takes a way of its own"), Army->Walk(*Walker, FVector(3000, 900, 0), 5.f, false) == ERTSWalk::Walking);
		int32 DrawnThere = 0;
		double Behind = 0.0;
		for (int32 i = 0; i < 20; ++i)
		{
			Army->Tick(0.05f);
			Renderer->Tick(0.05f);
			DrawnThere += DrawnAt(Body, URTSUnitMovement::Where(*Walker) + Offset) && DrawnAt(Axe, URTSUnitMovement::Where(*Walker) + Offset);
			Behind = FMath::Max(Behind, FVector::Dist2D(URTSUnitMovement::Where(*Walker), Walker->GetActorLocation()));
		}
		TestTrue(FString::Printf(TEXT("its actor is behind it: %.0f cm"), Behind), Behind > 10.0);
		TestEqual(TEXT("in every frame it is drawn where it is"), DrawnThere, 20);
	}

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitRestTest, "Warlords.RTSUnits.Rest",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitRestTest::RunTest(const FString&)
{
	// Six wheels, more of the machine behind its middle than before it, as the Battering Ram.
	const TArray<FVector2D> Wheels = {{72, 71}, {72, -71}, {-4, 71}, {-4, -71}, {-153, 71}, {-153, -71}};
	const auto On = [&](TFunctionRef<double(const FVector2D&)> Height)
	{
		TArray<FVector> Ground;
		for (const FVector2D& Each : Wheels) { Ground.Add(FVector(Each, Height(Each))); }
		return Ground;
	};
	FRTSUnitRest Rest;
	TestTrue(TEXT("an even slope"), FRTSUnitRest::On(On([](const FVector2D& P) { return 40.0 + 0.3 * P.X - 0.1 * P.Y; }), Rest));
	TestTrue(TEXT("is followed as it is"), Rest.Slope.Equals(FVector2D(0.3, -0.1), 1.e-6) && FMath::IsNearlyEqual(Rest.Height, 40.0, 1.e-6));
	const FVector Forward = Rest.Lean().RotateVector(FVector::ForwardVector);
	TestTrue(TEXT("its nose goes up with it"), FMath::IsNearlyEqual(Forward.Z / Forward.Size2D(), 0.3, 0.02));
	const TArray<FVector> Hump = On([](const FVector2D& P) { return FMath::Abs(P.X + 4) < 1 ? 20.0 : 0.0; });
	TestTrue(TEXT("over a hump"), FRTSUnitRest::On(Hump, Rest));
	double Deepest = 0.0, Highest = 0.0;
	for (const FVector& Each : Hump)
	{
		Deepest = FMath::Max(Deepest, Each.Z - Rest.At(FVector2D(Each)));
		Highest = FMath::Max(Highest, Rest.At(FVector2D(Each)) - Each.Z);
	}
	TestTrue(FString::Printf(TEXT("no wheel is deep in it or far above it: %.0f, %.0f"), Deepest, Highest), Deepest < 10.0 && Highest < 20.0);
	TestFalse(TEXT("one side alone says nothing"), FRTSUnitRest::On(TArray<FVector>{{72, 71, 0}, {-4, 71, 5}, {-153, 71, 0}}, Rest));

	USkeletalMesh* Body = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Warlords/DwarfRunner/SK_DwarfRunner.SK_DwarfRunner"));
	UAnimSequence* Idle = Clip(TEXT("Idle"));
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (!TestTrue(TEXT("Runner content"), Body && Idle && Cube))
	{
		return false;
	}
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	World->GetWorldSettings()->NotifyBeginPlay();
	URTSUnitRenderer* Renderer = World->GetSubsystem<URTSUnitRenderer>();
	// Ground that rises 15 degrees along X, its surface through the origin.
	const FRotator Rise(15.f, 0.f, 0.f);
	AStaticMeshActor* Hill = World->SpawnActor<AStaticMeshActor>(Rise.RotateVector(FVector(0, 0, -50)), Rise);
	Hill->SetMobility(EComponentMobility::Movable);
	Hill->GetStaticMeshComponent()->SetStaticMesh(Cube);
	Hill->SetActorScale3D(FVector(100, 100, 1));
	const auto Spawn = [&](double X, double Y, double Yaw, bool bMachine)
	{
		const FTransform At(FRotator(0, Yaw, 0), FVector(X, Y, X * FMath::Tan(FMath::DegreesToRadians(15.0)) + 88.0));
		ACharacter* Unit = World->SpawnActorDeferred<ACharacter>(ACharacter::StaticClass(), At);
		Unit->GetCharacterMovement()->GravityScale = 0.f;
		Unit->GetMesh()->SetSkeletalMeshAsset(Body);
		Unit->GetMesh()->SetRelativeLocation(FVector(0, 0, -88));
		URTSUnitClips* Clips = NewObject<URTSUnitClips>(Unit, TEXT("Clips"));
		Clips->Idle = Idle;
		if (bMachine)
		{
			Clips->Wheels = Wheels;
		}
		Clips->RegisterComponent();
		Unit->AddInstanceComponent(Clips);
		Unit->FinishSpawning(At);
		return Unit;
	};
	const auto Drawn = [&](const ACharacter* Unit)
	{
		const UInstancedSkinnedMeshComponent* All = Renderer->Drawn(Body);
		FTransform Best = FTransform::Identity, Each;
		double Least = MAX_dbl;
		for (int32 Index = 0; All && Index < All->GetInstanceCount(); ++Index)
		{
			if (All->GetInstanceTransform(All->GetInstanceId(Index), Each, true) && FVector::Dist(Each.GetLocation(), Unit->GetActorLocation()) < Least)
			{
				Least = FVector::Dist(Each.GetLocation(), Unit->GetActorLocation());
				Best = Each;
			}
		}
		return Best;
	};
	const auto Off = [&](const ACharacter* Unit) // the wheel that is farthest from the ground
	{
		const FTransform At = Drawn(Unit);
		double Most = 0.0;
		for (const FVector2D& Each : Wheels)
		{
			const FVector P = At.TransformPosition(FVector(Each, 0.0));
			Most = FMath::Max(Most, FMath::Abs(P.Z - P.X * FMath::Tan(FMath::DegreesToRadians(15.0))));
		}
		return Most;
	};
	ACharacter* Man = Spawn(-1000, 0, 0, false);
	ACharacter* Machine = Spawn(0, 0, 0, true);
	ACharacter* Across = Spawn(0, 1500, 90, true);
	World->Tick(LEVELTICK_All, 0.05f);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("a man stands upright on a slope"), Drawn(Man).GetUnitAxis(EAxis::Z).Equals(FVector::UpVector, 0.001));
	TestTrue(FString::Printf(TEXT("a machine has its wheels on it: %.1f cm"), Off(Machine)), Off(Machine) < 3.0);
	TestTrue(FString::Printf(TEXT("also across it: %.1f cm"), Off(Across)), Off(Across) < 3.0);
	double Worst = 0.0;
	for (int32 i = 0; i < 30; ++i)
	{
		const double X = i * 14.0;
		Machine->SetActorLocation(FVector(X, 0, X * FMath::Tan(FMath::DegreesToRadians(15.0)) + 88.0));
		Renderer->Tick(0.05f);
		Worst = FMath::Max(Worst, Off(Machine));
	}
	TestTrue(FString::Printf(TEXT("and while it rolls uphill: %.1f cm"), Worst), Worst < 3.0);
	Machine->SetActorRotation(FRotator(0, 180, 0));
	Renderer->Tick(0.05f);
	for (int32 i = 0; i < 40; ++i) { Renderer->Tick(0.05f); }
	TestTrue(FString::Printf(TEXT("turned round it settles again: %.1f cm"), Off(Machine)), Off(Machine) < 3.0);
	TestTrue(TEXT("its nose down now"), Drawn(Machine).GetUnitAxis(EAxis::X).Z < -0.2);

	// A large body falls: it leans with the ground as it goes down, not in one step, and stands upright again when it gets up (T678).
	URTSUnitClips* Mans = Man->FindComponentByClass<URTSUnitClips>();
	UAnimSequence* Death = Clip(TEXT("Death"));
	const auto Upright = [&] { return Drawn(Man).GetUnitAxis(EAxis::Z).Equals(FVector::UpVector, 0.001); };
	const auto For = [&](int32 Frames) { for (int32 i = 0; i < Frames; ++i) { Renderer->Tick(0.05f); } };
	Mans->Death = Death;
	Mans->Action = Death;
	For(20);
	TestTrue(TEXT("without a word about it a dead man stays level"), Upright());
	Mans->Action = nullptr;
	Mans->Lies = Wheels;
	For(20);
	TestTrue(TEXT("alive he stands upright with it too"), Upright());
	Mans->Action = Death;
	double Last = 1.0, Step = 0.0;
	for (int32 i = 0; i < 60; ++i)
	{
		Renderer->Tick(0.05f);
		const double Z = FMath::Acos(FMath::Min(1.0, Drawn(Man).GetUnitAxis(EAxis::Z).Z));
		Step = FMath::Max(Step, i ? FMath::Abs(Z - Last) : Z);
		Last = Z;
	}
	TestTrue(FString::Printf(TEXT("dead he lies on the slope: %.1f cm"), Off(Man)), Off(Man) < 3.0);
	TestTrue(FString::Printf(TEXT("and got there softly: %.1f degrees in a frame"), FMath::RadiansToDegrees(Step)), FMath::RadiansToDegrees(Step) < 4.0);
	Mans->Action = nullptr;
	For(20);
	TestTrue(TEXT("up again he is upright"), Upright());

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitLiftTest, "Warlords.RTSUnits.Lift",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitLiftTest::RunTest(const FString&)
{
	USkeletalMesh* Body = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Warlords/DwarfRunner/SK_DwarfRunner.SK_DwarfRunner"));
	UAnimSequence* Idle = Clip(TEXT("Idle"));
	UAnimSequence* Attack = Clip(TEXT("Attack"));
	UAnimSequence* Death = Clip(TEXT("Death"));
	if (!TestTrue(TEXT("Runner content"), Body && Idle && Attack && Death))
	{
		return false;
	}
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	World->GetWorldSettings()->NotifyBeginPlay();
	URTSUnitRenderer* Renderer = World->GetSubsystem<URTSUnitRenderer>();
	const FTransform At(FVector(0, 0, 88));
	ACharacter* Unit = World->SpawnActorDeferred<ACharacter>(ACharacter::StaticClass(), At);
	Unit->GetCharacterMovement()->GravityScale = 0.f;
	Unit->GetMesh()->SetSkeletalMeshAsset(Body);
	Unit->GetMesh()->SetRelativeLocation(FVector(0, 0, -88));
	URTSUnitClips* Clips = NewObject<URTSUnitClips>(Unit, TEXT("Clips"));
	Clips->Idle = Idle;
	Clips->Attack = Attack;
	Clips->Death = Death;
	Clips->Lift = 70.f;
	Clips->RegisterComponent();
	Unit->AddInstanceComponent(Clips);
	Unit->FinishSpawning(At);
	const auto High = [&]
	{
		const UInstancedSkinnedMeshComponent* All = Renderer->Drawn(Body);
		FTransform Each = FTransform::Identity;
		return All && All->GetInstanceTransform(All->GetInstanceId(0), Each, true) ? Each.GetLocation().Z : -1.0;
	};
	double Step = 0.0, Low = 0.0, Last = 0.0;
	const auto For = [&](float Seconds)
	{
		Low = Last = High();
		Step = 0.0;
		for (float Time = 0.f; Time < Seconds; Time += 0.02f)
		{
			World->Tick(LEVELTICK_All, 0.02f); // the renderer too
			Step = FMath::Max(Step, FMath::Abs(High() - Last));
			Last = High();
			Low = FMath::Min(Low, Last);
		}
	};
	For(0.1f);
	TestTrue(FString::Printf(TEXT("hangs higher than its clips: %.0f cm"), High()), FMath::IsNearlyEqual(High(), 70.0, 14.5));
	FVector Chest;
	TestTrue(TEXT("its chest is known"), Renderer->Chest(*Unit, Chest));
	Clips->Lift = 0.f;
	For(1.f);
	FVector Lower;
	Renderer->Chest(*Unit, Lower);
	TestTrue(FString::Printf(TEXT("its chest is as much higher: %.0f"), Chest.Z - Lower.Z), FMath::IsNearlyEqual(Chest.Z - Lower.Z, 70.0, 26.0)); // it breathes
	Clips->Lift = 70.f;
	For(1.f);
	Clips->Action = Attack;
	For(Attack->GetPlayLength() * 0.99f);
	TestTrue(FString::Printf(TEXT("comes down to strike: %.0f cm"), Low), Low < 8.0);
	TestTrue(FString::Printf(TEXT("and is up again after the blow: %.0f cm"), High()), High() > 48.0);
	TestTrue(FString::Printf(TEXT("softly: %.1f cm in a frame"), Step), Step < 7.0);
	Clips->Action = Death;
	For(Death->GetPlayLength());
	TestTrue(FString::Printf(TEXT("dead it lies on the ground: %.1f cm"), High()), FMath::IsNearlyZero(High(), 0.1));
	TestTrue(FString::Printf(TEXT("and fell there: %.1f cm in a frame"), Step), Step < 7.0);

	// Those of the game, as gpu_units.py made them.
	for (const TCHAR* Name : {TEXT("Griffon"), TEXT("Eagle"), TEXT("Harpy"), TEXT("GiantBat"), TEXT("Firebat")})
	{
		UClass* Kind = LoadObject<UClass>(nullptr, *FString::Printf(TEXT("/Game/Warlords/%s/BP_%sUnit.BP_%sUnit_C"), Name, Name, Name));
		const ACharacter* Flier = Kind ? World->SpawnActor<ACharacter>(Kind, FVector(3000, 0, 500), FRotator::ZeroRotator) : nullptr;
		const URTSUnitClips* Its = Flier ? Flier->FindComponentByClass<URTSUnitClips>() : nullptr;
		if (TestTrue(FString::Printf(TEXT("%s"), Name), Its != nullptr))
		{
			TestTrue(FString::Printf(TEXT("%s is lifted: %.0f"), Name, Its->Lift), Its->Lift > 0.f);
			TestEqual(FString::Printf(TEXT("%s stands on the foot of its capsule"), Name), float(Flier->GetMesh()->GetRelativeLocation().Z), -Flier->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight());
		}
	}

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitTestKeysTest, "Warlords.RTSUnits.TestKeys",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitTestKeysTest::RunTest(const FString&)
{
	UAnimSequence* Death = Clip(TEXT("Death"));
	UAnimSequence* GetUp = Clip(TEXT("GetUp"));
	if (!TestTrue(TEXT("Runner content"), Death && GetUp))
	{
		return false;
	}
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	URTSUnitTestKeys* Keys = World->GetSubsystem<URTSUnitTestKeys>();
	ACharacter* Unit = World->SpawnActor<ACharacter>();
	UCharacterMovementComponent* Movement = Unit->GetCharacterMovement();
	Movement->DefaultLandMovementMode = MOVE_Flying; // the others need a ground
	Movement->SetMovementMode(MOVE_Flying);
	URTSUnitClips* Clips = NewObject<URTSUnitClips>(Unit);
	Clips->Attack = Clip(TEXT("Attack"));
	Clips->Death = Death;
	Clips->GetUp = GetUp;
	const auto Pass = [&](float Seconds) { for (float Time = 0.f; Time < Seconds; Time += 0.05f) { Keys->Tick(0.05f); } };
	constexpr float Late = 0.5f; // units do not all start in the same frame

	Movement->Velocity = FVector(400, 0, 0);
	Keys->Attack(*Clips);
	TestTrue(TEXT("stops to attack"), Movement->Velocity.IsZero());
	Pass(Late);
	TestTrue(TEXT("attacks"), Clips->Action == Clips->Attack && Clips->bActionLoops);
	Pass(5.f);
	TestTrue(TEXT("goes on attacking"), Clips->Action == Clips->Attack);
	Movement->Velocity = FVector(400, 0, 0);
	Pass(0.05f);
	TestNull(TEXT("a move order ends it"), Clips->Action.Get());
	Keys->Attack(*Clips);
	Pass(Late);
	Keys->Attack(*Clips);
	Pass(0.05f);
	TestNull(TEXT("so does the key again"), Clips->Action.Get());

	Keys->Attack(*Clips);
	Pass(Late);
	Keys->Die(*Clips);
	Pass(Late);
	TestTrue(TEXT("dies, once"), Clips->Action == Death && !Clips->bActionLoops);
	TestEqual(TEXT("cannot move"), Movement->MovementMode.GetValue(), MOVE_None);
	Keys->Attack(*Clips);
	Keys->Die(*Clips);
	Pass(Death->GetPlayLength() - Late + 1.8f);
	TestTrue(TEXT("lies there, whatever is pressed"), Clips->Action == Death);
	Pass(Late + 0.3f);
	TestTrue(TEXT("gets up after two seconds"), Clips->Action == GetUp && !Clips->bActionLoops);
	TestEqual(TEXT("not walking yet"), Movement->MovementMode.GetValue(), MOVE_None);
	Pass(GetUp->GetPlayLength() + 0.1f);
	TestNull(TEXT("stands again"), Clips->Action.Get());
	TestEqual(TEXT("moves again"), Movement->MovementMode.GetValue(), MOVE_Flying);

	Clips->GetUp = nullptr;
	Keys->Die(*Clips);
	Pass(Late);
	TestTrue(TEXT("dies without a clip to get up"), Clips->Action == Death);
	Pass(Death->GetPlayLength() + 2.f + 0.1f);
	TestNull(TEXT("and just stands again"), Clips->Action.Get());
	TestEqual(TEXT("and moves"), Movement->MovementMode.GetValue(), MOVE_Flying);

	Clips->Death = nullptr;
	Keys->Die(*Clips);
	Pass(Late);
	TestNull(TEXT("a unit without the clip ignores the key"), Clips->Action.Get());

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif
