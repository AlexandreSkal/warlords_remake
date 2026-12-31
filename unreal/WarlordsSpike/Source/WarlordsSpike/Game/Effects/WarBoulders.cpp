#include "Game/Effects/WarBoulders.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarShafts.h"
#include "Game/WarCatalog.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarBody.h"
#include "Game/WarMatch.h"
#include "Game/WarTiming.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	constexpr int32 Most = 96;          // at a time; the one that lies longest leaves first
	constexpr float Heavy = 1500.f;     // cm/s2, as the rocks of the RuneLord
	constexpr float Bounce = 0.22f;     // of its fall
	constexpr float Drag = 330.f;       // cm/s2 it loses while it rolls
	constexpr float Tumbles = 7.f;      // radians a second in the air
	constexpr float DustEvery = 14.f;   // cm of its way, of its tail: closer than a puff is wide, or it falls apart into dots
	constexpr float Wide = 0.47f;       // its radius, of its size
}

void UWarBoulders::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Missiles = Collection.InitializeDependency<UWarMissiles>();
	Effects = Collection.InitializeDependency<UWarEffects>();
	const FString File = FPaths::ProjectDir() / TEXT("../../content/effects/settings.json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TSharedPtr<FJsonObject>* Own = nullptr;
	if (!Missiles || !Effects || !FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json)
		|| !Json->TryGetObjectField(TEXT("boulders"), Own))
	{
		UE_LOG(LogWar, Error, TEXT("no boulders to see: none in %s"), *File);
		return;
	}
	LiesFor = (*Own)->GetNumberField(TEXT("lies"));
	SinksFor = FMath::Max((*Own)->GetNumberField(TEXT("sinks")), 0.01);
	for (const auto& Each : (*Own)->GetObjectField(TEXT("shooters"))->Values)
	{
		SizeOf.Add(FName(*FString(Each.Key)), float(Each.Value->AsNumber()));
	}
	const TSharedPtr<FJsonObject>* Towers = nullptr;
	if ((*Own)->TryGetObjectField(TEXT("rims"), Towers))
	{
		for (const auto& Each : (*Towers)->Values)
		{
			const TSharedPtr<FJsonObject> Rim = Each.Value->AsObject();
			const auto Of = [&](const TCHAR* Name) { return float(Rim->GetNumberField(Name)); };
			Rims.Add(FName(*FString(Each.Key)), {Of(TEXT("out")), Of(TEXT("up")), Of(TEXT("under")), Of(TEXT("wall"))});
		}
	}
	Missiles->OnEnd.AddUObject(this, &UWarBoulders::Ended);
}

void UWarBoulders::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (SizeOf.IsEmpty())
	{
		return;
	}
	UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Warlords/Effects/SM_FxBoulder.SM_FxBoulder"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Shape)
	{
		UE_LOG(LogWar, Warning, TEXT("no SM_FxBoulder: run scripts/ue/make_effects.py"));
	}
	Host = World.SpawnActor<AActor>();
	Look = NewObject<UInstancedStaticMeshComponent>(Host);
	Look->SetStaticMesh(Shape);
	Look->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Look->SetCastShadow(true);
	Look->SetLightingChannels(true, true, false); // the light of the units too, as in his hand (RTSUnitLight)
	// As for the arrows (T611): there they are never missed, and cost draws in every frame.
	Look->bAffectDistanceFieldLighting = false;
	Look->SetAffectDynamicIndirectLighting(false);
	Look->SetReceivesDecals(false);
	Look->RegisterComponent();
	TArray<FTransform> None;
	None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Most);
	Look->AddInstances(None, false, true);
	Boulders.SetNum(Most);
}

bool UWarBoulders::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarBoulders::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarBoulders, STATGROUP_Tickables);
}

bool UWarBoulders::Draws(const FWarShot& Shot) const
{
	return Shot.By.Sheet && Shot.Kind && Shot.Kind->Id == TEXT("rock") && SizeOf.Contains(Shot.By.Sheet->Id);
}

const UWarBoulders::FRim* UWarBoulders::RimOf(const FWarShot& Shot) const
{
	const FRim* Rim = Shot.By.Sheet && Shot.By.Arms ? Rims.Find(Shot.By.Sheet->Id) : nullptr;
	if (!Rim)
	{
		return nullptr;
	}
	const float Far = FVector::Dist2D(Shot.From, Shot.To), Up = Shot.From.Z - Shot.By.Arms->Leaves.Y + Rim->Up, First = Rim->Out * 0.75f;
	return Far > Rim->Out && Shot.At(Shot.Seconds * First / Far).Z >= Up && Shot.At(Shot.Seconds * Rim->Out / Far).Z >= Up ? nullptr : Rim;
}

FVector UWarBoulders::Drawn(const FWarShot& Shot, float Time) const
{
	const FRim* Rim = RimOf(Shot);
	if (!Rim)
	{
		return Shot.At(Time);
	}
	// Up and out over the rim, then down as a thing that falls, in the same time however near. At one who stands closer than the rim reaches
	// it comes in again, but only below what sticks out.
	const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D(UE_SMALL_NUMBER, FVector::ForwardVector);
	const float Foot = Shot.From.Z - Shot.By.Arms->Leaves.Y, Top = Foot + Rim->Up, Out = Rim->Out;
	const float Far = FMath::Max(float(FVector::Dist2D(Shot.From, Shot.To)), Rim->Wall), Over = FMath::Min(Out / Far, 0.45f);
	const float Part = Shot.Seconds > 0.f ? FMath::Clamp(Time / Shot.Seconds, 0.f, 1.f) : 1.f;
	if (Part < Over)
	{
		const float Now = Part / Over;
		return FVector(Shot.From.X, Shot.From.Y, FMath::Lerp(Shot.From.Z, double(Top), double(1.f - FMath::Cube(1.f - Now)))) + Way * (Out * Now);
	}
	const float Now = (Part - Over) / (1.f - Over);
	const float Below = Far >= Out ? 0.f : FMath::Min(FMath::Sqrt(FMath::Max(Rim->Up - Rim->Under, 0.f) / FMath::Max(Top - float(Shot.To.Z), 1.f)), 0.95f);
	FVector At = Shot.From + Way * FMath::Lerp(Out, Far, FMath::Max((Now - Below) / (1.f - Below), 0.f));
	At.Z = FMath::Lerp(double(Top), Shot.To.Z, double(Now * Now));
	return At;
}

int32 UWarBoulders::Seen() const
{
	int32 Count = 0;
	for (const FBoulder& Each : Boulders) { Count += Each.State != EState::None; }
	return Count;
}

float UWarBoulders::GroundAt(const FVector& At) const
{
	FHitResult Hit;
	const FVector Up(0.f, 0.f, 1500.f);
	// Units are pawns and buildings are WorldDynamic, so only the land answers.
	return GetWorld()->LineTraceSingleByObjectType(Hit, At + Up, At - Up, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.ImpactPoint.Z : At.Z;
}

int32 UWarBoulders::Free()
{
	int32 Best = 0;
	for (int32 Index = 0; Index < Boulders.Num(); ++Index)
	{
		if (Boulders[Index].State == EState::None)
		{
			return Index;
		}
		const auto Rank = [&](const FBoulder& One) { return (One.State == EState::Lies ? 0.0 : 1e9) + One.Since; };
		if (Rank(Boulders[Index]) < Rank(Boulders[Best])) { Best = Index; }
	}
	return Best;
}

void UWarBoulders::Show(int32 Index, bool bHidden, float Sunk)
{
	const FBoulder& One = Boulders[Index];
	const float Scale = bHidden || One.State == EState::None ? 0.f : One.Size / 100.f; // the mesh is 1 m across
	Look->UpdateInstanceTransform(Index, FTransform(One.Turn, One.At - FVector(0.f, 0.f, Sunk), FVector(Scale)), true, true, true);
}

void UWarBoulders::Roll(FBoulder& One, float DeltaTime)
{
	const float Radius = One.Size * Wide;
	One.Speed.Z -= Heavy * DeltaTime;
	One.At += One.Speed * DeltaTime;
	const float Floor = GroundAt(One.At) + Radius;
	if (One.At.Z <= Floor)
	{
		if (One.bMissed) // here it strikes the ground, and most of its way is spent
		{
			One.At -= One.Speed * FMath::Min((Floor - One.At.Z) / FMath::Max(-One.Speed.Z, 1.0), double(DeltaTime)); // back to where it touched
			LandedAt = FMath::Abs(float(One.At.Z) - Floor);
			One.bMissed = false;
			const FVector Way = One.Speed.GetSafeNormal2D(), Side(-Way.Y, Way.X, 0.f);
			One.Speed = Way * FMath::FRandRange(200.f, 290.f) + Side * FMath::FRandRange(-40.f, 40.f) + FVector(0.f, 0.f, -500.f);
			if (!UWarSight::Hides(GetWorld(), One.At)) { Knock(FVector(One.At.X, One.At.Y, Floor - Radius + 12.f), Way, One.Blow); }
		}
		One.At.Z = Floor;
		One.Speed.Z = One.Speed.Z < -220.f ? -One.Speed.Z * Bounce : 0.f;
		const FVector Flat(One.Speed.X, One.Speed.Y, 0.f);
		const FVector Slower = Flat.GetSafeNormal() * FMath::Max(float(Flat.Size()) - Drag * DeltaTime, 0.f);
		One.Speed.X = Slower.X;
		One.Speed.Y = Slower.Y;
	}
	const FVector Flat(One.Speed.X, One.Speed.Y, 0.f);
	One.Turn = FQuat(FVector::CrossProduct(FVector::UpVector, Flat).GetSafeNormal(UE_SMALL_NUMBER, FVector::RightVector), Flat.Size() / Radius * DeltaTime) * One.Turn;
}

float UWarBoulders::Overlap() const
{
	float Deepest = 0.f;
	for (int32 A = 0; A < Boulders.Num(); ++A)
	{
		for (int32 B = A + 1; B < Boulders.Num(); ++B)
		{
			const auto Down = [](const FBoulder& One) { return One.State == EState::Falls || (One.State == EState::Lies && !One.bSinks); };
			if (Down(Boulders[A]) && Down(Boulders[B]))
			{
				Deepest = FMath::Max(Deepest, (Boulders[A].Size + Boulders[B].Size) * Wide - float(FVector::Dist(Boulders[A].At, Boulders[B].At)));
			}
		}
	}
	return Deepest;
}

bool UWarBoulders::Part(int32 Index)
{
	bool bTouched = false;
	FBoulder& One = Boulders[Index];
	for (int32 Each = 0; Each < Boulders.Num(); ++Each)
	{
		FBoulder& Other = Boulders[Each];
		if (Each == Index || (Other.State != EState::Falls && Other.State != EState::Lies))
		{
			continue;
		}
		const float Apart = (One.Size + Other.Size) * Wide;
		const FVector Between = One.At - Other.At;
		if (Between.SizeSquared() >= FMath::Square(Apart))
		{
			continue;
		}
		bTouched = true;
		const FVector Off = Between.GetSafeNormal2D(UE_SMALL_NUMBER, One.Speed.GetSafeNormal2D(UE_SMALL_NUMBER, FVector::RightVector));
		const float Short = FMath::Sqrt(FMath::Max(FMath::Square(Apart) - FMath::Square(float(Between.Z)), 0.f)) - float(Between.Size2D());
		const float Share = Other.bSinks ? 1.f : 0.5f; // the one in the ground stays where it is
		One.At += Off * Short * Share;
		One.Speed += Off * FMath::Max(40.f - float(FVector::DotProduct(One.Speed, Off)), 0.f);
		if (!Other.bSinks)
		{
			const float Radius = Other.Size * Wide;
			Other.At -= Off * Short * Share;
			Other.At.Z = FMath::Max(float(Other.At.Z), GroundAt(Other.At) + Radius);
			Other.Turn = FQuat(FVector::CrossProduct(FVector::UpVector, -Off), Short * Share / Radius) * Other.Turn;
			Show(Each, UWarSight::Hides(GetWorld(), Other.At));
		}
	}
	if (!bTouched)
	{
		return false;
	}
	One.At.Z = FMath::Max(float(One.At.Z), GroundAt(One.At) + One.Size * Wide);
	if (One.State != EState::Flies) { Show(Index, UWarSight::Hides(GetWorld(), One.At)); }
	return true;
}

void UWarBoulders::Trail(const FBoulder& One, const FVector& Was)
{
	const FVector Gone = One.At - Was;
	const int32 Puffs = FMath::Min(FMath::CeilToInt32(Gone.Size() / DustEvery), 40);
	for (int32 Each = 0; Each < Puffs; ++Each)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = FMath::Lerp(Was, One.At, (Each + FMath::FRand()) / Puffs) + FMath::VRand() * One.Size * 0.14f;
		New.Speed = Gone.GetSafeNormal2D() * 60.f + FMath::VRand() * 18.f;
		New.Seconds = FMath::FRandRange(0.22f, 0.36f);
		New.Size = One.Size * 0.5f;
		New.Grown = One.Size * 0.85f;
		New.Strength = 0.7f;
		New.Age = 0.04f; // a puff is seen a little after its birth, and by then the boulder is far
		if (FMath::FRand() < 0.03f)
		{
			New.Falls = 980.f;
			New.Size = New.Grown = FMath::FRandRange(3.f, 6.f);
			New.Strength = 2.f; // above 1: earth, not dust
		}
		Effects->Puff(New);
	}
}

void UWarBoulders::Trail(FBoulder& One, const FVector& Was, const FWarShot& Shot, float Before)
{
	const FVector There = One.At;
	const int32 Pieces = RimOf(Shot) ? 8 : 1;
	FVector Last = Was;
	for (int32 Piece = 1; Piece <= Pieces; ++Piece)
	{
		One.At = Piece == Pieces ? There : Drawn(Shot, FMath::Lerp(Before, One.Seen, float(Piece) / Pieces));
		Trail(One, Last);
		Last = One.At;
	}
}

void UWarBoulders::Tick(float DeltaTime)
{
	WAR_TIME(Boulders);
	Super::Tick(DeltaTime);
	if (!Look || GetWorld()->IsPaused())
	{
		return;
	}
	const double Now = GetWorld()->GetTimeSeconds();
	for (const FWarShot& Shot : Missiles->InTheAir())
	{
		if (Shot.Wait > 0.f || !Draws(Shot))
		{
			continue;
		}
		int32 Index = Boulders.IndexOfByPredicate([&](const FBoulder& Each) { return Each.State == EState::Flies && Each.Shot == Shot.Id; });
		if (Index == INDEX_NONE)
		{
			Index = Free();
			Boulders[Index] = {EState::Flies, Shot.Id, Shot.From, FVector::ZeroVector, FQuat(FMath::VRand(), FMath::FRand() * UE_TWO_PI), SizeOf[Shot.By.Sheet->Id], Now};
		}
		FBoulder& One = Boulders[Index];
		const FVector Was = One.At, Way = (Shot.To - Shot.From).GetSafeNormal2D();
		const float Before = One.Seen;
		One.Seen = Shot.Seen;
		One.At = Drawn(Shot, One.Seen);
		One.Turn = FQuat(FVector::CrossProduct(FVector::UpVector, Way).GetSafeNormal(UE_SMALL_NUMBER, FVector::RightVector), Tumbles * DeltaTime) * One.Turn;
		const bool bHidden = UWarSight::Hides(GetWorld(), One.At);
		Show(Index, bHidden);
		if (!bHidden) { Trail(One, Was, Shot, Before); }
	}
	bool bPushed = false;
	for (int32 Index = 0; Index < Boulders.Num(); ++Index)
	{
		FBoulder& One = Boulders[Index];
		if (One.State == EState::Falls)
		{
			const FVector Was = One.At;
			const bool bFlew = One.bMissed;
			for (float Left = FMath::Min(DeltaTime, 0.25f); Left > 0.f; Left -= 0.02f)
			{
				Roll(One, FMath::Min(Left, 0.02f));
				bPushed |= Part(Index);
			}
			if (bFlew && !UWarSight::Hides(GetWorld(), One.At)) { Trail(One, Was); }
			Show(Index, UWarSight::Hides(GetWorld(), One.At));
			if (One.Speed.IsNearlyZero(1.0) || Now - One.Since > 4.0)
			{
				One.State = EState::Lies;
				One.bSinks = false;
				One.Since = Now;
			}
		}
		else if (One.State == EState::Lies && Now > One.Since + LiesFor)
		{
			const float Gone = float(Now - One.Since - LiesFor) / SinksFor;
			const bool bHidden = UWarSight::Hides(GetWorld(), One.At);
			if (!One.bSinks && !bHidden) { Rim(One); }
			One.bSinks = true;
			if (Gone >= 1.f) { One.State = EState::None; }
			Show(Index, bHidden, One.Size * Gone);
		}
	}
	// One that is pushed may meet a third.
	for (int32 Time = 0; bPushed && Time < 4; ++Time)
	{
		bPushed = false;
		for (int32 Index = 0; Index < Boulders.Num(); ++Index)
		{
			if (Boulders[Index].State == EState::Falls || (Boulders[Index].State == EState::Lies && !Boulders[Index].bSinks)) { bPushed |= Part(Index); }
		}
	}
}

void UWarBoulders::Ended(const FWarShot& Shot, const FVector& At)
{
	const int32 Index = Boulders.IndexOfByPredicate([&](const FBoulder& Each) { return Each.State == EState::Flies && Each.Shot == Shot.Id; });
	if (Index == INDEX_NONE)
	{
		return;
	}
	FBoulder& One = Boulders[Index];
	float Over = UWarShafts::SeenToStrike(Shot);
	const bool bRim = RimOf(Shot) != nullptr;
	const UWarBody* Hit = bRim && !Shot.bLanded && !Shot.Struck.IsEmpty() ? Shot.Struck.CreateConstIterator()->Get() : nullptr;
	const bool bOnHim = Hit && Hit->DistanceTo(Shot.To) <= 60.f;
	Over = bOnHim || (bRim && Shot.bLanded) ? Shot.Seconds : Over; // it falls from above, so it is down only at the end
	const FVector Was = One.At;
	const float Before = One.Seen;
	One.Seen = FMath::Max(Over, Before);
	One.At = Drawn(Shot, Over);
	if (bOnHim) // on the side of him it came from, or he would hide the blow
	{
		const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D();
		One.At += FVector(0.f, 0.f, 30.f) - Way * FMath::Clamp(float(FVector::Dist2D(One.At, Shot.From)) - RimOf(Shot)->Wall, 0.f, Hit->Radius());
	}
	if (bRim && !UWarSight::Hides(GetWorld(), One.At)) { Trail(One, Was, Shot, Before); }
	One.State = EState::Falls;
	One.Since = GetWorld()->GetTimeSeconds();
	const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D(), Side(-Way.Y, Way.X, 0.f);
	One.bMissed = Shot.Struck.IsEmpty() || (bRim && Shot.bLanded);
	One.Blow = bRim ? 1.1f : 0.65f;
	if (One.bMissed) // the rule ends its way at the height of a breast; to be seen it goes on until it meets the ground
	{
		One.Speed = ((One.At - Drawn(Shot, Over - 0.02f)) / 0.02f).GetClampedToMaxSize(3000.0);
		return;
	}
	// Off somebody it drops before his feet.
	One.Speed = Way * FMath::FRandRange(50.f, 110.f) * (bRim && FVector::Dist2D(One.At, Shot.From) < 350.0 ? 1.f : -1.f) + // not back into the wall it came over
		 Side * FMath::FRandRange(-90.f, 90.f) - FVector(0.f, 0.f, 60.f);
	if (!UWarSight::Hides(GetWorld(), One.At))
	{
		Knock(One.At, Way, 1.f);
	}
}

void UWarBoulders::Rim(const FBoulder& One)
{
	const float Radius = One.Size * Wide;
	for (int32 Index = 0; Index < 18; ++Index)
	{
		const float Turn = (Index + FMath::FRand()) / 18.f * UE_TWO_PI;
		const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), 0.f);
		const bool bEarth = Index % 3 != 0;
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = One.At + Out * Radius * 0.8f - FVector(0.f, 0.f, Radius * 0.85f);
		New.Speed = Out * FMath::FRandRange(10.f, 30.f) + FVector(0.f, 0.f, bEarth ? 60.f : 12.f);
		New.Falls = bEarth ? 300.f : 0.f;
		New.Seconds = SinksFor * FMath::FRandRange(0.5f, 0.9f);
		New.Size = bEarth ? FMath::FRandRange(3.f, 6.f) : 14.f;
		New.Grown = bEarth ? New.Size : 30.f;
		New.Strength = bEarth ? 2.f : 0.5f; // above 1: earth, not dust
		Effects->Puff(New);
	}
}

void UWarBoulders::Knock(const FVector& At, const FVector& Way, float Size)
{
	for (int32 Index = 0; Index < 14; ++Index)
	{
		const float Turn = Index / 14.f * UE_TWO_PI + FMath::FRand() * 0.5f;
		const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), FMath::FRandRange(-0.3f, 0.8f));
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = At + Out * 16.f * Size;
		New.Speed = (Out * FMath::FRandRange(40.f, 125.f) - Way * 45.f) * Size;
		New.Seconds = FMath::FRandRange(0.45f, 0.85f);
		New.Size = 26.f * Size;
		New.Grown = FMath::FRandRange(48.f, 82.f) * Size;
		New.Strength = FMath::FRandRange(0.55f, 0.95f);
		Effects->Puff(New);
	}
	for (int32 Index = 0; Index < 26; ++Index)
	{
		const float Turn = FMath::FRand() * UE_TWO_PI;
		FWarPuff New; // clods of earth, a few large ones and many small
		New.Kind = EWarPuff::Dust;
		New.At = At + FMath::VRand() * 12.f * Size;
		New.Speed = FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * FMath::FRandRange(30.f, 150.f) * Size - Way * 70.f * Size + FVector(0.f, 0.f, FMath::FRandRange(120.f, 330.f) * Size);
		New.Falls = 980.f;
		New.Seconds = FMath::FRandRange(0.45f, 0.75f);
		New.Size = New.Grown = (Index < 3 ? FMath::FRandRange(8.f, 10.f) : FMath::FRandRange(2.f, 6.f)) * Size;
		New.Strength = 2.f;
		Effects->Puff(New);
	}
}
