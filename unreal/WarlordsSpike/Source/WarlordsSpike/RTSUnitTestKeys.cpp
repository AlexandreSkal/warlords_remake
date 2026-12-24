#include "RTSUnitTestKeys.h"

#include "Animation/AnimSequence.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Game/WarPlayerController.h"
#include "GameFramework/PlayerController.h"
#include "RTSCameraComponent.h"
#include "RTSUnitClips.h"
#include "UObject/UObjectIterator.h"

namespace
{
	constexpr float LieTime = 2.f;       // seconds dead on the ground
	constexpr float MostWait = 0.4f;     // so a group does not act as one
	constexpr float Braking = 0.3f;      // seconds in which a speed left over is no new order
	constexpr float Moving = 30.f;       // cm/s
}

static ACharacter* CharacterOf(const URTSUnitClips& Unit)
{
	return Cast<ACharacter>(Unit.GetOwner());
}

static void Halt(ACharacter& Character)
{
	if (AController* Controller = Character.GetController())
	{
		Controller->StopMovement(); // its order
	}
	Character.GetCharacterMovement()->StopMovementImmediately();
}

void URTSUnitTestKeys::Start(URTSUnitClips& Unit, EStep Step)
{
	Halt(*CharacterOf(Unit));
	Unit.Action = nullptr;
	Units.RemoveAll([&](const FUnit& Each) { return Each.Clips == &Unit; });
	Units.Add({&Unit, Step, -FMath::FRand() * MostWait});
}

void URTSUnitTestKeys::Attack(URTSUnitClips& Unit)
{
	const int32 Index = Units.IndexOfByPredicate([&](const FUnit& Each) { return Each.Clips == &Unit; });
	if (Index == INDEX_NONE)
	{
		if (Unit.Attack && CharacterOf(Unit))
		{
			Start(Unit, EStep::Attacking);
		}
	}
	else if (Units[Index].Step == EStep::Attacking)
	{
		Unit.Action = nullptr;
		Units.RemoveAt(Index);
	}
}

void URTSUnitTestKeys::Die(URTSUnitClips& Unit)
{
	const FUnit* Busy = Units.FindByPredicate([&](const FUnit& Each) { return Each.Clips == &Unit; });
	if (Unit.Death && CharacterOf(Unit) && (!Busy || Busy->Step == EStep::Attacking))
	{
		Start(Unit, EStep::Dying);
		CharacterOf(Unit)->GetCharacterMovement()->DisableMovement();
	}
}

bool URTSUnitTestKeys::Advance(FUnit& Unit, float DeltaTime)
{
	URTSUnitClips* Clips = Unit.Clips.Get();
	ACharacter* Character = Clips ? CharacterOf(*Clips) : nullptr;
	if (!Character)
	{
		return false;
	}
	Unit.Time += DeltaTime;
	if (Unit.Step == EStep::Attacking && Unit.Time > Braking && Character->GetVelocity().Size2D() > Moving)
	{
		Clips->Action = nullptr;
		return false;
	}
	if (Unit.Step == EStep::Dying && Unit.Time >= Clips->Death->GetPlayLength() + LieTime)
	{
		Unit.Step = EStep::Rising;
		Unit.Time = 0.f;
	}
	else if (Unit.Step == EStep::Rising && (!Clips->GetUp || Unit.Time >= Clips->GetUp->GetPlayLength()))
	{
		Clips->Action = nullptr;
		Halt(*Character); // orders given to the dead are lost
		UCharacterMovementComponent& Movement = *Character->GetCharacterMovement();
		Movement.SetMovementMode(Movement.DefaultLandMovementMode);
		return false;
	}
	if (Unit.Time >= 0.f)
	{
		Clips->Action = Unit.Step == EStep::Attacking ? Clips->Attack : Unit.Step == EStep::Dying ? Clips->Death : Clips->GetUp;
		Clips->bActionLoops = Unit.Step == EStep::Attacking;
	}
	return true;
}

void URTSUnitTestKeys::ReadKeys()
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (Player && Player->IsA<AWarPlayerController>())
	{
		Player = nullptr; // a match has no test keys
	}
	const bool bAttack = Player && Player->WasInputKeyJustPressed(EKeys::One);
	const bool bDie = Player && Player->WasInputKeyJustPressed(EKeys::Two);
	if (!bAttack && !bDie)
	{
		return;
	}
	const TArray<AActor*> Selected = URTSCameraComponent::SelectedUnits(*Player);
	for (TObjectIterator<URTSUnitClips> It; It; ++It)
	{
		if (It->GetWorld() == GetWorld() && It->HasBegunPlay() && (Selected.IsEmpty() || Selected.Contains(It->GetOwner())))
		{
			bDie ? Die(**It) : Attack(**It);
		}
	}
}

void URTSUnitTestKeys::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	ReadKeys();
	for (int32 Index = Units.Num() - 1; Index >= 0; --Index)
	{
		if (!Advance(Units[Index], DeltaTime))
		{
			Units.RemoveAt(Index);
		}
	}
}

TStatId URTSUnitTestKeys::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(URTSUnitTestKeys, STATGROUP_Tickables);
}
