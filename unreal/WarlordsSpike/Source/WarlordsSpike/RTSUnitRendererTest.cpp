#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/IConsoleManager.h"
#include "Misc/AutomationTest.h"
#include "RTSUnitClips.h"
#include "RTSUnitRenderer.h"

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

	TestTrue(TEXT("stands"), Choose(*Clips, 0.f, false, nullptr).Clip == Clips->Idle);
	const FPlay Walk = Choose(*Clips, 200.f, false, nullptr);
	TestTrue(TEXT("walks"), Walk.Clip == Clips->Move && Walk.bLoop);
	TestEqual(TEXT("at the clip's own speed"), Walk.Rate, 1.f);
	TestEqual(TEXT("faster steps when faster"), Choose(*Clips, 300.f, true, nullptr).Rate, 1.5f);
	TestTrue(TEXT("never in slow motion"), Choose(*Clips, 25.f, true, nullptr).Rate >= 0.5f);
	TestTrue(TEXT("a nudge does not start a walk"), Choose(*Clips, 20.f, false, nullptr).Clip == Clips->Idle);
	TestTrue(TEXT("slowing down does not end it yet"), Choose(*Clips, 20.f, true, nullptr).Clip == Clips->Move);
	const FPlay Hit = Choose(*Clips, 200.f, true, Attack);
	TestTrue(TEXT("an attack comes first, once"), Hit.Clip == Attack && !Hit.bLoop);
	TestEqual(TEXT("an attack keeps its speed"), Hit.Rate, 1.f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitRendererTest, "Warlords.RTSUnits.Renderer",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitRendererTest::RunTest(const FString&)
{
	const FString Root = TEXT("/Game/Warlords/DwarfInfantry/");
	USkeletalMesh* Body = LoadObject<USkeletalMesh>(nullptr, *(Root + TEXT("SK_DwarfInfantry.SK_DwarfInfantry")));
	USkeletalMesh* Axe = LoadObject<USkeletalMesh>(nullptr, *(Root + TEXT("Gear/axe_t1/SK_DwarfInfantry_axe_t1.SK_DwarfInfantry_axe_t1")));
	UAnimSequence* Idle = LoadObject<UAnimSequence>(nullptr, *(Root + TEXT("Anims/MM_Idle_Dwarf.MM_Idle_Dwarf")));
	UAnimSequence* Walk = LoadObject<UAnimSequence>(nullptr, *(Root + TEXT("Anims/MF_Unarmed_Walk_Fwd_Dwarf.MF_Unarmed_Walk_Fwd_Dwarf")));
	UAnimSequence* Attack = LoadObject<UAnimSequence>(nullptr, *(Root + TEXT("SK_DwarfInfantryDwarfRig_Attack.SK_DwarfInfantryDwarfRig_Attack")));
	if (!TestTrue(TEXT("dwarf content"), Body && Axe && Idle && Walk && Attack))
	{
		return false;
	}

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

	B->SetActorLocation(FVector(500, 300, 0));
	B->GetCharacterMovement()->Velocity = FVector(0, 200, 0);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("body follows its unit"), DrawnAt(Body, B->GetMesh()->GetComponentLocation()));
	TestTrue(TEXT("axe follows its unit"), DrawnAt(Axe, B->GetMesh()->GetComponentLocation()));
	TestTrue(TEXT("walks"), Renderer->Playing(*ClipsOf(B)) == Walk);
	TestTrue(TEXT("the others stand"), Renderer->Playing(*ClipsOf(C)) == Idle);

	// As BP_StrategyUnit does when it interacts.
	C->GetMesh()->PlayAnimation(Attack, false);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("attacks"), Renderer->Playing(*ClipsOf(C)) == Attack);
	C->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	Renderer->Tick(0.05f);
	TestTrue(TEXT("stands again"), Renderer->Playing(*ClipsOf(C)) == Idle);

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
	}

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif
