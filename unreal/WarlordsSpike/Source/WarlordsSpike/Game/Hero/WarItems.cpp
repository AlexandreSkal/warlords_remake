#include "Game/Hero/WarItems.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Magic/WarMagic.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"
#include "NavigationSystem.h"

namespace
{
	const TCHAR* Full = TEXT("Your backpack is full");

	FIntPoint CellOf(const FVector& At)
	{
		return FIntPoint(FMath::FloorToInt32(At.X / War::Cell), FMath::FloorToInt32(At.Y / War::Cell));
	}

	int32 Apart(const FIntPoint& A, const FIntPoint& B)
	{
		return FMath::Max(FMath::Abs(A.X - B.X), FMath::Abs(A.Y - B.Y));
	}

	/** Moves a place onto ground where one can walk; false where there is none near. */
	bool Walkable(UWorld& World, FVector& At)
	{
		const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(&World);
		if (!Nav || !Nav->GetDefaultNavDataInstance())
		{
			return true;
		}
		FNavLocation Free;
		const bool bFree = Nav->ProjectPointToNavigation(At, Free, FVector(War::Cell / 2.f, War::Cell / 2.f, 20000.f));
		At = bFree ? Free.Location : At;
		return bFree;
	}
}

// ---------------------------------------------------------------- Its look

AWarChest::AWarChest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.25f;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Ground"));
	SetActorHiddenInGame(true);
}

void AWarChest::BeginPlay()
{
	Super::BeginPlay();
	const FLinearColor Wood(0.16f, 0.07f, 0.025f), Gold(0.8f, 0.5f, 0.08f);
	const auto Add = [this](const TCHAR* Shape, const FVector& At, const FVector& Size, const FRotator& Turn, const FLinearColor& Colour)
	{
		UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(this);
		Part->SetStaticMesh(WarStandIn::Shape(Shape));
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Part->SetCanEverAffectNavigation(false);
		Part->SetupAttachment(RootComponent);
		Part->SetRelativeTransform(FTransform(Turn, At, Size / 100.f));
		Part->RegisterComponent();
		WarStandIn::Paint(*Part, Colour);
	};
	Add(TEXT("Cube"), FVector(0.f, 0.f, 25.f), FVector(60.f, 100.f, 50.f), FRotator::ZeroRotator, Wood);
	Add(TEXT("Cylinder"), FVector(0.f, 0.f, 50.f), FVector(60.f, 60.f, 100.f), FRotator(0.f, 0.f, 90.f), Wood); // the lid
	for (const float Side : {-35.f, 35.f})
	{
		Add(TEXT("Cylinder"), FVector(0.f, Side, 50.f), FVector(64.f, 64.f, 8.f), FRotator(0.f, 0.f, 90.f), Gold);
		Add(TEXT("Cube"), FVector(0.f, Side, 25.f), FVector(64.f, 8.f, 50.f), FRotator::ZeroRotator, Gold);
	}
	Add(TEXT("Cube"), FVector(31.f, 0.f, 48.f), FVector(8.f, 16.f, 20.f), FRotator::ZeroRotator, Gold); // the lock
}

void AWarChest::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!UWarSight::Hides(GetWorld(), GetActorLocation()))
	{
		SetActorHiddenInGame(false);
		SetActorTickEnabled(false);
	}
}

// ---------------------------------------------------------------- Chests

bool UWarItems::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarItems::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	Match->TeachCommand(TEXT("item"), [this](AWarSide& Side, const FWarCommand& Command) { return Do(Side, Command); });
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Body, UWarBody* By) { Fell(Body, By); });
	Match->On(EWarPhase::World).AddWeakLambda(this, [this](float)
	{
		if (Match->Seconds() >= LookAt)
		{
			LookAt = Match->Seconds() + 0.2;
			Look();
		}
	});
}

UWarUnit* UWarItems::Hero(int32 Side) const
{
	return const_cast<UWarUnit*>(Match->Hero(Side));
}

void UWarItems::Scatter(float Across)
{
	FRandomStream& Dice = Match->Dice;
	const int32 Cells = FMath::RoundToInt32(Across), Half = Cells / 2;
	int32 Count = FMath::RoundToInt32(WarItems::Number(TEXT("other-maps")));
	if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("hero-items"), TEXT("treasures")))
	{
		for (const TArray<FString>& Row : Table->Rows)
		{
			if (FCString::Atoi(*Row[0]) == Cells) { Count = Dice.RandRange(1, FCString::Atoi(*Row[1])) - 1; }
		}
	}
	for (; Count > 0; --Count)
	{
		if (Dice.RandRange(1, FMath::RoundToInt32(WarItems::Number(TEXT("treasure-sides")))) != 1)
		{
			continue;
		}
		TSet<FName> Taken = Held();
		TArray<FWarItem> Items;
		for (int32 Left = Dice.RandRange(1, FMath::RoundToInt32(WarItems::Number(TEXT("most-in-treasure")))); Left > 0; --Left)
		{
			WarItems::FWish Wish;
			Wish.bBetter = Dice.RandRange(1, 100) <= WarItems::Number(TEXT("better-percent"));
			Items.Add(WarItems::Random(Dice, Wish, Taken));
			Taken.Add(Items.Last().Artifact);
		}
		const auto Throw = [&] { return (Dice.RandRange(1, Half) + Dice.RandRange(1, Half) - 1 - Half) * War::Cell; };
		for (int32 Try = 0; Try < 50; ++Try)
		{
			FVector At(Throw(), Throw(), 0.f);
			if (Walkable(*GetWorld(), At))
			{
				Lay(At, MoveTemp(Items));
				break;
			}
		}
	}
}

void UWarItems::Lay(const FVector& At, TArray<FWarItem> Items)
{
	const int32 Most = FMath::RoundToInt32(WarItems::Number(TEXT("chest")));
	// His own cell first, then those around it.
	for (int32 Ring = 0; Ring < 4 && !Items.IsEmpty(); ++Ring)
	{
		for (int32 X = -Ring; X <= Ring; ++X)
		{
			for (int32 Y = -Ring; Y <= Ring; ++Y)
			{
				if (Items.IsEmpty() || FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != Ring)
				{
					continue;
				}
				FVector Place = At + FVector(X, Y, 0.f) * War::Cell;
				FWarChest* There = All.FindByPredicate([&](const FWarChest& Each) { return CellOf(Each.At) == CellOf(Place); });
				if (!There)
				{
					if (Ring > 0 && !Walkable(*GetWorld(), Place))
					{
						continue;
					}
					FHitResult Hit;
					const FVector Up(0.f, 0.f, 20000.f);
					if (GetWorld()->LineTraceSingleByObjectType(Hit, Place + Up, Place - Up, FCollisionObjectQueryParams(ECC_WorldStatic))) { Place.Z = Hit.ImpactPoint.Z; }
					There = &All.AddDefaulted_GetRef();
					There->Id = ++LastId;
					There->At = Place;
					There->Look = GetWorld()->SpawnActor<AWarChest>(Place, FRotator::ZeroRotator);
				}
				while (There->Items.Num() < Most && !Items.IsEmpty())
				{
					There->Items.Add(Items[0]);
					Items.RemoveAt(0);
				}
			}
		}
	}
	UE_CLOG(!Items.IsEmpty(), LogWar, Warning, TEXT("No room on the ground for %d items"), Items.Num());
}

void UWarItems::Clear()
{
	All.RemoveAll([](const FWarChest& Each)
	{
		if (Each.Items.IsEmpty() && Each.Look.IsValid()) { Each.Look->Destroy(); }
		return Each.Items.IsEmpty();
	});
}

const FWarChest* UWarItems::Beside(int32 Side) const
{
	const UWarUnit* Who = All.IsEmpty() ? nullptr : Match->Hero(Side);
	const FWarChest* Near = nullptr;
	const int32 Reach = FMath::RoundToInt32(WarItems::Number(TEXT("chest-reach")));
	for (const FWarChest& Each : All)
	{
		if (Who && Apart(CellOf(Each.At), CellOf(Who->Place())) <= Reach
			&& (!Near || FVector::DistSquared2D(Each.At, Who->Place()) < FVector::DistSquared2D(Near->At, Who->Place())))
		{
			Near = &Each;
		}
	}
	return Near;
}

void UWarItems::Look()
{
	for (const AWarSide* Side : Match->Sides())
	{
		const FWarChest* Chest = Beside(Side->Number);
		int32& Last = StandsAt.FindOrAdd(Side->Number);
		const int32 Now = Chest ? Chest->Id : 0;
		if (Now != Last)
		{
			Last = Now;
			if (Chest) { OnShow.Broadcast(Side->Number); }
		}
	}
}

// ---------------------------------------------------------------- The heroes

TSet<FName> UWarItems::Held() const
{
	TSet<FName> Found;
	for (const AWarSide* Side : Match->Sides())
	{
		if (const UWarUnit* Who = Match->Hero(Side->Number))
		{
			for (const FWarItem& Each : Who->Learned().Items.Places)
			{
				if (!Each.Artifact.IsNone()) { Found.Add(Each.Artifact); }
			}
		}
	}
	return Found;
}

void UWarItems::Equip(FWarHero& Computer) const
{
	FRandomStream& Dice = Match->Dice;
	int32 Count = 0;
	const int32 Die = Dice.RandRange(1, 10);
	if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("hero-items"), TEXT("computer-items")))
	{
		for (const TArray<FString>& Row : Table->Rows)
		{
			if (Die >= FCString::Atoi(*Row[0])) { Count = FCString::Atoi(*Row[1]); }
		}
	}
	TSet<FName> Taken = Held();
	for (int32 Each = 0; Each < Count; ++Each)
	{
		WarItems::FWish Wish;
		Wish.bBetter = Dice.RandRange(1, Computer.Level + 2) + Dice.RandRange(1, Computer.Level + 2) + 1 >= WarItems::Number(TEXT("computer-better"));
		const FWarItem Made = WarItems::Random(Dice, Wish, Taken);
		Taken.Add(Made.Artifact);
		Computer.Items.Put(FWarHeroItems::Worn + Each, Made);
	}
}

void UWarItems::Offer(int32 Side, int32 Total, int32 Mana)
{
	Offers.Add(Side, {WarItems::Choices(Match->Dice, Total), Mana});
	OnShow.Broadcast(Side);
}

void UWarItems::Fell(UWarBody& Body, UWarBody* By)
{
	UWarUnit* Who = Cast<UWarUnit>(&Body);
	if (!Who || !UWarMagic::IsHero(*Who))
	{
		return;
	}
	const int32 Side = Who->GetSide();
	Offers.Remove(Side);
	StandsAt.Remove(Side);
	const auto IsComputer = [this](int32 Number) { const AWarSide* Of = Match->Side(Number); return Of && Of->bComputer; };
	if (By && IsComputer(Side) && IsComputer(By->GetSide()))
	{
		return;
	}
	TArray<FWarItem> Lost;
	for (int32 Place = FWarHeroItems::Worn; Place < FWarHeroItems::All; ++Place)
	{
		if (Who->Items().At(Place).IsThere()) { Lost.Add(Who->Items().TakeOut(Place)); }
	}
	if (!Lost.IsEmpty())
	{
		Lay(Who->Place(), MoveTemp(Lost));
		GetWorld()->GetSubsystem<UWarHeroes>()->Keep(Side, Who->Items());
	}
}

FString UWarItems::Do(AWarSide& Side, const FWarCommand& Command)
{
	UWarUnit* Who = Hero(Side.Number);
	if (!Who)
	{
		return TEXT("You have no hero");
	}
	const FName What = Command.What;
	const int32 Number = Command.Number;
	if (What == TEXT("choose") || What == TEXT("refuse"))
	{
		const FWarOfferedItems* Offer = Offers.Find(Side.Number);
		if (!Offer || (What == TEXT("choose") && !Offer->Items.IsValidIndex(Number)))
		{
			return TEXT("There is nothing to choose");
		}
		const FWarOfferedItems Of = *Offer;
		Offers.Remove(Side.Number);
		if (What == TEXT("refuse"))
		{
			GetWorld()->GetSubsystem<UWarCombat>()->GiveMana(*Who, Of.Mana);
			return FString();
		}
		Lay(Who->Place(), {Of.Items[Number]});
		return FString();
	}

	FWarHeroItems& Items = Who->Items();
	const bool bHas = Number >= 0 && Number < FWarHeroItems::All && Items.At(Number).IsThere();
	if (What == TEXT("take"))
	{
		const FWarChest* Near = Beside(Side.Number);
		FWarChest* Chest = Near ? All.FindByPredicate([&](const FWarChest& Each) { return Each.Id == Near->Id; }) : nullptr;
		if (!Chest || !Chest->Items.IsValidIndex(Number))
		{
			return TEXT("There is no such item beside him");
		}
		int32 Place = Items.PlaceFor(Chest->Items[Number]);
		if (Place == INDEX_NONE || Items.At(Place).IsThere()) { Place = Items.Room(); }
		if (Place == INDEX_NONE)
		{
			return Full;
		}
		Items.Put(Place, Chest->Items[Number]);
		Chest->Items.RemoveAt(Number);
		Clear();
	}
	else if (What == TEXT("drop") && bHas)
	{
		const FWarChest* Near = Beside(Side.Number);
		const FVector At = Near ? Near->At : Who->Place();
		Lay(At, {Items.TakeOut(Number)});
		const FWarChest* Now = Beside(Side.Number);
		StandsAt.Add(Side.Number, Now ? Now->Id : 0); // he knows what he has put there
	}
	else if (What == TEXT("wear") && bHas && Number >= FWarHeroItems::Worn)
	{
		if (!Items.Wear(Number)) { return TEXT("He cannot wear that"); }
	}
	else if (What == TEXT("take-off") && bHas && Number < FWarHeroItems::Worn)
	{
		if (!Items.TakeOff(Number)) { return Full; }
	}
	else
	{
		return TEXT("There is no such item");
	}
	GetWorld()->GetSubsystem<UWarHeroes>()->Keep(Side.Number, Items);
	return FString();
}
