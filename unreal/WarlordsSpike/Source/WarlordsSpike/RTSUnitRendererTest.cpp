#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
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
