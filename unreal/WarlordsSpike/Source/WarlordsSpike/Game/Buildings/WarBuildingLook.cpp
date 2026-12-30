#include "Game/Buildings/WarBuildingLook.h"

#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarGateAreas.h"
#include "Game/Buildings/WarRuins.h"
#include "Game/WarCatalog.h"
#include "Game/WarStandIn.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "NavAreas/NavArea_Null.h"
#include "NavigationSystem.h"
#include "RTSBuilding.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	constexpr float BlockHeight = 400.f;
	const FLinearColor Stone(0.22f, 0.21f, 0.20f);
	const FLinearColor Dark(0.07f, 0.065f, 0.06f);
	const FLinearColor Wood(0.16f, 0.09f, 0.045f);

	/** Places and widths are shares of the footprint, heights cm. */
	struct FShape
	{
		const TCHAR* Mesh;
		FVector Foot;
		FVector Size;
		FLinearColor Colour;
		bool bSide = false; // in the colour of its side
	};

	const TArray<FShape>& Shapes(FName Type)
	{
		static const TCHAR* Cube = TEXT("Cube");
		static const TCHAR* Drum = TEXT("Cylinder");
		static const TCHAR* Cone = TEXT("Cone");
		static const TCHAR* Ball = TEXT("Sphere");
		static const FLinearColor None = FLinearColor::White;
		static const TMap<FName, TArray<FShape>> All = {
			// A keep between four towers.
			{TEXT("citadel"), {{Cube, {-0.05, 0, 0}, {0.6, 0.6, 700}, Stone}, {Drum, {-0.3, -0.35, 0}, {0.2, 0.2, 900}, Stone}, {Drum, {-0.3, 0.35, 0}, {0.2, 0.2, 900}, Stone},
				{Drum, {0.25, -0.35, 0}, {0.2, 0.2, 900}, Stone}, {Drum, {0.25, 0.35, 0}, {0.2, 0.2, 900}, Stone}, {Cone, {-0.05, 0, 700}, {0.5, 0.5, 400}, None, true}}},
			// A long hall with a round gatehouse.
			{TEXT("armory"), {{Cube, {-0.05, 0, 0}, {0.45, 0.85, 350}, Stone}, {Cube, {-0.05, 0, 350}, {0.25, 0.85, 130}, Wood}, {Drum, {0.28, 0, 0}, {0.3, 0.3, 550}, Stone}, {Cone, {0.28, 0, 550}, {0.34, 0.34, 200}, None, true}}},
			// Low and wide, with a high chimney.
			{TEXT("foundry"), {{Cube, {0, 0, 0}, {0.6, 0.75, 260}, Dark}, {Drum, {-0.15, 0.25, 0}, {0.18, 0.16, 950}, Stone}, {Cube, {0.1, -0.1, 260}, {0.3, 0.4, 90}, None, true}}},
			// An open shed: a roof on posts beside a house.
			{TEXT("workshop"), {{Cube, {0, -0.25, 0}, {0.7, 0.4, 330}, Wood}, {Cube, {0, 0.25, 230}, {0.75, 0.45, 30}, None, true}, {Drum, {0.3, 0.42, 0}, {0.06, 0.06, 230}, Wood}, {Drum, {-0.3, 0.42, 0}, {0.06, 0.06, 230}, Wood}}},
			// Two great tents.
			{TEXT("trading-post"), {{Drum, {-0.05, -0.18, 0}, {0.5, 0.42, 160}, Wood}, {Cone, {-0.05, -0.18, 160}, {0.6, 0.5, 380}, None, true}, {Cone, {0.1, 0.27, 0}, {0.35, 0.3, 300}, Wood}}},
			// A squat drum with a ball on it.
			{TEXT("mortar"), {{Drum, {0, 0, 0}, {0.8, 0.65, 200}, Stone}, {Ball, {0, 0, 130}, {0.45, 0.36, 180}, Dark}, {Drum, {0, 0, 0}, {0.9, 0.72, 50}, None, true}}},
			// Three round vats beside a house.
			{TEXT("brewery"), {{Cube, {-0.1, 0.2, 0}, {0.6, 0.45, 380}, Stone}, {Ball, {-0.2, -0.3, 0}, {0.32, 0.23, 300}, Wood}, {Ball, {0.15, -0.3, 0}, {0.32, 0.23, 300}, Wood}, {Cube, {-0.1, 0.2, 380}, {0.4, 0.45, 100}, None, true}}},
			// A nest on a high mast.
			{TEXT("eyrie"), {{Drum, {0, 0, 0}, {0.35, 0.21, 1000}, Stone}, {Drum, {0, 0, 1000}, {0.9, 0.55, 60}, Wood}, {Cone, {0, 0, 1060}, {0.35, 0.21, 200}, None, true}}},
			// A dome.
			{TEXT("college"), {{Cube, {0, 0, 0}, {0.75, 0.75, 350}, Stone}, {Ball, {0, 0, 150}, {0.65, 0.65, 520}, None, true}}},
			{TEXT("tower"), {{Drum, {0, 0, 0}, {0.6, 0.6, 750}, Stone}, {Cube, {0, 0, 750}, {0.65, 0.65, 120}, None, true}}},
			// Walls (T570): the square block, and what stands between two of them, along Y. The walkway of stone is 210 cm high in the match.
			{TEXT("wall"), {{Cube, {0, 0, 0}, {1, 1, 480}, Stone}, {Cube, {0, 0, 480}, {0.84, 0.84, 60}, Dark}, {Cube, {0, 0, 540}, {0.35, 0.35, 40}, None, true}}},
			{TEXT("wall-section"), {{Cube, {0, 0, 0}, {0.8, 1, 420}, Stone}, {Cube, {0.36, 0, 420}, {0.08, 1, 60}, Stone}, {Cube, {-0.36, 0, 420}, {0.08, 1, 60}, Stone},
				{Cube, {0.36, 0, 480}, {0.08, 0.45, 40}, Stone}, {Cube, {-0.36, 0, 480}, {0.08, 0.45, 40}, Stone}}},
			{TEXT("wall-gate"), {{Cube, {0, -0.46, 0}, {1, 0.08, 560}, Stone}, {Cube, {0, 0.46, 0}, {1, 0.08, 560}, Stone}, {Cube, {0, 0, 440}, {0.7, 0.84, 120}, Stone}, {Cube, {0, 0, 560}, {0.3, 0.3, 50}, None, true}}},
			{TEXT("rampart"), {{Cube, {0, 0, 0}, {0.8, 0.8, 380}, Wood}, {Cone, {0, 0, 380}, {1, 1, 110}, Dark}, {Cube, {0, 0, 470}, {0.2, 0.2, 40}, None, true}}},
			{TEXT("rampart-section"), {{Cube, {0, 0, 0}, {0.25, 1, 370}, Wood}, {Cube, {0.18, 0, 230}, {0.12, 1, 40}, Dark}, {Cube, {-0.18, 0, 230}, {0.12, 1, 40}, Dark}}},
			{TEXT("rampart-gate"), {{Cube, {0, -0.46, 0}, {0.5, 0.08, 480}, Wood}, {Cube, {0, 0.46, 0}, {0.5, 0.08, 480}, Wood}, {Cube, {0, 0, 420}, {0.3, 0.84, 50}, Dark}, {Cube, {0, 0, 470}, {0.2, 0.2, 40}, None, true}}}};
		static const TArray<FShape> Other = {{Cube, {0, 0, 0}, {0.8, 0.8, 350}, Stone}, {Cube, {0, 0, 350}, {0.3, 0.3, 80}, None, true}};
		const TArray<FShape>* Found = All.Find(Type);
		return Found ? *Found : Other;
	}
}

AWarPlainBuilding::AWarPlainBuilding()
{
	bReplicates = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Foot")));
	Rising = CreateDefaultSubobject<USceneComponent>(TEXT("Rising"));
	Rising->SetupAttachment(GetRootComponent());
}

void AWarPlainBuilding::Clear()
{
	for (UStaticMeshComponent* Each : Parts) { Each->DestroyComponent(); }
	Parts.Reset();
	Coloured.Reset();
	bMade = false;
}

bool AWarPlainBuilding::ShowWall(const FWarBuildingPlan& Plan, const FLinearColor& Colour, float Built, const FWarWallLook& Look)
{
	const bool bNow = Built >= 1.f;
	if (!bMade || Made != Look || bWhole != bNow)
	{
		const TArray<WarWallLook::FPart> Wanted = WarWallLook::PartsOf(Plan, Look, bNow);
		if (Wanted.IsEmpty())
		{
			return false;
		}
		Clear();
		bMade = bModel = true;
		bWhole = bNow;
		Made = Look;
		if (Look.bOnGrid)
		{
			Rising->SetWorldRotation(FRotator::ZeroRotator);
		}
		for (const WarWallLook::FPart& Each : Wanted)
		{
			UStaticMeshComponent* Part = WarBuildingLook::Piece(*this, *Rising, *Each.Mesh);
			Part->SetRelativeTransform(FTransform(FRotator(0.f, Each.Yaw, 0.f), Each.At, FVector(War::ModelScale())));
			Part->SetCastShadow(!Each.Mesh->GetName().EndsWith(TEXT("Fire")));
			Part->RegisterComponent();
			Parts.Add(Part);
		}
	}
	if (!bModel)
	{
		return false; // it is put together from plain shapes, which Show() raises
	}
	for (UStaticMeshComponent* Each : Parts)
	{
		Each->SetCustomPrimitiveDataFloat(0, FMath::Clamp(Built, 0.f, 1.f)); // as RTSBuilding.cpp gives them
		Each->SetCustomPrimitiveDataVector3(1, FVector(Colour.R, Colour.G, Colour.B));
	}
	return true;
}

void AWarPlainBuilding::Show(FName Type, const FWarBuildingPlan& Plan, const FLinearColor& Colour, float Built, const FWarWallLook& Look)
{
	if (ShowWall(Plan, Colour, Built, Look))
	{
		return;
	}
	const EWarWallShape Shape = Look.Shape;
	if (Look.bShut && !Door)
	{
		const float Cell = War::BuildCell();
		Door = WarBuildingLook::Part(*this, *Rising, TEXT("Cube"), FVector::ZeroVector, FVector(0.1f * Plan.Size.X * Cell, 0.86f * Plan.Size.Y * Cell, 430.f * War::ModelScale()), Wood);
	}
	if (Door)
	{
		Door->SetVisibility(Look.bShut);
	}
	const FVector Share(1.f, UWarWalls::IsAslant(Shape) ? 1.8f : 1.f, FMath::Clamp(Built, 0.04f, 1.f)); // aslant into the blocks at its ends
	if (!Rising->GetRelativeScale3D().Equals(Share))
	{
		Rising->SetRelativeScale3D(Share);
	}
	const bool bSection = Shape != EWarWallShape::Post;
	if (bMade && bSection != (Made.Shape != EWarWallShape::Post))
	{
		Clear();
	}
	Made = Look;
	if (bSection)
	{
		Rising->SetWorldRotation(FRotator(0.f, UWarWalls::YawOf(Shape), 0.f)); // it is made along Y
	}
	if (!bMade)
	{
		bMade = true;
		const FVector Room(Plan.Size.X * War::BuildCell(), Plan.Size.Y * War::BuildCell(), War::ModelScale());
		for (const FShape& Each : Shapes(bSection ? FName(Type.ToString() + TEXT("-section")) : Type))
		{
			UStaticMeshComponent* Part = WarBuildingLook::Part(*this, *Rising, Each.Mesh, Each.Foot * Room, Each.Size * Room, Each.bSide ? Colour : Each.Colour);
			Parts.Add(Part);
			if (Each.bSide)
			{
				Coloured.Add(Part);
			}
		}
		return;
	}
	for (UStaticMeshComponent* Each : Coloured)
	{
		WarStandIn::Paint(*Each, Colour);
	}
}

/** Without this a material asks for its shaders when it is first seen, and that frame is drawn in the grey of the engine: a building flashed as it was finished (T687). */
static void AskForShaders(const UClass* Class)
{
	const ARTSBuilding* Look = Class ? Cast<ARTSBuilding>(Class->GetDefaultObject()) : nullptr;
	if (!Look || !FApp::CanEverRender())
	{
		return;
	}
	for (const UStaticMesh* Mesh : {Look->Site.Get(), Look->Finished.Get(), Look->FromBelow.Get(), Look->Rubble.Get()})
	{
		for (int32 Index = 0; Mesh && Index < Mesh->GetStaticMaterials().Num(); ++Index)
		{
			UMaterialInterface* Paint = Mesh->GetMaterial(Index);
			if (Paint && !Paint->IsComplete())
			{
				Paint->CacheShaders(EMaterialShaderPrecompileMode::Default); // in the background
			}
		}
	}
}

UClass* WarBuildingLook::ModelOf(const FString& Name)
{
	static TMap<FString, TWeakObjectPtr<UClass>> Known; // looking for one that is not there is slow
	static TSet<FString> Missing;
	if (const TWeakObjectPtr<UClass>* Found = Known.Find(Name); Found && Found->IsValid())
	{
		return Found->Get();
	}
	if (Name.IsEmpty() || Missing.Contains(Name))
	{
		return nullptr;
	}
	UClass* Class = LoadClass<AActor>(nullptr, *FString::Printf(TEXT("/Game/Warlords/%s/BP_%s.BP_%s_C"), *Name, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	Class ? (void)Known.Add(Name, Class) : (void)Missing.Add(Name);
	AskForShaders(Class);
	return Class;
}

FString WarBuildingLook::AssetName(const FString& Name)
{
	return Name.Replace(TEXT(" "), TEXT("")).Replace(TEXT("'"), TEXT("")); // an apostrophe ends the path of an asset
}

FName WarBuildingLook::StyleOf(FName Race)
{
	static TMap<FName, FName> Known;
	if (const FName* Found = Known.Find(Race))
	{
		return *Found;
	}
	FString Text;
	FString Style;
	TSharedPtr<FJsonObject> Json;
	const FString File = FWarCatalog::ContentFolder() / TEXT("art") / Race.ToString() / TEXT("style.json");
	if (FFileHelper::LoadFileToString(Text, *File, FFileHelper::EHashOptions::None, FILEREAD_Silent) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json)
	{
		Json->TryGetStringField(TEXT("gameStyle"), Style);
	}
	return Known.Add(Race, FName(*Style));
}

UClass* WarBuildingLook::ClassOf(FName Type, int32 Level, FName Style)
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	const FString Name = Sheet ? AssetName(Sheet->Name) : FString();
	FString Suffix; // granite-iron is GraniteIron
	TArray<FString> Words;
	(Style.IsNone() ? FString() : Style.ToString()).ParseIntoArray(Words, TEXT("-"));
	for (const FString& Word : Words)
	{
		Suffix += Word.Left(1).ToUpper() + Word.Mid(1);
	}
	for (const FString& End : {Suffix, FString()})
	{
		for (int32 Own = Name.IsEmpty() ? 0 : FMath::Max(Level, 1); Own > 0; --Own)
		{
			if (UClass* Class = ModelOf(Name + (Own > 1 ? FString::FromInt(Own) : FString()) + End))
			{
				return Class;
			}
		}
	}
	return AWarPlainBuilding::StaticClass();
}

UClass* WarBuildingLook::ClassOf(FName Type, int32 Level)
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	return ClassOf(Type, Level, Sheet ? StyleOf(Sheet->Race) : FName());
}

UStaticMeshComponent* WarBuildingLook::Piece(AActor& Actor, USceneComponent& On, UStaticMesh& Mesh)
{
	UStaticMeshComponent* Made = NewObject<UStaticMeshComponent>(&Actor);
	Made->SetMobility(EComponentMobility::Movable);
	Made->SetCanEverAffectNavigation(false); // before the mesh, or that puts the part in the way of units for good
	Made->SetStaticMesh(&Mesh);
	Made->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	Made->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Made->SetCollisionObjectType(ECC_WorldDynamic);
	Made->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	Made->SetupAttachment(&On);
	return Made;
}

UStaticMeshComponent* WarBuildingLook::Part(AActor& Actor, USceneComponent& On, const TCHAR* Shape, const FVector& Foot, const FVector& Size, const FLinearColor& Colour)
{
	UStaticMeshComponent* Made = Piece(Actor, On, *WarStandIn::Shape(Shape));
	Made->SetRelativeLocation(Foot + FVector(0.f, 0.f, Size.Z * 0.5f));
	Made->SetRelativeScale3D(Size / 100.f);
	Made->RegisterComponent();
	WarStandIn::Paint(*Made, Colour);
	return Made;
}

void WarBuildingLook::Block(AActor& Actor, const FWarBuildingPlan& Plan)
{
	if (UStaticMeshComponent* Model = Cast<UStaticMeshComponent>(Actor.GetRootComponent()))
	{
		// The rules know the cells only, so the shape of the model must not stand in anybody's way.
		Model->SetCanEverAffectNavigation(false);
		Model->SetCollisionObjectType(ECC_WorldDynamic);
		Model->SetCollisionResponseToAllChannels(ECR_Ignore);
		Model->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	}
	const double Worn = Actor.GetActorScale3D().X; // a model is not as large as it was made
	for (const FBox2D& Each : Plan.Blocks)
	{
		UBoxComponent* Wall = NewObject<UBoxComponent>(&Actor);
		Wall->SetBoxExtent(FVector(Each.GetExtent(), BlockHeight * 0.5f) / Worn);
		Wall->SetCollisionProfileName(UCollisionProfile::BlockAllDynamic_ProfileName); // not WorldStatic: that is the ground
		if (Plan.Walkway > 0.f)
		{
			Wall->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore); // a click finds who stands on top
		}
		Wall->bDynamicObstacle = true;
		Wall->SetAreaClassOverride(UNavArea_Null::StaticClass());
		Wall->SetCanEverAffectNavigation(true);
		Wall->SetupAttachment(Actor.GetRootComponent());
		Wall->SetRelativeLocation(FVector(Each.GetCenter(), BlockHeight * 0.5f - 50.f) / Worn); // from below the ground, which may slope
		Wall->RegisterComponent();
	}
}

void WarBuildingLook::Lay(AActor& Piece, const FWarBuildingPlan& Plan, EWarWallShape Shape)
{
	const bool bAslant = UWarWalls::IsAslant(Shape);
	const double Worn = Piece.GetActorScale3D().X;
	Piece.ForEachComponent<UBoxComponent>(false, [&](UBoxComponent* Each)
	{
		const FVector2D Size = bAslant ? UWarWalls::AslantHalf() : FVector2D(Plan.Blocks[0].GetExtent());
		const FVector Extent(Size / Worn, Each->GetUnscaledBoxExtent().Z);
		if (!Each->GetUnscaledBoxExtent().Equals(Extent, 0.1))
		{
			Each->SetBoxExtent(Extent);
			bAslant ? Each->SetWorldRotation(FRotator(0.f, UWarWalls::YawOf(Shape), 0.f)) : Each->SetRelativeRotation(FRotator::ZeroRotator);
			FNavigationSystem::UpdateComponentData(*Each);
		}
	});
}

void WarBuildingLook::Open(AActor& Gate, int32 Side)
{
	UClass* const Area = WarGate::AreaOf(Side) ? WarGate::AreaOf(Side) : UNavArea_Null::StaticClass();
	Gate.ForEachComponent<UBoxComponent>(false, [&](UBoxComponent* Each)
	{
		if (Each->GetDesiredAreaClass() != Area)
		{
			Each->SetAreaClassOverride(Area);
			Each->SetCollisionResponseToChannel(ECC_Pawn, WarGate::AreaOf(Side) ? ECR_Ignore : ECR_Block);
			FNavigationSystem::UpdateComponentData(*Each);
		}
	});
}

TArray<UStaticMeshComponent*> WarBuildingLook::Flags(AActor& Actor, const FWarBuildingPlan& Plan, const FLinearColor& Colour)
{
	TArray<UStaticMeshComponent*> Made;
	if (const ARTSBuilding* Model = Cast<ARTSBuilding>(&Actor); Model && !Model->bStandInFlags)
	{
		return Made;
	}
	for (const float Right : {-1.f, 1.f})
	{
		const FVector Foot = FVector(Plan.Size.X - 1, Right * (Plan.Size.Y - 1), 0.f) * (War::BuildCell() * 0.5f / Actor.GetActorScale3D().X);
		Part(Actor, *Actor.GetRootComponent(), TEXT("Cylinder"), Foot, FVector(12.f, 12.f, 520.f), FLinearColor(0.1f, 0.06f, 0.03f));
		Made.Add(Part(Actor, *Actor.GetRootComponent(), TEXT("Cube"), Foot + FVector(0.f, 70.f, 360.f), FVector(6.f, 130.f, 150.f), Colour));
	}
	return Made;
}

AActor* WarBuildingLook::Ghost(const AActor& Of, FName Type, const FLinearColor& Colour, float Built)
{
	FActorSpawnParameters Always;
	Always.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* Made = Of.GetWorld()->SpawnActor<AActor>(ClassOf(Type), Of.GetActorTransform(), Always);
	if (!Made)
	{
		return nullptr;
	}
	Made->SetReplicates(false);
	Made->SetActorScale3D(FVector(Made->IsA<ARTSBuilding>() ? War::ModelScale() : 1.f)); // plain shapes are made as large as they are
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type);
	if (ARTSBuilding* Model = Cast<ARTSBuilding>(Made))
	{
		if (const ARTSBuilding* Seen = Cast<ARTSBuilding>(&Of))
		{
			Model->Wear(*Seen); // of the level it had
		}
		Model->SetBanners(Colour);
		Model->SetProgress(Built);
		Flags(*Made, Plan, Colour);
	}
	else if (AWarPlainBuilding* Plain = Cast<AWarPlainBuilding>(Made))
	{
		const AWarPlainBuilding* Seen = Cast<AWarPlainBuilding>(&Of);
		Plain->Show(Type, Plan, Colour, Built, Seen ? Seen->Look() : FWarWallLook());
	}
	Made->ForEachComponent<UPrimitiveComponent>(false, [](UPrimitiveComponent* Each)
	{
		Each->SetCanEverAffectNavigation(false);
		Each->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	});
	return Made;
}

AActor* WarBuildingLook::InHand(UWorld& World, FName Type, const FLinearColor& Colour)
{
	UMaterialInterface* Look = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Buildings/M_Placing.M_Placing"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Look)
	{
		static bool bTold = false;
		UE_CLOG(!bTold, LogWar, Warning, TEXT("no M_Placing: run scripts/ue/make_placing.py. A building in hand shows only its grid"));
		bTold = true;
		return nullptr;
	}
	FActorSpawnParameters Always;
	Always.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	// Far below the land until nothing of it can touch the paths of the units.
	AActor* Made = World.SpawnActor<AActor>(ClassOf(Type), FTransform(FVector(0.f, 0.f, -100000.f)), Always);
	if (!Made)
	{
		return nullptr;
	}
	Made->SetReplicates(false);
	if (ARTSBuilding* Model = Cast<ARTSBuilding>(Made))
	{
		Model->SetActorScale3D(FVector(War::ModelScale()));
		Model->SetBanners(Colour);
		Model->SetFire(false);
		Model->SetProgress(1.f);
		Flags(*Made, FWarBuildingPlan::Of(Type), Colour);
	}
	else if (AWarPlainBuilding* Plain = Cast<AWarPlainBuilding>(Made))
	{
		Plain->Show(Type, FWarBuildingPlan::Of(Type), Colour, 1.f);
	}
	Made->SetActorTickEnabled(false);
	Made->ForEachComponent<UPrimitiveComponent>(false, [&](UPrimitiveComponent* Each)
	{
		Each->SetCanEverAffectNavigation(false);
		Each->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Each->SetCastShadow(false);
		for (int32 Slot = 0; Slot < Each->GetNumMaterials(); ++Slot)
		{
			const UMaterialInterface* Own = Each->GetMaterial(Slot);
			UMaterialInstanceDynamic* Mine = UMaterialInstanceDynamic::Create(Look, Made);
			UTexture* Paint = nullptr;
			FLinearColor Flat;
			if (Own && Own->GetTextureParameterValue(FName(TEXT("color")), Paint) && Paint)
			{
				Mine->SetTextureParameterValue(TEXT("color"), Paint);
			}
			else if (Own && Own->GetVectorParameterValue(FName(TEXT("Color")), Flat))
			{
				Mine->SetVectorParameterValue(TEXT("Flat"), Flat);
			}
			Each->SetMaterial(Slot, Mine);
		}
	});
	return Made;
}

void WarBuildingLook::ShowFree(AActor& InHand, bool bFree)
{
	InHand.ForEachComponent<UPrimitiveComponent>(false, [&](UPrimitiveComponent* Each)
	{
		for (int32 Slot = 0; Slot < Each->GetNumMaterials(); ++Slot)
		{
			if (UMaterialInstanceDynamic* Mine = Cast<UMaterialInstanceDynamic>(Each->GetMaterial(Slot)))
			{
				Mine->SetVectorParameterValue(TEXT("Tint"), bFree ? FLinearColor(0.1f, 0.9f, 0.2f) : FLinearColor(1.f, 0.05f, 0.03f));
				Mine->SetScalarParameterValue(TEXT("TintShare"), bFree ? 0.12f : 0.65f);
			}
		}
	});
}

void WarBuildingLook::Fall(AActor& Actor, const FWarBuildingPlan& Plan)
{
	FActorSpawnParameters Always;
	Always.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	if (AWarRuins* Ruins = Actor.GetWorld()->SpawnActor<AWarRuins>(AWarRuins::StaticClass(), Actor.GetActorTransform(), Always))
	{
		Ruins->Begin(Actor, Plan);
	}
	if (ARTSBuilding* Model = Cast<ARTSBuilding>(&Actor))
	{
		Model->SetProgress(0.f); // its fires and smoke go out; before the rest, for another mesh brings its own walls along
	}
	Actor.ForEachComponent<UPrimitiveComponent>(false, [](UPrimitiveComponent* Each)
	{
		Each->SetCanEverAffectNavigation(false);
		Each->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Each->SetVisibility(false);
	});
}
