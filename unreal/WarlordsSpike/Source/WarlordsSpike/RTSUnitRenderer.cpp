#include "RTSUnitRenderer.h"

#include "Game/WarTiming.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSequenceTransformProviderBuilder.h"
#include "Animation/AnimSequenceTransformProviderData.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Character.h"
#include "GameFramework/PawnMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "RTSUnitClips.h"
#include "RTSUnitMovement.h"
#include "SceneView.h"

static TAutoConsoleVariable<bool> CVarGpuUnits(TEXT("warlords.GpuUnits"), true,
	TEXT("Draw and animate units with URTSUnitClips on the GPU; 0 uses each unit's own skeleton."));

namespace
{
	// Two limits, or a unit pushed around at a low speed would flicker between clips.
	constexpr float StartMoving = 30.f, StopMoving = 10.f; // cm/s
	constexpr float KeepGait = 1.1f; // how far past the middle a unit keeps its walk or its run
	constexpr float BlendTime = 0.2f;
	constexpr int32 ClothFloats = 3; // custom data of an instance: the colour M_LightUnit dyes its cloth
	constexpr float LeastStand = 5.f, MostStand = 15.f; // seconds from one IdleExtra to the next
	// A unit that neither moved nor turned is looked at once in so many frames, for a mesh moved on it.
	constexpr uint32 LookEvery = 8;
	// The engine calls a thing rendered for 0.2 s after it was last marked.
	constexpr float SeenEvery = 0.1f;
	// Of machines: how far over and under a wheel its ground is looked for, the steepest it leans and how fast.
	constexpr double WheelReach = 150.0, Steepest = 0.7, LeanRate = 9.0, FallRate = 3.0;
	constexpr float LiftSpread = 0.2f; // of its Lift one hangs higher or lower than the next: they pass over each other
	constexpr float LiftRate = 4.f; // of its whole Lift a flier goes up or down in a second
}

bool FRTSUnitRest::On(TConstArrayView<FVector> Ground, FRTSUnitRest& Rest)
{
	if (Ground.Num() < 3)
	{
		return false;
	}
	FVector Middle = FVector::ZeroVector;
	for (const FVector& Each : Ground) { Middle += Each / Ground.Num(); }
	double XX = 0.0, XY = 0.0, YY = 0.0, XZ = 0.0, YZ = 0.0;
	for (const FVector& Each : Ground)
	{
		const FVector D = Each - Middle;
		XX += D.X * D.X; XY += D.X * D.Y; YY += D.Y * D.Y; XZ += D.X * D.Z; YZ += D.Y * D.Z;
	}
	const double Spread = XX * YY - XY * XY;
	if (Spread <= 0.001 * FMath::Square(XX + YY))
	{
		return false; // all in one line
	}
	Rest.Slope = FVector2D(XZ * YY - YZ * XY, YZ * XX - XZ * XY) / Spread;
	Rest.Slope = Rest.Slope.GetClampedToMaxSize(Steepest);
	Rest.Height = Middle.Z - (Rest.Slope | FVector2D(Middle));
	double Deepest = 0.0;
	for (const FVector& Each : Ground) { Deepest = FMath::Max(Deepest, Each.Z - Rest.At(FVector2D(Each))); }
	Rest.Height += Deepest * 0.5; // a wheel a little in the ground and another a little over it, not one half buried
	return true;
}

RTSUnitAnimation::FPlay RTSUnitAnimation::Choose(const URTSUnitClips& Clips, float Speed, const UAnimSequence* Was, UAnimSequence* Action)
{
	const bool bWasFast = Was && Was == Clips.MoveFast, bWasMoving = bWasFast || (Was && Was == Clips.Move);
	if (Clips.Action)
	{
		return {Clips.Action, Clips.ActionRate, Clips.bActionLoops};
	}
	if (Action)
	{
		return {Action, 1.f, false};
	}
	if (Clips.Move && Speed > (bWasMoving ? StopMoving : StartMoving))
	{
		// The clip whose own speed is nearest: as many times faster than one as slower than the other.
		const float Middle = FMath::Sqrt(Clips.MoveSpeed * Clips.MoveFastSpeed) * (bWasFast ? 1.f / KeepGait : bWasMoving ? KeepGait : 1.f);
		const bool bFast = Clips.MoveFast && Speed > Middle;
		return {bFast ? Clips.MoveFast : Clips.Move, FMath::Clamp(Speed / FMath::Max(bFast ? Clips.MoveFastSpeed : Clips.MoveSpeed, 1.f), 0.5f, 2.f), true};
	}
	return {Clips.Idle, 1.f, true};
}

float RTSUnitAnimation::BlendSeconds(const URTSUnitClips& Clips, const UAnimSequence* Was, const UAnimSequence* Next)
{
	const bool bWas = Clips.Strikes(Was), bIs = Clips.Strikes(Next);
	if (bWas && bIs && Was != Next)
	{
		return 0.f;
	}
	return bWas || bIs ? Clips.BlowBlend : BlendTime;
}

/** A clip the unit's Blueprint plays by itself (BP_StrategyUnit: when it interacts). */
static UAnimSequence* ActionOf(USkeletalMeshComponent& Body)
{
	UAnimSingleNodeInstance* Single = Body.GetAnimationMode() == EAnimationMode::AnimationSingleNode ? Body.GetSingleNodeInstance() : nullptr;
	return Single ? Cast<UAnimSequence>(Single->GetCurrentAsset()) : nullptr;
}

void URTSUnitRenderer::Add(URTSUnitClips& Clips)
{
	const ACharacter* Owner = Cast<ACharacter>(Clips.GetOwner());
	if (!Owner || !Owner->GetMesh() || !Clips.Idle)
	{
		UE_LOG(LogTemp, Warning, TEXT("%s has URTSUnitClips but no mesh or no idle clip"), *GetNameSafe(Clips.GetOwner()));
		return;
	}
	FUnit& Unit = Units.AddDefaulted_GetRef();
	Unit.Clips = &Clips;
	Unit.Owner = Clips.GetOwner();
	Unit.Root = Owner->GetRootComponent();
	Unit.Legs = Owner->GetMovementComponent();
	Unit.Pieces.AddDefaulted_GetRef().Own = Owner->GetMesh();
	Owner->ForEachComponent<USkeletalMeshComponent>(false, [&](USkeletalMeshComponent* Mesh)
	{
		if (Mesh != Owner->GetMesh() && Mesh->GetSkeletalMeshAsset())
		{
			Unit.Pieces.AddDefaulted_GetRef().Own = Mesh;
		}
	});
	if (bOnGpu)
	{
		Show(Unit);
	}
	Tell(Unit);
	Dye(Unit); // also when it stays on its own meshes
}

void URTSUnitRenderer::Tell(const FUnit& Unit) const
{
	const ACharacter* Owner = Unit.Clips.IsValid() ? Cast<ACharacter>(Unit.Clips->GetOwner()) : nullptr;
	if (URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>(); Army && Owner)
	{
		// Drawn from here, its actor may lag behind its place; drawn by its own meshes, it may not.
		Army->ShowsItself(*Owner, Unit.Pieces[0].Track == INDEX_NONE);
	}
}

void URTSUnitRenderer::Dye(const URTSUnitClips& Clips)
{
	if (const FUnit* Unit = Units.FindByPredicate([&](const FUnit& Each) { return Each.Clips == &Clips; }))
	{
		Dye(*Unit);
	}
}

void URTSUnitRenderer::Dye(const FUnit& Unit)
{
	const FLinearColor& Cloth = Unit.Clips->GetCloth();
	const float Data[ClothFloats] = {Cloth.R, Cloth.G, Cloth.B};
	for (const FPiece& Piece : Unit.Pieces)
	{
		if (Piece.Own.IsValid())
		{
			Piece.Own->SetCustomPrimitiveDataVector3(0, FVector(Cloth.R, Cloth.G, Cloth.B)); // for when it draws itself
		}
		if (Piece.Track != INDEX_NONE)
		{
			Batches[Piece.Mesh.ResolveObjectPtr()].Component->SetCustomData(Piece.Instance, MakeArrayView(Data));
		}
	}
}

void URTSUnitRenderer::Remove(URTSUnitClips& Clips)
{
	const int32 Index = Units.IndexOfByPredicate([&](const FUnit& Unit) { return Unit.Clips == &Clips; });
	if (Index != INDEX_NONE)
	{
		Hide(Units[Index]);
		Units.RemoveAtSwap(Index);
	}
}

FRTSUnitBatch* URTSUnitRenderer::FindOrAddBatch(USkeletalMeshComponent& Own, UAnimSequence& First)
{
	USkeletalMesh* Mesh = Own.GetSkeletalMeshAsset();
	if (FRTSUnitBatch* Batch = Batches.Find(Mesh))
	{
		return Batch->Animation ? Batch : nullptr;
	}
	if (!Host)
	{
		Host = GetWorld()->SpawnActor<AActor>();
	}
	FRTSUnitBatch& Batch = Batches.Add(Mesh);
	Batch.Component = NewObject<UInstancedSkinnedMeshComponent>(Host);
	Batch.Component->SetSkinnedAssetAndUpdate(Mesh);
	Batch.Component->SetCollisionEnabled(ECollisionEnabled::NoCollision); // the unit's capsule collides
	Batch.Component->SetLightingChannels(true, true, false); // RTSUnitLight
	Batch.Component->SetHasPerInstancePrevTransforms(true); // sharp while walking: TSR follows it
	Batch.Component->SetNumCustomDataFloats(ClothFloats);
	Batch.Component->RegisterComponent();

	UAnimSequenceTransformProviderBuilder* Builder = UAnimSequenceTransformProviderBuilder::MakeBuilder(Mesh);
	FAnimSequenceTransformProviderSequence Sequence;
	Sequence.Sequence = &First;
	Batch.Sequences.Add(&First, Builder->AddSequence(Sequence));
	TArray<FText> Errors;
	Batch.Animation = Builder->Build(Batch.Component, Errors);
	if (!Batch.Animation)
	{
		for (const FText& Error : Errors)
		{
			UE_LOG(LogTemp, Warning, TEXT("%s stays on the CPU: %s"), *Mesh->GetName(), *Error.ToString());
		}
		return nullptr;
	}
	Batch.Component->SetTransformProvider(Batch.Animation);
	return &Batch;
}

void URTSUnitRenderer::Show(FUnit& Unit)
{
	UAnimSequence* Idle = Unit.Clips->Idle;
	for (const FPiece& Piece : Unit.Pieces)
	{
		if (!Piece.Own.IsValid() || !FindOrAddBatch(*Piece.Own, *Idle))
		{
			return; // the whole unit keeps its own meshes
		}
	}
	for (FPiece& Piece : Unit.Pieces)
	{
		USkeletalMesh* Mesh = Piece.Own->GetSkeletalMeshAsset();
		FRTSUnitBatch& Batch = Batches[Mesh];
		Piece.Mesh = Mesh;
		Piece.At = Piece.Own->GetComponentTransform();
		Piece.Track = Batch.Animation->AllocateTrack();
		Piece.Instance = Batch.Component->AddInstance(Piece.At, Piece.Track, true);
		// Its physics bodies cost more than all the rest of a moving army; the
		// unit's capsule is what orders and selection find.
		Piece.Collision = Piece.Own->GetCollisionEnabled();
		Piece.Own->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Piece.Own->SetVisibility(false);
		Piece.Own->SetComponentTickEnabled(false);
	}
	Unit.High = 1.f + LiftSpread * FMath::FRandRange(-1.f, 1.f);
	Unit.Lifted = LiftOf(Unit);
	Unit.Clip = nullptr;
	Unit.ToExtra = FMath::FRandRange(LeastStand, MostStand);
	Dye(Unit);
	Animate(Unit, false, 0.f);
}

void URTSUnitRenderer::Hide(FUnit& Unit)
{
	for (FPiece& Piece : Unit.Pieces)
	{
		FRTSUnitBatch* Batch = Piece.Track != INDEX_NONE ? Batches.Find(Piece.Mesh.ResolveObjectPtr()) : nullptr;
		if (Batch && Batch->Component)
		{
			Batch->Component->RemoveInstance(Piece.Instance);
			Batch->Animation->DeallocateTrack(Piece.Track);
		}
		if (Piece.Track != INDEX_NONE && Piece.Own.IsValid())
		{
			Piece.Own->SetCollisionEnabled(Piece.Collision);
			Piece.Own->SetVisibility(true);
			Piece.Own->SetComponentTickEnabled(true);
		}
		Piece.Track = INDEX_NONE;
	}
	Unit.Clip = nullptr;
}

void URTSUnitRenderer::Animate(FUnit& Unit, bool bBlend, float DeltaTime)
{
	const URTSUnitClips& Clips = *Unit.Clips;
	RTSUnitAnimation::FPlay Play = RTSUnitAnimation::Choose(Clips, (Unit.Legs ? Unit.Legs->Velocity : Unit.Owner->GetVelocity()).Size2D(),
		Unit.Clip.Get(), ActionOf(*Unit.Pieces[0].Own));
	if (Play.Clip != Clips.Idle || !Clips.IdleExtra || Unit.ToExtra < -Clips.IdleExtra->GetPlayLength())
	{
		Unit.ToExtra = FMath::FRandRange(LeastStand, MostStand);
	}
	else if ((Unit.ToExtra -= DeltaTime) < 0.f)
	{
		Play = {Clips.IdleExtra, 1.f, false};
	}
	const bool bNewClip = Unit.Clip != Play.Clip || (Clips.Action && Unit.ActionTimes != Clips.ActionTimes);
	if (!Play.Clip || (!bNewClip && FMath::IsNearlyEqual(Unit.Rate, Play.Rate, 0.05f)))
	{
		return;
	}
	// Standing and moving start anywhere, or an army would step as one.
	const float Start = Play.Clip == Clips.Idle || Play.Clip == Clips.Move || Play.Clip == Clips.MoveFast ? FMath::FRand() * Play.Clip->GetPlayLength() : 0.f;
	for (const FPiece& Piece : Unit.Pieces)
	{
		FRTSUnitBatch& Batch = Batches[Piece.Mesh.ResolveObjectPtr()];
		if (!bNewClip)
		{
			Batch.Animation->SetPlayRate(Piece.Track, 0, Play.Rate);
			continue;
		}
		int32* Known = Batch.Sequences.Find(Play.Clip);
		if (!Known)
		{
			FAnimSequenceTransformProviderSequence Sequence;
			Sequence.Sequence = Play.Clip;
			Known = &Batch.Sequences.Add(Play.Clip, Batch.Animation->AllocateSequence(Sequence));
		}
		FAnimSequenceTrackAutoPlayData Data;
		Data.SequenceIndex = *Known;
		Data.Position = Start;
		Data.PlayRate = Play.Rate;
		Data.BlendTime = bBlend ? RTSUnitAnimation::BlendSeconds(Clips, Unit.Clip.Get(), Play.Clip) : 0.f;
		Data.LoopMode = Play.bLoop ? EAnimSequenceTrackLoopMode::Loop : EAnimSequenceTrackLoopMode::Clamp;
		Batch.Animation->SetAutoPlayData(Piece.Track, 0, Data);
	}
	const double Now = GetWorld()->GetTimeSeconds();
	Unit.RateFrom = bNewClip ? Start : Unit.RateFrom + float(Now - Unit.RateSince) * Unit.Rate;
	Unit.RateSince = Now;
	Unit.bLoops = Play.bLoop;
	Unit.Clip = Play.Clip;
	Unit.Rate = Play.Rate;
	Unit.ActionTimes = Clips.ActionTimes;
}

bool URTSUnitRenderer::Lean(FUnit& Unit, const FVector& At, const FQuat& Turned)
{
	const URTSUnitClips& Clips = *Unit.Clips;
	const bool bFalls = Clips.Wheels.IsEmpty() && Clips.Death && Clips.Action == Clips.Death; // a body that goes down where it stood upright
	const TArray<FVector2D>& Wheels = bFalls ? Clips.Lies : Clips.Wheels;
	const ACharacter* Machine = Wheels.IsEmpty() ? nullptr : Cast<ACharacter>(Unit.Owner);
	if (!Machine)
	{
		Unit.bRests = Unit.bSettles = false;
		return false;
	}
	const FVector Foot = At - FVector(0.f, 0.f, Machine->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
	const FCollisionQueryParams Query(SCENE_QUERY_STAT(RTSUnitWheels), false, Machine);
	TArray<FVector, TInlineAllocator<8>> Ground;
	for (const FVector2D& Wheel : Wheels)
	{
		const FVector Off = Turned.RotateVector(FVector(Wheel, 0.0));
		FHitResult Hit;
		// Only what never moves: neither a building nor another unit is ground.
		if (GetWorld()->LineTraceSingleByObjectType(Hit, Foot + Off + FVector(0.0, 0.0, WheelReach), Foot + Off - FVector(0.0, 0.0, WheelReach), FCollisionObjectQueryParams(ECC_WorldStatic), Query)
			&& !Hit.bStartPenetrating && FMath::Abs(Hit.ImpactPoint.Z - Foot.Z) < Steepest * Off.Size2D() + 15.0) // else it is a rock beside it
		{
			Ground.Add(FVector(Off.X, Off.Y, Hit.ImpactPoint.Z));
		}
	}
	const bool bFound = FRTSUnitRest::On(Ground, Unit.Ground);
	const FVector2D Went(Foot - Unit.RestAt);
	Unit.RestAt = Foot;
	if (!Unit.bRests || Went.SizeSquared() > FMath::Square(300.0)) // new here, or put somewhere else
	{
		Unit.bRests = bFound;
		Unit.Rest = bFalls ? FRTSUnitRest{Foot.Z, FVector2D::ZeroVector} : Unit.Ground;
		Unit.bSettles = bFound && bFalls;
		return bFound;
	}
	if (!bFound)
	{
		Unit.Ground.Height = Unit.Ground.At(Went);
	}
	// It goes on along the slope it is on, so that on an even one nothing lags behind.
	Unit.Rest.Height = Unit.Rest.At(Went);
	const double Share = 1.0 - FMath::Exp(-(bFalls ? FallRate : LeanRate) * Frame);
	Unit.Rest.Height += (Unit.Ground.Height - Unit.Rest.Height) * Share;
	Unit.Rest.Slope += (Unit.Ground.Slope - Unit.Rest.Slope) * Share;
	Unit.bSettles = FMath::Abs(Unit.Ground.Height - Unit.Rest.Height) > 0.1 || !Unit.Ground.Slope.Equals(Unit.Rest.Slope, 0.001);
	return true;
}

float URTSUnitRenderer::LiftOf(const FUnit& Unit) const
{
	const URTSUnitClips& Clips = *Unit.Clips;
	const UAnimSequence* Clip = Unit.Clip.Get();
	if (Clips.Lift <= 0.f || (Clip && Clip == Clips.Death))
	{
		return 0.f;
	}
	if (!Clips.Strikes(Clip))
	{
		return Clips.Lift * Unit.High;
	}
	// Down where the blow lands, about the middle of the clip, and up again.
	const float Played = Unit.RateFrom + float(GetWorld()->GetTimeSeconds() - Unit.RateSince) * Unit.Rate, Long = FMath::Max(Clip->GetPlayLength(), 0.001f);
	const float Part = Unit.bLoops ? FMath::Fmod(Played / Long, 1.f) : FMath::Clamp(Played / Long, 0.f, 1.f);
	return Clips.Lift * Unit.High * (1.f - FMath::Sin(Part * PI));
}

void URTSUnitRenderer::Move(FUnit& Unit, const URTSUnitMovement* Army, bool bAll)
{
	const ACharacter* Walker = !Unit.Place && Army ? Cast<ACharacter>(Unit.Owner) : nullptr;
	if (Walker)
	{
		Unit.Place = Army->PlaceOf(*Walker); // not known yet when the unit was added here
	}
	// A unit that walks by URTSUnitMovement is ahead of its actor, and of the meshes that hang on it.
	const FTransform& Stands = Unit.Root->GetComponentTransform();
	const FRTSUnitPlace* Place = Unit.Place.Get();
	const bool bOurs = Place && Place->bOurs;
	const FVector At = bOurs ? Place->Of(*Unit.Owner) : Stands.GetLocation();
	const FQuat Turned = bOurs ? Place->FacingOf(*Unit.Owner).Quaternion() : Stands.GetRotation();
	const bool bGone = Unit.Owner->IsHidden() || Unit.Clips->bUnseen;
	const float Lift = FMath::FInterpConstantTo(Unit.Lifted, LiftOf(Unit), Frame, LiftRate * FMath::Max(Unit.Clips->Lift, Unit.Lifted));
	const bool bLifts = Lift != Unit.Lifted;
	Unit.Lifted = Lift;
	// Most of an army stands: nothing of such a unit changed, and its meshes are where they were.
	if (!bAll && !bLifts && !Unit.bMoved && !Unit.bSettles && bGone == Unit.bWasGone && At == Unit.WasAt && Turned == Unit.WasTurned && Stands.GetScale3D() == Unit.WasSized)
	{
		return;
	}
	Unit.WasAt = At;
	Unit.WasTurned = Turned;
	Unit.WasSized = Stands.GetScale3D();
	Unit.bWasGone = bGone;
	Unit.bMoved = false;
	++LookedAt;
	const bool bAhead = bOurs && !(At == Stands.GetLocation() && Turned.Equals(Stands.GetRotation(), 1.e-6f));
	const FTransform Lag = bAhead ? Stands.Inverse() * FTransform(Turned, At, Stands.GetScale3D()) : FTransform::Identity;
	const bool bLeans = Lean(Unit, At, Turned);
	const FQuat Tilt = bLeans ? Unit.Rest.Lean() : FQuat::Identity;
	for (FPiece& Piece : Unit.Pieces)
	{
		FTransform Now = Piece.Own->GetComponentTransform();
		if (bAhead)
		{
			Now = Now * Lag;
		}
		if (bLeans)
		{
			Now.SetLocation(FVector(Unit.RestAt.X, Unit.RestAt.Y, Unit.Rest.Height) + Tilt.RotateVector(Now.GetLocation() - Unit.RestAt));
			Now.SetRotation(Tilt * Now.GetRotation());
		}
		Now.AddToTranslation(FVector(0.0, 0.0, Unit.Lifted * Unit.WasSized.Z));
		if (bGone)
		{
			Now.SetScale3D(FVector::ZeroVector); // inside a building, or in the fog of war
		}
		const bool bMoved = !Now.Equals(Piece.At, 0.001);
		// Once more after the last step, so its previous place catches up.
		if (bMoved || Piece.bMoved)
		{
			Batches[Piece.Mesh.ResolveObjectPtr()].Component->SetInstanceTransforms(Piece.Instance, Now, Piece.At, true);
		}
		Piece.At = Now;
		Piece.bMoved = bMoved;
		Unit.bMoved |= bMoved;
	}
}

void URTSUnitRenderer::Tick(float DeltaTime)
{
	WAR_TIME(Draw);
	Super::Tick(DeltaTime);
	const bool bWanted = CVarGpuUnits.GetValueOnGameThread();
	const URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>();
	LookedAt = 0;
	Frame = DeltaTime;
	++Turn;
	for (int32 Index = 0; Index < Units.Num(); ++Index)
	{
		FUnit& Unit = Units[Index];
		if (bWanted != bOnGpu)
		{
			bWanted ? Show(Unit) : Hide(Unit);
			Tell(Unit);
		}
		if (Unit.Pieces[0].Track != INDEX_NONE)
		{
			Animate(Unit, true, DeltaTime);
			Move(Unit, Army, (uint32(Index) + Turn) % LookEvery == 0);
		}
	}
	bOnGpu = bWanted;
	if (bOnGpu && (SeenIn -= DeltaTime) <= 0.f)
	{
		SeenIn = SeenEvery;
		MarkSeen();
	}
}

FVector URTSUnitRenderer::PlaceOf(const FUnit& Unit)
{
	return Unit.Place ? Unit.Place->Of(*Unit.Owner) : Unit.Owner->GetActorLocation();
}

/** The game asks each unit whether it was drawn (the key that selects all on
 *  screen); drawn here, a unit would say no. */
void URTSUnitRenderer::MarkSeen() const
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const ULocalPlayer* Local = Player ? Player->GetLocalPlayer() : nullptr;
	FSceneViewProjectionData View;
	if (!Local || !Local->ViewportClient || !Local->GetProjectionData(Local->ViewportClient->Viewport, View))
	{
		return;
	}
	const FMatrix ToScreen = View.ComputeViewProjectionMatrix();
	const FIntRect Screen = View.GetConstrainedViewRect();
	const float Now = GetWorld()->GetTimeSeconds();
	for (const FUnit& Unit : Units)
	{
		// Not on the skeleton itself, or the engine would animate it again.
		UPrimitiveComponent* Body = Cast<UPrimitiveComponent>(Unit.Root);
		FVector2D At;
		if (Body && FSceneView::ProjectWorldToScreen(PlaceOf(Unit), Screen, ToScreen, At)
			&& Screen.Contains(FIntPoint(FMath::FloorToInt(At.X), FMath::FloorToInt(At.Y))))
		{
			Body->SetLastRenderTime(Now);
		}
	}
}

TStatId URTSUnitRenderer::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(URTSUnitRenderer, STATGROUP_Tickables);
}

int32 URTSUnitRenderer::Num(const USkeletalMesh* Mesh) const
{
	const UInstancedSkinnedMeshComponent* Component = Drawn(Mesh);
	return Component ? Component->GetInstanceCount() : 0;
}

const UInstancedSkinnedMeshComponent* URTSUnitRenderer::Drawn(const USkeletalMesh* Mesh) const
{
	const FRTSUnitBatch* Batch = Batches.Find(const_cast<USkeletalMesh*>(Mesh));
	return Batch ? Batch->Component : nullptr;
}

bool URTSUnitRenderer::Chest(const AActor& Owner, FVector& Place) const
{
	const FUnit* Unit = Units.FindByPredicate([&](const FUnit& Each) { return Each.Owner == &Owner; });
	const UAnimSequence* Clip = Unit ? Unit->Clip.Get() : nullptr;
	if (!Clip || !Clip->GetSkeleton())
	{
		return false;
	}
	int32 Bone = INDEX_NONE;
	for (const TCHAR* Name : {TEXT("spine_02"), TEXT("spine_01"), TEXT("pelvis")})
	{
		Bone = Bone == INDEX_NONE ? Clip->GetSkeleton()->GetReferenceSkeleton().FindBoneIndex(Name) : Bone;
	}
	return PoseOf(*Unit, Bone, FVector::ZeroVector, Place);
}

bool URTSUnitRenderer::OnBone(const AActor& Owner, FName Bone, const FVector& Off, FVector& Place) const
{
	const FUnit* Unit = Units.FindByPredicate([&](const FUnit& Each) { return Each.Owner == &Owner; });
	const UAnimSequence* Clip = Unit ? Unit->Clip.Get() : nullptr;
	return Clip && Clip->GetSkeleton() && PoseOf(*Unit, Clip->GetSkeleton()->GetReferenceSkeleton().FindBoneIndex(Bone), Off, Place);
}

bool URTSUnitRenderer::PoseOf(const FUnit& Unit, int32 Bone, const FVector& Off, FVector& Place) const
{
	const UAnimSequence* Clip = Unit.Clip.Get();
	const USkeletalMeshComponent* Own = Unit.Pieces.IsEmpty() ? nullptr : Unit.Pieces[0].Own.Get();
	if (!Own || Bone == INDEX_NONE)
	{
		return false;
	}
	const FReferenceSkeleton& Bones = Clip->GetSkeleton()->GetReferenceSkeleton();
	const double Long = FMath::Max(double(Clip->GetPlayLength()), 0.001), Played = Unit.RateFrom + (GetWorld()->GetTimeSeconds() - Unit.RateSince) * Unit.Rate;
	const FAnimExtractContext When(Unit.bLoops ? FMath::Fmod(Played, Long) : FMath::Min(Played, Long));
	FTransform Pose = FTransform::Identity;
	for (; Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
	{
		FTransform Each;
		Clip->GetBoneTransform(Each, FSkeletonPoseBoneIndex(Bone), When, false);
		Pose = Pose * Each;
	}
	Place = PlaceOf(Unit) + Own->GetComponentTransform().TransformPosition(Pose.TransformPosition(Off)) - Unit.Root->GetComponentLocation()
		+ FVector(0.0, 0.0, Unit.Lifted * Unit.Root->GetComponentScale().Z);
	return true;
}

const UAnimSequence* URTSUnitRenderer::Playing(const URTSUnitClips& Clips) const
{
	const FUnit* Unit = Units.FindByPredicate([&](const FUnit& Each) { return Each.Clips == &Clips; });
	return Unit ? Unit->Clip.Get() : nullptr;
}
