#include "Game/Vision/WarSight.h"

#include "Components/PostProcessComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarRules.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarMine.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarTiming.h"
#include "Game/WarUnit.h"
#include "LandscapeProxy.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "RTSUnitClips.h"

namespace
{
	constexpr int32 WorkEvery = 4;        // steps of the match: five times a second
	constexpr float FadeSeconds = 0.35f;  // from dark to clear
	constexpr float DarkLight = 0.34f;    // what is left of the light on land that is known but not seen
	constexpr float Node = 100.f;         // cm between two heights of the ground
	constexpr float Steep = 0.97f;        // the nav mesh ends at 44 degrees: steeper ground is a cliff, any other a slope
	constexpr int32 MostDiscs = 60000;

	const FWarTable* SightTable(const TCHAR* Id)
	{
		return FWarCatalog::Get().Table(TEXT("sight"), Id);
	}

	/** Half of one height: what is less above the eye is not another height. */
	float Rise()
	{
		static const float Known = FWarCatalog::Get().Number(TEXT("high-ground"), TEXT("level-cm")) * 0.5f;
		return Known;
	}

	bool Flies(const UWarBody& Body)
	{
		static const FName Tag(TEXT("flier"));
		const UWarUnit* Unit = Cast<UWarUnit>(&Body);
		return Unit && Unit->Has(Tag);
	}

	void Dress(UWarBody& Body)
	{
		if (UWarBuilding* Building = Cast<UWarBuilding>(&Body)) { Building->Show(); }
		else if (UWarMine* Mine = Cast<UWarMine>(&Body)) { Mine->Show(); }
	}
}

// The land

void UWarSight::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	UWarVictory* Victory = Collection.InitializeDependency<UWarVictory>();
	if (!Match || !Victory)
	{
		return;
	}
	Match->On(EWarPhase::World).AddWeakLambda(this, [this](float)
	{
		if (IsOn() && ++Steps % WorkEvery == 0)
		{
			Work();
			LoseTargets();
		}
	});
	Match->OnAdded.AddWeakLambda(this, [this](UWarBody& Body)
	{
		FView& View = Views.FindOrAdd(Body.GetOwner());
		View.Actor = Body.GetOwner();
		View.Body = &Body;
		if (IsOn())
		{
			ShowView(View); // or it would flash up before the next work
		}
	});
	Match->OnRemoved.AddWeakLambda(this, [this](UWarBody& Body) { Leave(Body); });
	Match->OnHurt.AddWeakLambda(this, [this](UWarBody& Body, float, UWarBody*)
	{
		if (!Body.IsAlive())
		{
			Leave(Body); // before it falls to rubble
		}
	});
	Victory->OnWon.AddWeakLambda(this, [this](AWarSide*) { Reveal(); });
	Victory->OnLost.AddWeakLambda(this, [this](AWarSide& Side)
	{
		if (Side.Number == Viewer)
		{
			Reveal();
		}
	});
}

bool UWarSight::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarSight::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarSight, STATGROUP_Tickables);
}

void UWarSight::Begin(EWarFog NewKind, float NewHalf)
{
	if (GetWorld()->GetNetMode() == NM_Client)
	{
		return; // nobody tells a client yet what it sees
	}
	Kind = NewKind;
	Half = NewHalf;
	Across = FMath::CeilToInt32(2.f * Half / War::Cell);
	Words = FMath::DivideAndRoundUp(Across, 64);
	Sides.Reset();
	Discs.Reset();
	if (IsOn())
	{
		Measure();
		Work();
	}
}

void UWarSight::Measure()
{
	const double Began = FPlatformTime::Seconds();
	const ALandscapeProxy* Ground = nullptr;
	for (TActorIterator<ALandscapeProxy> It(GetWorld()); It && !Ground; ++It)
	{
		Ground = *It;
	}
	FCollisionQueryParams Without;
	for (const UWarBody* Body : Match->Bodies())
	{
		Without.AddIgnoredActor(Body->GetOwner());
	}
	const int32 Nodes = Across * 2 + 1;
	Heights.Init(0.f, Nodes * Nodes);
	for (int32 Row = 0; Row < Nodes; ++Row)
	{
		for (int32 Column = 0; Column < Nodes; ++Column)
		{
			const FVector At(Row * Node - Half, Column * Node - Half, 0.f);
			const TOptional<float> Known = Ground ? Ground->GetHeightAtLocation(At) : TOptional<float>();
			FHitResult Hit;
			if (Known)
			{
				Heights[Row * Nodes + Column] = *Known;
			}
			else if (!Ground && GetWorld()->LineTraceSingleByObjectType(Hit, At + FVector(0.f, 0.f, 20000.f), At - FVector(0.f, 0.f, 20000.f), FCollisionObjectQueryParams(ECC_WorldStatic), Without))
			{
				Heights[Row * Nodes + Column] = Hit.ImpactPoint.Z;
			}
		}
	}
	UE_LOG(LogWar, Display, TEXT("Fog of war on %d x %d cells; the ground was measured in %.0f ms"), Across, Across, (FPlatformTime::Seconds() - Began) * 1000.0);
}

int32 UWarSight::CellAt(const FVector& Place) const
{
	const auto Along = [&](double At) { return FMath::Clamp(FMath::FloorToInt32((At + Half) / War::Cell), 0, Across - 1); };
	return Along(Place.X) * Across + Along(Place.Y);
}

float UWarSight::Of(const UWarBody& Body, bool bResearch)
{
	static const FWarTable* Classes = SightTable(TEXT("sight-class"));
	static const FWarTable* Numbers = SightTable(TEXT("sight-number"));
	static const float Usual = Classes ? Classes->At(TEXT("average")) * War::Cell : 0.f;
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	const int32 More = !bResearch ? 0 : Body.GetWorld()->GetSubsystem<UWarBuildings>()->LearnedView(Body.GetSide(), Unit != nullptr);
	if (Unit)
	{
		static TMap<FName, float> Known;
		const FName View = Unit->UnitType().View;
		if (View.IsNone())
		{
			return Usual;
		}
		const float* Found = Known.Find(View);
		const float Own = Found ? *Found : Known.Add(View, Classes ? Classes->At(View.ToString()) * War::Cell : 0.f);
		static const FWarTable* Views = SightTable(TEXT("unit-view"));
		const float Number = More > 0 && Views && Numbers ? Views->At(Unit->Type.ToString()) : 0.f;
		return Number > 0.f ? FMath::Max(Own, float(Numbers->At(double(Number + More))) * War::Cell) : Own;
	}
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	return Building && Numbers ? Numbers->At(double(Building->Plan().At(Building->Level).View + More)) * War::Cell : Usual; // a mine
}

bool UWarSight::IsOverCliff(FIntPoint Eye, float Ground, FIntPoint To) const
{
	const int32 Nodes = Across * 2 + 1;
	const float Top = Heights[To.X * Nodes + To.Y];
	if (Top - Ground <= Rise())
	{
		return false;
	}
	const FIntPoint Way = To - Eye;
	const int32 Count = FMath::Max(FMath::Abs(Way.X), FMath::Abs(Way.Y));
	float Last = Ground, Foot = MAX_flt;
	FIntPoint Was = Eye;
	for (int32 Index = 1; Index <= Count; ++Index)
	{
		const FIntPoint At(Eye.X + FMath::RoundToInt32(float(Way.X) * Index / Count), Eye.Y + FMath::RoundToInt32(float(Way.Y) * Index / Count));
		const float Now = Heights[At.X * Nodes + At.Y];
		const float Long = At.X != Was.X && At.Y != Was.Y ? Node * UE_SQRT_2 : Node;
		if (Now - Last > Steep * Long)
		{
			Foot = FMath::Min(Foot, Last);
		}
		Last = Now;
		Was = At;
	}
	return Foot < MAX_flt && Top - Foot > Rise();
}

const TArray<UWarSight::FRun>& UWarSight::From(int32 Cell, float Radius, float Ground, bool bFlies)
{
	// Many stand in one cell, and most stay there: each circle is worked out once.
	const int32 Height = bFlies ? MAX_int16 : FMath::RoundToInt32(Ground / 50.f);
	const uint64 Key = (uint64(Cell) << 40) | (uint64(uint32(FMath::RoundToInt32(Radius)) & 0xffffff) << 16) | uint16(int16(Height));
	if (const TArray<FRun>* Known = Discs.Find(Key))
	{
		return *Known;
	}
	if (Discs.Num() >= MostDiscs)
	{
		Discs.Reset();
	}
	TArray<FRun>& Runs = Discs.Add(Key);
	const int32 Row = Cell / Across, Column = Cell % Across;
	const float Cells = Radius / War::Cell;
	const int32 Far = FMath::FloorToInt32(Cells);
	for (int32 X = FMath::Max(Row - Far, 0); X <= FMath::Min(Row + Far, Across - 1); ++X)
	{
		const int32 Wide = FMath::FloorToInt32(FMath::Sqrt(FMath::Max(FMath::Square(Cells) - FMath::Square(float(X - Row)), 0.f)));
		int32 First = INDEX_NONE;
		const int32 End = FMath::Min(Column + Wide, Across - 1);
		for (int32 Y = FMath::Max(Column - Wide, 0); Y <= End + 1; ++Y)
		{
			const bool bSeen = Y <= End && (bFlies || !IsOverCliff(FIntPoint(Row * 2 + 1, Column * 2 + 1), Height * 50.f, FIntPoint(X * 2 + 1, Y * 2 + 1)));
			if (bSeen && First == INDEX_NONE)
			{
				First = Y;
			}
			else if (!bSeen && First != INDEX_NONE)
			{
				Runs.Add({int16(X), int16(First), int16(Y - 1)});
				First = INDEX_NONE;
			}
		}
	}
	return Runs;
}

// What a side sees and knows

void UWarSight::Watch(FEyes& Eyes, const UWarBody& Body)
{
	for (const FRun& Run : From(CellAt(Body.Place()), Of(Body) + Body.Radius(), UWarCombat::GroundOf(Body), Flies(Body)))
	{
		uint64* Row = &Eyes.Seen[Run.Row * Words];
		for (int32 Word = Run.From / 64; Word <= Run.To / 64; ++Word)
		{
			const int32 First = FMath::Max(Run.From - Word * 64, 0), Last = FMath::Min(Run.To - Word * 64, 63);
			Row[Word] |= (~0ull >> (63 - Last + First)) << First;
		}
	}
}

void UWarSight::Work()
{
	WAR_TIME(Sight);
	for (const AWarSide* Side : Match->Sides())
	{
		FEyes& Eyes = Sides.FindOrAdd(Side->Number);
		if (Eyes.Known.IsEmpty())
		{
			Eyes.Known.Init(Kind == EWarFog::Known ? ~0ull : 0ull, Across * Words);
		}
		Eyes.Seen.Init(0ull, Across * Words);
	}
	for (const UWarBody* Body : Match->Bodies())
	{
		FEyes* Eyes = IsValid(Body) && Body->IsAlive() && Body->IsOnMap() ? Sides.Find(Body->GetSide()) : nullptr;
		if (Eyes)
		{
			Watch(*Eyes, *Body);
		}
	}
	for (TPair<int32, FEyes>& Side : Sides)
	{
		FEyes& Eyes = Side.Value;
		for (int32 Index = 0; Index < Eyes.Known.Num(); ++Index)
		{
			Eyes.Known[Index] |= Eyes.Seen[Index];
		}
		for (const UWarBody* Body : Match->Bodies())
		{
			if (IsValid(Body) && !Body->IsA<UWarUnit>())
			{
				Remember(Eyes, *Body);
			}
		}
		for (auto It = Eyes.Memory.CreateIterator(); It; ++It)
		{
			FWarMemory& Each = It.Value();
			if (Each.bGone && Each.Cells.ContainsByPredicate([&](int32 Cell) { return Has(Eyes.Seen, Cell); }))
			{
				if (AActor* Ghost = Each.Ghost.Get())
				{
					Ghost->Destroy();
				}
				It.RemoveCurrent();
			}
		}
	}
	bNews = true;
	ShowAll();
}

TArray<int32> UWarSight::Under(const UWarBody& Body) const
{
	TArray<int32> Cells;
	const FVector At = Body.Place();
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	const float Reach = Building ? Building->Plan().Size.GetMax() * War::BuildCell() * (Building->Turns() & 1 ? UE_INV_SQRT_2 : 0.5f) : Body.Radius(); // aslant to its corners
	for (float X = At.X - Reach + War::Cell * 0.5f; X < At.X + Reach; X += War::Cell)
	{
		for (float Y = At.Y - Reach + War::Cell * 0.5f; Y < At.Y + Reach; Y += War::Cell)
		{
			if (Body.DistanceTo(FVector(X, Y, At.Z)) <= War::Cell * 0.5f)
			{
				Cells.AddUnique(CellAt(FVector(X, Y, At.Z)));
			}
		}
	}
	Cells.AddUnique(CellAt(At));
	return Cells;
}

void UWarSight::Resize(float Times)
{
	for (TPair<int32, FEyes>& Side : Sides)
	{
		for (TPair<TObjectKey<UWarBody>, FWarMemory>& Each : Side.Value.Memory)
		{
			if (AActor* Ghost = Each.Value.Ghost.Get())
			{
				Ghost->SetActorScale3D(Ghost->GetActorScale3D() * Times);
			}
			const UWarBody* Body = Each.Key.ResolveObjectPtr();
			if (Body && !Each.Value.bGone)
			{
				Each.Value.Cells = Under(*Body);
			}
		}
	}
}

void UWarSight::Remember(FEyes& Eyes, const UWarBody& Body)
{
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	FWarMemory* Known = Eyes.Memory.Find(&Body);
	if ((Building && !Body.IsAlive()) || (Known && Known->bGone))
	{
		return; // rubble is nothing to remember, and Leave has told of its end
	}
	FWarMemory Now;
	if (Known)
	{
		Now.Cells = MoveTemp(Known->Cells); // it does not move
	}
	else
	{
		Now.Cells = Under(Body);
	}
	Now.bNow = Now.Cells.ContainsByPredicate([&](int32 Cell) { return Has(Eyes.Seen, Cell); });
	if (!Now.bNow)
	{
		if (Known)
		{
			Known->Cells = MoveTemp(Now.Cells);
			Known->bNow = false;
		}
		return;
	}
	Now.Type = Body.Type;
	Now.Place = Body.Place();
	Now.Side = Body.GetSide();
	Now.Hits = Body.Hits;
	Now.MaxHits = Body.MaxHits;
	Now.Level = Building ? Building->Level : CastChecked<UWarMine>(&Body)->Level;
	Now.Built = Building ? Building->Built : 1.f;
	Now.bMine = !Building;
	Eyes.Memory.Add(&Body, MoveTemp(Now));
}

void UWarSight::Leave(UWarBody& Body)
{
	UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	if (!Building)
	{
		return; // a mine comes back, a unit is not remembered
	}
	for (TPair<int32, FEyes>& Side : Sides)
	{
		FWarMemory* Known = Side.Value.Memory.Find(&Body);
		if (!Known || Known->bGone)
		{
			continue;
		}
		if (!IsOn() || Known->bNow || Body.GetSide() == Side.Key)
		{
			Side.Value.Memory.Remove(&Body);
			continue;
		}
		Known->bGone = true;
		if (Side.Key == Viewer)
		{
			const AWarSide* Owner = Match->Side(Known->Side);
			Known->Ghost = WarBuildingLook::Ghost(*Body.GetOwner(), Known->Type, Owner ? Owner->Colour : FLinearColor::Gray, Known->Built);
		}
	}
}

void UWarSight::LoseTargets()
{
	for (UWarBody* Body : TArray<TObjectPtr<UWarBody>>(Match->Bodies()))
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		const FWarOrder* Now = IsValid(Unit) && Unit->IsAlive() ? Unit->Now() : nullptr;
		if (!Now || Now->Kind != EWarOrder::Attack || !IsValid(Now->Target) || Now->Target->IsA<UWarBuilding>() || Shows(Unit->GetSide(), *Now->Target))
		{
			continue;
		}
		const AWarSide* Side = Match->Side(Unit->GetSide());
		if (!Side || Side->bComputer)
		{
			continue;
		}
		TArray<FWarOrder> Orders = Unit->Queue();
		Orders[0].Kind = EWarOrder::AttackMove;
		Orders[0].Place = Orders[0].Target->Place();
		Orders[0].Target = nullptr;
		for (int32 Index = 0; Index < Orders.Num(); ++Index)
		{
			Unit->Give(Orders[Index], Index > 0);
		}
	}
}

bool UWarSight::Sees(int32 Side, const FVector& Place) const
{
	const FEyes* Eyes = IsOn() ? Sides.Find(Side) : nullptr;
	return !Eyes || Has(Eyes->Seen, CellAt(Place));
}

bool UWarSight::Knows(int32 Side, const FVector& Place) const
{
	const FEyes* Eyes = IsOn() ? Sides.Find(Side) : nullptr;
	return !Eyes || Has(Eyes->Known, CellAt(Place));
}

bool UWarSight::Sees(int32 Side, const UWarBody& Body) const
{
	if (!IsOn() || Body.GetSide() == Side || !Sides.Contains(Side))
	{
		return true;
	}
	if (Body.IsA<UWarUnit>())
	{
		return Sees(Side, Body.Place());
	}
	const FWarMemory* Known = Sides[Side].Memory.Find(&Body);
	return Known ? Known->bNow : Body.IsA<UWarBuilding>() && !Body.IsAlive() && Sees(Side, Body.Place()); // rubble
}

const FWarMemory* UWarSight::Remembers(int32 Side, const UWarBody& Body) const
{
	const FEyes* Eyes = IsOn() ? Sides.Find(Side) : nullptr;
	return Eyes ? Eyes->Memory.Find(&Body) : nullptr;
}

TArray<const FWarMemory*> UWarSight::Memories(int32 Side) const
{
	TArray<const FWarMemory*> Found;
	if (const FEyes* Eyes = IsOn() ? Sides.Find(Side) : nullptr)
	{
		for (const TPair<TObjectKey<UWarBody>, FWarMemory>& Each : Eyes->Memory)
		{
			Found.Add(&Each.Value);
		}
	}
	return Found;
}

// What the player at this screen is shown

bool UWarSight::Hides(const UWorld* World, const FVector& Place)
{
	const UWarSight* Now = World ? World->GetSubsystem<UWarSight>() : nullptr;
	return Now && Now->IsOn() && Now->Viewer != War::Neutral && !Now->Sees(Now->Viewer, Place);
}

bool UWarSight::Freezes(const UWarBody& Body)
{
	const UWarSight* Now = Body.GetWorld() ? Body.GetWorld()->GetSubsystem<UWarSight>() : nullptr;
	return Now && Now->IsOn() && Now->Viewer != War::Neutral && Now->Remembers(Now->Viewer, Body) && !Now->Sees(Now->Viewer, Body);
}

void UWarSight::LookAs(int32 Side)
{
	Viewer = Side;
	if (IsOn())
	{
		ShowAll();
	}
}

void UWarSight::ToggleFog()
{
	if (IsOn())
	{
		PreviousFog = Kind;
		Reveal();
	}
	else if (Half > 0.f)
	{
		if (Veil) Veil->bEnabled = true;
		if (Sides.IsEmpty())
		{
			Begin(PreviousFog, Half);
			return;
		}
		Kind = PreviousFog;
		Work();
	}
}

void UWarSight::Reveal()
{
	if (!IsOn())
	{
		return;
	}
	Kind = EWarFog::None;
	bNews = true;
	for (const TPair<int32, FEyes>& Side : Sides)
	{
		for (const TPair<TObjectKey<UWarBody>, FWarMemory>& Each : Side.Value.Memory)
		{
			if (AActor* Ghost = Each.Value.Ghost.Get())
			{
				Ghost->Destroy();
			}
		}
	}
	ShowAll();
}

void UWarSight::ShowAll()
{
	for (auto It = Views.CreateIterator(); It; ++It)
	{
		if (It.Value().Actor.IsValid() && It.Value().Body.IsValid())
		{
			ShowView(It.Value());
		}
		else
		{
			It.RemoveCurrent();
		}
	}
}

void UWarSight::ShowView(FView& View)
{
	UWarBody& Body = *View.Body;
	const bool bAll = !IsOn() || Viewer == War::Neutral;
	const bool bSees = bAll || Sees(Viewer, Body);
	const bool bUnit = Body.IsA<UWarUnit>();
	const FWarMemory* Known = bSees || bUnit ? nullptr : Remembers(Viewer, Body);
	const bool bHide = !bSees && (!Known || Known->bGone);
	if (bSees && !View.bSaw && !bUnit)
	{
		View.bSaw = true;
		Dress(Body); // what changed meanwhile
	}
	View.bSaw = bSees;
	// A building that fell has new parts.
	if (bHide != View.bHidden || (bHide && Body.IsAlive() != View.bAlive))
	{
		for (const TWeakObjectPtr<USceneComponent>& Part : View.Parts)
		{
			if (Part.IsValid())
			{
				Part->SetHiddenInGame(false);
			}
		}
		View.Parts.Reset();
		if (bHide)
		{
			// Only what shows: shapes of collision are hidden already and must stay so.
			View.Actor->ForEachComponent<USceneComponent>(false, [&](USceneComponent* Part)
			{
				if (!Part->bHiddenInGame)
				{
					Part->SetHiddenInGame(true);
					View.Parts.Add(Part);
				}
			});
		}
		if (URTSUnitClips* Clips = View.Actor->FindComponentByClass<URTSUnitClips>())
		{
			Clips->bUnseen = bHide;
		}
		View.bHidden = bHide;
	}
	View.bAlive = Body.IsAlive();
}

void UWarSight::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (IsOn() && !Match->IsRunning() && (Waited += DeltaTime) > WorkEvery * War::StepSeconds)
	{
		Waited = 0.f; // the player waits for the match to begin, on his own ground
		Work();
	}
	if (Viewer != War::Neutral && Across > 0 && FApp::CanEverRender())
	{
		Darken(DeltaTime);
	}
}

void UWarSight::Darken(float DeltaTime)
{
	const int32 Count = Across * Across;
	if (!bNews && !bFading)
	{
		return;
	}
	WAR_TIME(Fog);
	if (!Land)
	{
		if (!IsOn())
		{
			return;
		}
		Land = UTexture2D::CreateTransient(Across, Across, PF_B8G8R8A8);
		Land->SRGB = false;
		Land->Filter = TF_Bilinear;
		Land->AddressX = Land->AddressY = TA_Clamp;
		Land->UpdateResource();
		Shown.Init(-1.f, Count * 2);
		UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Vision/M_FogOfWar.M_FogOfWar"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Material)
		{
			UE_LOG(LogWar, Warning, TEXT("no M_FogOfWar: run scripts/ue/make_fog.py. Units hide, but the land stays clear"));
		}
		else
		{
			Look = UMaterialInstanceDynamic::Create(Material, this);
			Look->SetTextureParameterValue(TEXT("Land"), Land);
			Look->SetScalarParameterValue(TEXT("Half"), Half);
			Look->SetScalarParameterValue(TEXT("Dark"), DarkLight);
			Host = GetWorld()->SpawnActor<AActor>();
			Veil = NewObject<UPostProcessComponent>(Host);
			Veil->bUnbound = true;
			Veil->Settings.AddBlendable(Look, 1.f);
			Veil->RegisterComponent();
		}
	}
	const FEyes* Eyes = IsOn() ? Sides.Find(Viewer) : nullptr;
	// Seen and known of each cell, with those around it: a soft edge.
	Goal.SetNumUninitialized(Count * 2);
	if (!bNews)
	{
		// as it was
	}
	else if (!Eyes)
	{
		Goal.Init(1.f, Count * 2);
	}
	else
	{
		TArray<uint8, TInlineAllocator<256>> Sum;
		for (int32 Part = 0; Part < 2; ++Part)
		{
			const TArray<uint64>& Bits = Part ? Eyes->Known : Eyes->Seen;
			for (int32 Row = 0; Row < Across; ++Row)
			{
				Sum.Init(0, Across);
				for (int32 Beside = -1; Beside <= 1; ++Beside)
				{
					const uint64* Line = &Bits[FMath::Clamp(Row + Beside, 0, Across - 1) * Words];
					for (int32 Column = 0; Column < Across; ++Column)
					{
						Sum[Column] += ((Line[Column / 64] >> (Column % 64)) & 1) << (Beside ? 0 : 1);
					}
				}
				for (int32 Column = 0; Column < Across; ++Column)
				{
					Goal[(Row * Across + Column) * 2 + Part] = (Sum[FMath::Max(Column - 1, 0)] + 2 * Sum[Column] + Sum[FMath::Min(Column + 1, Across - 1)]) / 16.f;
				}
			}
		}
	}
	bNews = false;
	const float Most = DeltaTime / FadeSeconds;
	bool bChanged = false, bClear = true;
	for (int32 Index = 0; Index < Count * 2; ++Index)
	{
		const float Now = Shown[Index] < 0.f ? Goal[Index] : FMath::FInterpConstantTo(Shown[Index], Goal[Index], 1.f, Most);
		bChanged |= Now != Shown[Index];
		bClear &= Now >= 1.f;
		Shown[Index] = Now;
	}
	bFading = bChanged;
	if (!bChanged)
	{
		return;
	}
	FColor* Pixels = static_cast<FColor*>(FMemory::Malloc(Count * sizeof(FColor)));
	for (int32 Index = 0; Index < Count; ++Index)
	{
		const float Seen = Shown[Index * 2], Known = Shown[Index * 2 + 1];
		const float Light = Known * FMath::Lerp(DarkLight, 1.f, Seen);
		const FIntPoint At = PixelOf(Index);
		Pixels[At.Y * Across + At.X] = FColor(FMath::RoundToInt32(Seen * 255.f), FMath::RoundToInt32(Known * 255.f), 0, FMath::RoundToInt32((1.f - Light) * 255.f));
	}
	Land->UpdateTextureRegions(0, 1, new FUpdateTextureRegion2D(0, 0, 0, 0, Across, Across), Across * sizeof(FColor), sizeof(FColor), reinterpret_cast<uint8*>(Pixels),
		[](uint8* Old, const FUpdateTextureRegion2D* Region) { FMemory::Free(Old); delete Region; });
	if (Veil && !IsOn() && bClear)
	{
		Veil->bEnabled = false; // it costs nothing more
	}
}
