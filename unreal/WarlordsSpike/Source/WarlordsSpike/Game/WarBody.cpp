#include "Game/WarBody.h"

#include "Engine/World.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"
#include "RTSUnitMovement.h"

UWarBody::UWarBody()
{
	SetIsReplicatedByDefault(true);
}

void UWarBody::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWarBody, Type);
	DOREPLIFETIME(UWarBody, Hits);
	DOREPLIFETIME(UWarBody, MaxHits);
	DOREPLIFETIME(UWarBody, Stance);
	DOREPLIFETIME(UWarBody, Side);
	DOREPLIFETIME(UWarBody, Converting);
}

void UWarBody::Setup(const FWarSheet& From, int32 InSide)
{
	Type = From.Id;
	Hits = MaxHits = From.Hits;
	Side = InSide;
}

UWarMatch* UWarBody::Match() const
{
	return GetWorld() ? GetWorld()->GetSubsystem<UWarMatch>() : nullptr;
}

void UWarBody::BeginPlay()
{
	Super::BeginPlay();
	if (UWarMatch* Now = Match())
	{
		Now->Add(*this);
	}
}

void UWarBody::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UWarMatch* Now = Match())
	{
		Now->Remove(*this);
	}
	Super::EndPlay(Reason);
}

FVector UWarBody::Place() const
{
	return Walked ? Walked->Of(*GetOwner()) : GetOwner()->GetActorLocation();
}

FRotator UWarBody::Facing() const
{
	return Walked ? Walked->FacingOf(*GetOwner()) : GetOwner()->GetActorRotation();
}

float UWarBody::Radius() const
{
	return GetOwner()->GetSimpleCollisionRadius();
}

float UWarBody::DistanceTo(const FVector& At) const
{
	return FMath::Max(float(FVector::Dist2D(Place(), At)) - Radius(), 0.f);
}

FVector UWarBody::EdgeFrom(const FVector& From) const
{
	return Place() + (From - Place()).GetSafeNormal2D() * Radius();
}

void UWarBody::SetSide(int32 NewSide)
{
	if (NewSide != Side)
	{
		const int32 Was = Side;
		Side = NewSide;
		if (UWarMatch* Now = Match())
		{
			Now->OnSideChanged.Broadcast(*this, Was);
		}
	}
}

void UWarBody::Hurt(float Amount, UWarBody* By)
{
	if (!IsAlive() || !IsOnMap() || Amount <= 0.f)
	{
		return;
	}
	Amount = FMath::Min(Amount, Hits); // the last blow takes no more than is there
	Hits -= Amount;
	UWarMatch* Now = Match();
	if (Now)
	{
		Now->OnHurt.Broadcast(*this, Amount, By);
	}
	if (!IsAlive())
	{
		Die(By);
		if (Now)
		{
			Now->OnDeath.Broadcast(*this, By);
		}
	}
}

void UWarBody::Heal(float Amount)
{
	if (IsAlive())
	{
		Hits = FMath::Min(Hits + FMath::Max(Amount, 0.f), MaxHits);
	}
}
