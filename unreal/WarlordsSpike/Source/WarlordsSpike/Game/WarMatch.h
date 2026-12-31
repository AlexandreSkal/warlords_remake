#pragma once

#include "CoreMinimal.h"
#include "Game/WarFormation.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarMatch.generated.h"

class AWarSide;
class URTSUnitMovement;
class UWarBody;
class UWarUnit;
struct FWarHero;

/** What an order says after each step. */
enum class EWarStep : uint8 { Going, Done };

/** The parts of one step, in this order. */
enum class EWarPhase : uint8 { Orders, Economy, Production, Combat, World, Outcome, Count };

DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnStep, float);
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnPart, int32 /*Part*/, float /*Seconds*/);
DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnBody, UWarBody&);
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnSide, UWarBody&, int32 /*Was*/);
DECLARE_MULTICAST_DELEGATE_ThreeParams(FWarOnHurt, UWarBody&, float, UWarBody* /*By*/);
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnDeath, UWarBody&, UWarBody* /*By*/);
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnOrder, UWarUnit&, const FWarOrder&);
DECLARE_MULTICAST_DELEGATE_ThreeParams(FWarOnGiven, int32 /*Side*/, const TArray<UWarUnit*>&, const FWarOrder&);
DECLARE_MULTICAST_DELEGATE_ThreeParams(FWarOnCommand, int32 /*Side*/, const FWarCommand&, const FString& /*Why not*/);

/**
 * The match: who takes part, the clock of the rules, and where the systems meet.
 * Each mechanic is its own UWorldSubsystem that, in Initialize, takes this one
 * with InitializeDependency and registers what it does. Rules run on the server
 * only, in steps of War::StepSeconds; nothing happens before Begin.
 */
UCLASS()
class WARLORDSSPIKE_API UWarMatch : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	using FOrderStep = TFunction<EWarStep(UWarUnit&, FWarOrder&, float Seconds)>;
	/** Fills the order a click means to this unit; false when it means nothing to it. */
	using FChooseOrder = TFunction<bool(const UWarUnit&, UWarBody* Target, const FVector& Place, FWarOrder& Out)>;
	/** Does what a side asks. Returns why not, or an empty text. */
	using FDoCommand = TFunction<FString(AWarSide&, const FWarCommand&)>;

	// Taking part
	AWarSide* AddSide(int32 Number);
	void Join(AWarSide& Side);
	AWarSide* Side(int32 Number) const;
	const TArray<TObjectPtr<AWarSide>>& Sides() const { return AllSides; }
	/** The living hero of a side; null without one. */
	const UWarUnit* Hero(int32 Side) const;
	/** The unit's own model, or a plain stand-in when it has none yet. */
	/** Hero: what a hero has learned; without it he is at level 1. */
	UWarUnit* SpawnUnit(FName Type, int32 Side, const FVector& At, float Yaw = 0.f, const FWarHero* Hero = nullptr);
	void Add(UWarBody& Body);
	void Remove(UWarBody& Body);
	/** All that is on the map, the dead included until they vanish. */
	const TArray<TObjectPtr<UWarBody>>& Bodies() const { return AllBodies; }

	// The clock
	void Begin() { bRunning = true; }
	void End() { bRunning = false; }
	bool IsRunning() const { return bRunning; }
	/** Seconds of play. */
	double Seconds() const { return Played; }
	FWarOnStep& On(EWarPhase Phase) { return Phases[int32(Phase)]; }
	/**
	 * A step is as long as three frames at 60 a second. Work for every unit need not land whole on the
	 * first: who listens here is called in each of the later parts of a step, Part 1 to Parts - 1, once,
	 * a sixtieth of a second apart and before the next step. Part 0 is the step itself, heard by On().
	 * A frame as long as a step plays all parts. `warlords.SpreadRules 0` plays them all at once.
	 */
	static constexpr int32 Parts = 3;
	FWarOnPart& OnPart() { return Rest; }

	// Orders
	void Teach(EWarOrder Kind, FOrderStep Step) { Steps.Add(Kind, MoveTemp(Step)); }
	/** Asked from the highest Priority down when a player right-clicks. */
	void TeachClick(int32 Priority, FChooseOrder Choose);
	/** To units of one side; those of others and the dead are left out. A place is spread over the group. */
	void Order(int32 Side, TConstArrayView<UWarUnit*> Units, const FWarOrder& Order, bool bQueue);
	/**
	 * A group sent to attack a place far off first takes its formation, a few metres ahead, and marches in it (T713).
	 * Called by the order while nobody is in sight: true while Unit still has to go to its place or to wait for the others.
	 */
	bool FormsUp(UWarUnit& Unit, FWarOrder& Order);
	/** An enemy has come: the group of this order waits no longer. */
	void SetOut(FWarOrder& Order);
	/** The formation of most of them. */
	static EWarFormation FormationOf(TConstArrayView<UWarUnit*> Units);
	/** The order each unit reads in a right click. */
	/** What Unit would do on a right click there; false when nothing. */
	bool Reads(const UWarUnit& Unit, UWarBody* Target, const FVector& Place, FWarOrder& Out) const;
	void Click(int32 Side, TConstArrayView<UWarUnit*> Units, UWarBody* Target, const FVector& Place, bool bQueue);

	// Commands
	void TeachCommand(FName Verb, FDoCommand Do) { Commands.Add(Verb, MoveTemp(Do)); }
	/** Only for what Takes says yes to; asked before the one who does the rest of the verb. */
	void TeachCommand(FName Verb, TFunction<bool(const FWarCommand&)> Takes, FDoCommand Do) { SomeCommands.Add({Verb, MoveTemp(Takes), MoveTemp(Do)}); }
	FString Command(int32 Side, const FWarCommand& Command);

	// News
	FWarOnBody OnAdded;
	FWarOnBody OnRemoved;
	FWarOnSide OnSideChanged;
	FWarOnHurt OnHurt;
	FWarOnDeath OnDeath;
	FWarOnOrder OnOrderEnded;
	/** The unit itself found its order done, or gave it up; it was not given another. */
	FWarOnOrder OnOrderDone;
	/** A side has sent units, by hand or by the computer. */
	FWarOnGiven OnGiven;
	/** A side has asked for something, and the answer it got. */
	FWarOnCommand OnCommand;

	/** One random stream for the rules, so that a test can repeat a match. */
	FRandomStream Dice;
	/** The seed of the dice: `-WarSeed=7` on the command line, or one by chance. It is logged, to play a match again. */
	static int32 SeedFrom(const TCHAR* CommandLine);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	void Step();
	/** Which units make way for their own side, and which are solid (content/mechanics/step-aside.json). */
	void TeachWay(URTSUnitMovement& Army) const;

	UPROPERTY(Transient) TArray<TObjectPtr<AWarSide>> AllSides;
	UPROPERTY(Transient) TArray<TObjectPtr<UWarBody>> AllBodies;
	FWarOnStep Phases[int32(EWarPhase::Count)];
	FWarOnPart Rest;
	int32 Turn = 0; // the part of the step that comes next; 0: a new step
	TMap<EWarOrder, FOrderStep> Steps;
	TArray<TPair<int32, FChooseOrder>> Clicks;
	TMap<FName, FDoCommand> Commands;
	struct FSomeCommand
	{
		FName Verb;
		TFunction<bool(const FWarCommand&)> Takes;
		FDoCommand Do;
	};
	TArray<FSomeCommand> SomeCommands;
	/** Groups that form up, by FWarOrder::Muster. */
	struct FMuster { TSet<TWeakObjectPtr<UWarUnit>> Missing; int32 All = 0; double Until = 0.0; };
	TMap<int32, FMuster> Musters;
	int32 LastMuster = 0;
	FString SetFormation(AWarSide& Asking, const FWarCommand& Wanted);
	double Played = 0.0;
	float Left = 0.f;
	bool bRunning = false;
};

