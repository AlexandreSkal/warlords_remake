#pragma once

#include "AI/Navigation/NavQueryFilter.h"
#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"
#include "GameFramework/Actor.h"
#include "RTSUnitWay.h"
#include "Subsystems/WorldSubsystem.h"
#include "RTSUnitMovement.generated.h"

class ACharacter;
class ANavigationData;

/** What became of a way asked from URTSUnitMovement::Walk. */
enum class ERTSWalk : uint8
{
	Walking,
	NoWay,     // nothing leads there
	NotOurs,   // this unit is moved by the engine: ask its controller
};

/**
 * Where a unit that walks here truly is. Moving an actor is what an army on
 * the march costs most, so its actor is put there only a few times a second;
 * whoever needs its place in every frame reads it here.
 */
struct FRTSUnitPlace
{
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f;
	FVector Put = FVector::ZeroVector;  // where its actor was last put
	FQuat PutTurn = FQuat::Identity;    // and how it was turned
	bool bOurs = false;                 // while it walks here

	/** An actor moved by somebody else since is where they put it. */
	FVector Of(const AActor& Unit) const
	{
		const FVector Seen = Unit.GetActorLocation();
		return bOurs && Seen == Put ? At : Seen;
	}
	FRotator FacingOf(const AActor& Unit) const
	{
		return bOurs && Unit.GetActorQuat() == PutTurn ? FRotator(0.f, Yaw, 0.f) : Unit.GetActorRotation();
	}
};

namespace RTSUnitSpacing
{
	/** A unit seen from above. */
	struct FBody
	{
		FVector2D At = FVector2D::ZeroVector;
		FVector2D Velocity = FVector2D::ZeroVector;
		float Radius = 0.f;
		float Swing = 0.f; // room it wants besides, from another who strikes

		// Who it is to the others; a side below 0 is not known, and such a body gives way like any other.
		int32 Side = -1;
		bool bStands = false;
		bool bIdle = true;
		bool bAir = false; // it flies: it meets only others who do, and only to part from them, never to turn aside
	};

	/** Of the radius of one who flies, what keeps others in the air away: their wings pass over each other (T719). */
	inline constexpr float AirShare = 0.6f;

	/** Whether Stands keeps its place against Walks: one of another side, or one with something to do. */
	WARLORDSSPIKE_API bool IsSolid(const FBody& Stands, const FBody& Walks);

	/**
	 * How far each body steps aside in DeltaTime: out of the bodies it stands
	 * in, and past those it is about to walk into. A solid one does not move for
	 * one that walks, which gets no deeper into it. Order matches Bodies. Stopped: which of them touch a solid one.
	 */
	WARLORDSSPIKE_API TArray<FVector2D> Steps(TConstArrayView<FBody> Bodies, float DeltaTime, TBitArray<>* Stopped = nullptr);
}

/** How an idle unit makes way (content/mechanics/step-aside.json), in cm and seconds. */
struct FRTSStepAside
{
	float Look = 0.f;   // from edge to edge, at which it sees one coming
	float Reach = 0.f;  // the longest way it goes to free ground
	float Gap = 0.f;    // left between it and the way of the other
	float Wait = 0.f;   // after the other has passed, and before it looks for ground again when there was none
	float Every = 0.f;  // between two looks
};

/** What a unit is to one that walks up to it. */
struct FRTSStanding
{
	int32 Side = -1;
	bool bIdle = false; // nothing to do: it makes way for its own side
	bool bFlies = false; // over all who walk, always
};

/**
 * Moves the units of an army cheaply. The engine's character movement sweeps a
 * capsule against the whole world several times a frame for each unit; here a
 * unit follows the nav mesh, which already leaves out walls and water, and
 * units keep apart by RTSUnitSpacing. The console variable
 * warlords.LightMovement 0 puts the engine's way back.
 *
 * A unit that stands sleeps: the engine no longer visits it, its movement
 * component, its controller and its path follower in every frame, which is
 * most of what an army at rest or in a fight costs. It wakes when it is asked
 * to walk by the engine, moved from outside or changes its way of moving, and
 * when it is pushed where no nav mesh says where it may stand (on one it
 * steps aside in its sleep).
 * warlords.SleepingUnits 0 keeps all awake.
 *
 * A unit that walks does so here as well (Walk): the nav mesh gives the way and
 * each frame takes one step along it, so the engine sleeps for it all the
 * time, not only while it stands. warlords.OwnWalking 0 gives walking back to
 * the engine's controller, path follower and character movement.
 *
 * On a nav mesh an idle unit makes way for one of its own side that wants to
 * pass (T325): it walks to free ground beside the way, waits until nobody
 * comes, and walks back. In a lane too narrow for two that ground is past its
 * end. Other standing units are solid, and who sees one on its way goes round
 * it and those beside it (T713, RTSUnitWay). Both need MakeWay, which UWarMatch
 * calls. warlords.StepAside 0 and warlords.SolidUnits 0 switch them off.
 *
 * While it walks here its place is kept in FRTSUnitPlace and its actor follows
 * every warlords.ActorEvery seconds (0: in every frame), and at once when it
 * stops. Read Where and Facing, not the actor, for what must be right in every
 * frame.
 */
UCLASS()
class WARLORDSSPIKE_API URTSUnitMovement : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	void Add(ACharacter& Unit);
	void Remove(ACharacter& Unit);
	bool IsAsleep(const ACharacter& Unit) const;

	/**
	 * Sends the unit to To, until its middle is Within cm of it, around what
	 * the nav mesh leaves out when bPaths, straight otherwise. A way that ends
	 * short of To is walked to its end.
	 */
	ERTSWalk Walk(ACharacter& Unit, const FVector& To, float Within, bool bPaths);
	/** Sends it from point to point as they are, such as a way round others (T713); false when it is not moved here. */
	bool WalkAlong(ACharacter& Unit, TConstArrayView<FVector2D> Points, float Within);
	/** The nearest end of Ask round the bodies in it and what the nav mesh leaves out. Ask.Ground is set here. */
	RTSUnitWay::EFound FindRound(const ACharacter& Unit, RTSUnitWay::FAsk& Ask, TArray<FVector2D>& Points, int32& End);
	/** Whether the nav mesh lets the unit go straight from one place to the other; true without one. */
	bool IsOpen(const ACharacter& Unit, const FVector& From, const FVector& To) const;
	void Stop(ACharacter& Unit);
	/** Extra space for a melee swing. This does not change collision or weapon reach. */
	void SetSwingRoom(const ACharacter& Character, float Extra);
	/** Whether something closes every way to To; false without a nav mesh. */
	bool IsShut(const ACharacter& Unit, const FVector& To) const;
	bool IsWalking(const ACharacter& Unit) const;
	/** The points still ahead of a unit that walks here; false when it does not. */
	bool Way(const ACharacter& Unit, TArray<FVector>& Points) const;
	/** From now on idle units make way and the others are solid; Who tells them apart. */
	void MakeWay(const FRTSStepAside& Rule, TFunction<FRTSStanding(const ACharacter&)> Who);
	/** What the ways of a side leave out on a nav mesh, such as the gates of others; a null filter leaves nothing out. */
	void SetWays(TFunction<FSharedConstNavQueryFilter(const ANavigationData&, int32 Side)> Asked) { Open = MoveTemp(Asked); }
	/** Whether it has left its place to let another pass, or is on its way back; Home is that place. */
	bool IsAside(const ACharacter& Unit, FVector& Home) const;
	/** Where a unit is and faces now: its actor may be behind while it walks here. */
	static FVector Where(const AActor& Unit);
	static FRotator Facing(const AActor& Unit);
	/** The same for one who asks often: it stays good while the unit lives; null for a unit not added here. */
	TSharedPtr<const FRTSUnitPlace> PlaceOf(const ACharacter& Unit) const;
	/** False when its actor is where the unit is; otherwise the actor's transform as it should be. */
	bool Ahead(const AActor& Unit, FTransform& Truly) const;
	/** A unit drawn by its own mesh has its actor moved in every frame. */
	void ShowsItself(const ACharacter& Unit, bool bOn);
	/** How many sleep now. */
	int32 Asleep() const { return Sleeping; }

	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	enum class EAside : uint8 { No, Leaving, Waiting, Returning, Turning };

	struct FUnit
	{
		TWeakObjectPtr<ACharacter> Character;
		TArray<TWeakObjectPtr<UPrimitiveComponent>> Overlapping; // told the engine of overlaps before

		// Asleep
		float SwingRoom = 0.f;                    // extra radius while swinging, cm
		float Stood = 0.f;                         // seconds at rest
		bool bAsleep = false;
		FVector Lay = FVector::ZeroVector;         // where it fell asleep
		uint8 Mode = 0;                            // and its way of moving then
		TWeakObjectPtr<AController> Mind;          // whose ticks were stopped with its own
		bool bTicked[4] = {};                      // unit, movement, mind, path follower: as they were

		// Walking here
		TSharedRef<FRTSUnitPlace> Place = MakeShared<FRTSUnitPlace>();
		float Follow = 0.f;                        // seconds until its actor is put where it is
		bool bWalks = false;
		TArray<FVector> Path;                      // at the height of its feet
		int32 Next = 0;                            // the point it walks to
		float Within = 0.f;
		FVector Mark = FVector::ZeroVector;        // where it last got on
		float Held = 0.f;                          // seconds since
		float Ground = 0.f;                        // seconds to the next look at the ground
		float Feet = 0.f;                          // height of the ground under it
		bool bNavMesh = false;                     // whether its way lies on one
		bool bStepped = false;                     // this frame: To and Yaw are where it goes
		FVector To = FVector::ZeroVector;
		float Yaw = 0.f;

		// Making way
		FRTSStanding Is;                           // as last asked
		bool bKnown = false;                       // whether it flies has been asked
		EAside Aside = EAside::No;
		FVector Home = FVector::ZeroVector;        // its place, at the height of its middle
		float HomeYaw = 0.f;
		float Rest = 0.f;                          // seconds before it goes back, or looks for ground again

		// Round others
		float Shut = 0.f;                          // seconds before it looks again, when there was no way
	};

	void SetLight(FUnit& Unit, bool bOn);
	void SetAsleep(FUnit& Unit, bool bOn);
	/** Whether something has happened to a sleeping unit that the engine must see to. */
	static bool IsCalled(const FUnit& Unit);
	static bool IsAtRest(const ACharacter& Character);
	FUnit* Find(const ACharacter& Character);
	const FUnit* Find(const ACharacter& Character) const;
	void EndWalk(FUnit& Unit);
	/** The way to To; false when nothing leads there. Whole: whether it ends there and not short of it. */
	bool FindWay(const ACharacter& Unit, const FVector& To, TArray<FVector>& Path, bool* bWhole = nullptr) const;
	/** The nearest place on the nav mesh where the unit may stand. */
	bool Project(const FUnit& Unit, const FVector& At, const FVector& Within, FVector& On) const;
	void SetOut(FUnit& Unit, TArray<FVector>&& Path, float Within, bool bNavMesh);
	static bool Stands(const FUnit& Unit);
	/** Over those who walk, also while it hangs there with nothing to do: neither is ever in the way of the other. */
	static bool InAir(const FUnit& Unit) { return Unit.Is.bFlies; }
	/** Each look: who has to make way, and who may go back. */
	void LookForWalkers();
	/** A way to ground where Unit is out of the way of Walker. */
	bool FindRoom(const FUnit& Unit, const FUnit& Walker, TConstArrayView<const FUnit*> Near, TArray<FVector>& Path) const;
	/** Solid ones stand on its way: it takes one round them, and goes on as before from there. */
	int32 RoundsLeft = 8; // looks for a way round others still allowed in this frame
	void GoRound(FUnit& Walker, TConstArrayView<FUnit*> Standing);
	/** One frame of a unit that made way. */
	void GoOnAside(FUnit& Unit, float DeltaTime);
	/** One frame of a unit's way: where it goes, written to the actor once, after the others pushed it. */
	/** Its actor moved or turned by somebody else: that is where it is. */
	static void Adopt(FUnit& Unit);
	/** Puts its actor where it is. */
	static void Settle(FUnit& Unit);
	/** One frame of a unit's way: where it goes, kept in its place after the others pushed it. */
	void Step(FUnit& Unit, float DeltaTime);
	/** The height of the ground under At, which is kept on the nav mesh; false when no nav mesh is there. */
	bool LookAtGround(FUnit& Unit, FVector& At);
	/** A unit that stands on a nav mesh steps aside without the engine; false when the engine has to. */
	bool StepAside(FUnit& Unit, const FVector2D& Step);

	TArray<FUnit> Units;
	TMap<const ACharacter*, int32> Slots; // into Units
	FRTSStepAside Making;
	TFunction<FRTSStanding(const ACharacter&)> Who;
	TFunction<FSharedConstNavQueryFilter(const ANavigationData&, int32)> Open;
	float LookIn = 0.f;                   // seconds to the next look
	bool bMakeWay = false;
	TSet<const ACharacter*> Themselves;   // drawn by their own meshes
	bool bOwnWalking = true;
	bool bLight = true;
	int32 Sleeping = 0;
};
