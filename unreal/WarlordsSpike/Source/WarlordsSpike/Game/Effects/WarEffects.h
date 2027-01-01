#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarEffects.generated.h"

class UInstancedStaticMeshComponent;
class UPointLightComponent;
class UWarBody;
class UWarMatch;
class UWarUnit;
class UWarMissiles;
struct FWarShot;

/** What a puff is made of; M_FxPuff draws each its own way. */
enum class EWarPuff : uint8 { Fire, Smoke, Dust, Blood, Spark, Jet, Lick, Orb, Bolt, Glow, Billow, Beam, Magic, Frost, Ribbon, Veil };

/** What lies on the ground; M_FxStain draws each its own way. */
enum class EWarStain : uint8 { Blood, Scorch, Dent, Light, BlueLight, GoldLight };

/** Lightning on the ground; M_FxShock draws each its own way. */
enum class EWarShock : uint8 { Ring, Creep };

/** The colour of what a body bleeds; the materials know it by its number. */
enum class EWarBlood : uint8 { Red, Black, Green };

/** The colour of what a mage throws; the material knows it by its number (T607). */
enum class EWarMagic : uint8 { Blue, White, Black, Red, Pale };

/** The colour of the light of a spell; the material knows it by its number (T662). */
enum class EWarGlow : uint8 { Blue, Gold, Violet, Ember, White, Red };

/** One puff as it is born. A Jet is a whole breath, from its first flame to the last: Speed is its way in cm, Falls how
 * many seconds it pours and Strength its length in parts of the 8 m its film shows. A Billow is a ball of fire that boils and turns to smoke.
 * A Lick is a flame that climbs from At, twice as tall as Size, carried on at Speed.
 * A Beam is lightning that stands from At to At + Speed, straight as a rod, for as long as it lives.
 * A Bolt is one flash of lightning from At to At + Speed, on a card Size wide. An Orb is a ball of it, a Glow only its light; an Orb of Strength 2 bursts.
 * Magic is a glowing wisp; its Strength is its EWarMagic and, behind the point, how strong it is.
 * Frost is cold mist, which hardly shines. A Ribbon is one piece of a thread of light from At to At + Speed, Size wide when it is born
 * and Grown at its end; a Veil is light that stands Size wide and Grown high round a body with its feet at At. The Strength of both is its
 * EWarGlow and, behind the point, how strong it is. A Spark of Strength 2 is blue. The graphics card does the rest until it is gone. */
struct FWarPuff
{
	EWarPuff Kind = EWarPuff::Smoke;
	FVector At = FVector::ZeroVector;
	FVector Speed = FVector::ZeroVector; // cm/s
	float Falls = 0.f;                   // cm/s2; below 0 it rises
	float Seconds = 1.f;
	float Size = 50.f;                   // cm across when it is born
	float Grown = 100.f;                 // and at its end
	float Strength = 1.f;
	float Age = 0.f;                     // seconds it has lived already, for a steady stream
};

/** A beast whose look is its shot: only how it is drawn (`gaze` in content/effects/settings.json). */
struct FWarGazer
{
	float Size = 1.f;                           // of the streak and its flash; 1 is as wide as a man's breast
	float Aside = 0.f;                          // cm from the middle of its head to each eye
	FVector2f Drawn = FVector2f::ZeroVector;    // cm ahead and up: its eyes while the head is drawn back
};

/**
 * Blood, fire, dust and marks on the ground (T280). It only listens to the
 * match and never changes it. Puffs and stains are instances of two meshes:
 * one draw call each, born on the CPU and moved by their material. A full
 * pool gives the place of its oldest to the next one.
 */
UCLASS()
class WARLORDSSPIKE_API UWarEffects : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** A stain that is still to be seen. */
	int32 Stains(EWarStain Kind) const;
	/** Lines behind arrows and bolts that are still to be seen. */
	int32 Trails() const;
	/** Mouths that pour fire now. */
	int32 Jets() const { return Breaths.Num(); }
	/** How long a breath leaves the mouth. */
	float PourSeconds() const { return BreathSeconds; }
	/** How wide it bursts on the ground, in cm. */
	float BurstWidth() const { return BreathWidth; }
	/** Dying titans whose orb has not burst yet. */
	int32 Orbs() const { return Overloads.Num(); }
	/** Rings of lightning that open on the ground now. */
	int32 Rings() const;
	EWarBlood BloodOf(const UWarBody& Body) const;
	/** The colour of the magic of a type, from the settings. */
	EWarMagic MagicOf(FName Type) const;
	/** Where a shot of magic is to be seen: out of the staff of him who holds one ahead (T680), soon on the way the rules fly it. */
	FVector SeenAt(const FWarShot& Shot, float Time) const;
	/** Where the lightning of a shot ends: in the body of the flier it struck, which hangs at the top of its capsule, and not under its feet (T691). */
	static FVector BeamEnd(const FWarShot& Shot, const FVector& At, const UWarUnit** Struck = nullptr);
	/** The middle of the body of a flier as it is drawn now, also while it falls. */
	static FVector Chest(const UWarUnit& Flier);
	/** The straight lightning of an attack, from the shooter to what it struck; its end stays on a flier for as long as it is seen. */
	void Beam(const FVector& From, const FVector& To, const UWarUnit* Flier = nullptr);
	/** Where the beams that hold a flier end now. */
	TArray<FVector> Held() const;
	/** How this one's magic is a look that turns to stone (T676); none for all others, whose magic flies. */
	const FWarGazer* GazerOf(FName Type) const { return Gazers.Find(Type); }
	/** Lights of lightning and magic that still go out. */
	int32 Lights() const { return Flashes.Num(); }

	/** What the player chose: 0 none, 1 some, 2 much. */
	static int32 Blood();
	/** Kept for the next match too. */
	static void SetBlood(int32 Level);

	/** The place the next puff gets: it moves on with each one. */
	int32 NextPlace() const { return NextPuff; }
	/** Its place in the pool, or none when nobody sees it. */
	int32 Puff(const FWarPuff& New);
	/** Radius in cm; it spreads for Spreads seconds. Seconds 0: as long as the settings say. */
	void Stain(EWarStain Kind, const FVector& At, float Radius, float Strength = 1.f, float Spreads = 0.f, float Seconds = 0.f, EWarBlood Colour = EWarBlood::Red);

	/** Drops that fly along Way, 0 to 1 strong. */
	void Bleed(const FVector& At, const FVector& Way, float Strength, EWarBlood Colour = EWarBlood::Red);
	/** Where a ball of fire bursts. */
	void Blaze(const FVector& At, float Size = 1.f);
	/** Where lightning strikes; a Ring wider than 0 opens on the ground, so many cm. */
	void Strike(const FVector& At, float Size, float Ring);
	void Shock(EWarShock Kind, const FVector& At, float Radius, float Seconds);
	void Bolt(const FVector& From, const FVector& To, float Width, float Seconds, float Strength = 1.f);
	void BlueSparks(const FVector& At, int32 Count, float Speed, float Up, float Size);
	/** Where the magic of a mage strikes. */
	void Flare(const FVector& At, EWarMagic Colour, float Size = 1.f);
	/** A light that goes out by itself; Strength 1 is that of a Titan's blow. */
	void Flash(const FVector& At, float Seconds, float Strength, const FLinearColor& Colour);
	/** Somebody has gained a level: a pool of warm light round his feet and motes that rise from it (T657). */
	void Ascend(const UWarUnit& Unit);
	/** Loose dust under one wheel of a machine that jerks along Way as it shoots (T675). */
	void Kick(const FVector& At, const FVector& Way);
	/** A body falls into the earth there: a dark crown thrown up round it, without the clods (UWarStones::Clods). */
	void Plunge(const FVector& Ground);
	/** Where a stone comes down. */
	void Thud(const FVector& At, float Size = 1.f);
	/** The weapon of a giant comes down on somebody: dust and a dent where he stands, for those named in `blows` of the settings (T674). */
	void Pound(const UWarBody& By, const UWarBody& Target);
	/** A heavy thing is dragged over the ground from From to To: dust fans out behind it and earth flies ahead. Owed: what was not due yet. */
	void Scrape(const FVector& From, const FVector& To, float Seconds, float Size, float& Owed);
	/** A large body strikes the ground there: dust rolls out flat, without a dent. */
	void Slump(const FVector& Ground, float Size);
	/** The middle of the heavy end of his weapon as it is drawn now, for those named in `sweeps` of the settings (T727). */
	bool Swept(const UWarBody& Body, FVector& Ball) const;
	/** Puffs that weapons have scraped off the ground so far. */
	int32 Scraped() const { return ScrapedOff; }
	/** Parts of dead bodies that have not struck the ground yet. */
	int32 Falls() const { return Falling.Num(); }
	/** A building breaks down there: dust rolls out from all round its foot, Radius cm wide, for Seconds. */
	void Crumble(const FVector& At, float Radius, float Seconds);
	/** Fire poured from a mouth onto the ground, which goes from To to End; it ends with the life of By. Only to be seen. */
	void Breathe(const FVector& From, const FVector& To, const FVector& End, float Seconds, UWarBody* By = nullptr);
	/** Sets a body alight for so long. Only to be seen. */
	void Burn(UWarBody& Body, float Seconds);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FLine { FVector From, To; double Born = 0.0, Ends = 0.0; float Seconds = 0.f, Top = 0.f, Width = 0.f, Tail = 0.f; };
	struct FLying { EWarStain Kind; double Ends = 0.0; };
	struct FBreath { FVector From, To, End; TWeakObjectPtr<UWarBody> By; bool bOwned = false; double Began = 0.0; float Seconds = 0.f, Flight = 0.f, Owed = 0.f, Rolls = 0.f, Smokes = 0.f, Marked = 0.f; int32 Jets = 0, Balls = 0; };
	struct FCrumbling { FVector At; float Radius = 0.f; double Ends = 0.0; float Owed = 0.f; };
	struct FBurning { TWeakObjectPtr<UWarBody> Body; double Ends = 0.0; float Owed = 0.f; FVector Was, Going = FVector::ZeroVector; };
	struct FOverload { FVector At, Ground; double Born = 0.0; float Seconds = 0.f, Owed = 0.f; int32 Stage = 0; };
	/** A weapon that sweeps over the ground: where it was in the last frame. */
	struct FSweep { TWeakObjectPtr<const UWarBody> By; FVector Was = FVector::ZeroVector; double Ends = 0.0; float Owed = 0.f; bool bKnown = false; };
	/** What `sweeps` and `falls` in the settings say of a type. */
	struct FSweeper { float Size = 1.f; FName Bone; FVector Off = FVector::ZeroVector; };
	struct FPart { float Seconds = 0.f, Ahead = 0.f, Right = 0.f, Size = 1.f; };
	struct FFall { FVector At; double When = 0.0; float Size = 1.f; };
	/** A light that goes out by itself. */
	struct FFlash { FVector At; double Born = 0.0; float Seconds = 0.f, Strength = 0.f; FLinearColor Colour = FLinearColor(0.22f, 0.5f, 1.f); TWeakObjectPtr<const UWarUnit> On; };
	/** A beam on a flier: the places of its line and of the glow at its end in the pool, and when those were born. */
	struct FHeld { FVector From, To; TWeakObjectPtr<const UWarUnit> On; int32 Line = INDEX_NONE, Glow = INDEX_NONE; double LineBorn = 0.0, GlowBorn = 0.0, Ends = 0.0; };
	/** A lamp that shines on what stands around a breath or a flash. */
	void Shine(const FVector& At, float Strength, const FLinearColor& Colour = FLinearColor(1.f, 0.36f, 0.08f), float Reach = 900.f);
	/** One flash of lightning between two places. */
	/** The orb round a dying titan; false when it has burst. */
	bool Grow(FOverload& Each, float DeltaTime);
	/** Moves the ends of the beams with the fliers they struck. */
	void Hold();
	/** Nobody there sees it. What began in sight of the player is shown to its end, for the fog falls as soon as his titan is dead. */
	bool Hidden(const FVector& At) const;
	/** The arcs and the tail of a ball of lightning in the air. */
	void Crackle(const FWarShot& Shot, float DeltaTime);
	/** The heart and the tail of magic in the air. */
	void Weave(const FWarShot& Shot, float DeltaTime);

	void Hurt(UWarBody& Body, float Amount, UWarBody* By);
	void Died(UWarBody& Body, UWarBody* By);
	void WindUp(const UWarBody& By, const UWarBody& Target, float Seconds);
	/** False when the sweep is over. */
	bool Sweep(FSweep& Each, float DeltaTime);
	void Started(const FWarShot& Shot);
	void Pour(FBreath& Each, float DeltaTime);
	void Ended(const FWarShot& Shot, const FVector& At);
	bool Bleeds(const UWarBody& Body) const;
	/** The figure lies there for a while; the oldest makes room. For the rules it is gone sooner (UWarUnit::Die). */
	void Lay(AActor& Fallen);
	/** A line behind an arrow, from now until it is over. */
	void Trail(const FWarShot& Shot);
	void WriteTrail(int32 Index);
	UInstancedStaticMeshComponent* Pool(const TCHAR* Material, const TCHAR* Shape, int32 Most, int32 Numbers);
	double Now() const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Puffs;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Marks;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Lines;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Shocks;
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> Lamps;
	int32 LampsLit = 0;
	TArray<FLying> Lying;
	TArray<FLine> Drawn;         // one for each instance of Lines
	TMap<uint32, int32> Flying;  // the shots in the air, by the line of each
	TArray<TWeakObjectPtr<AActor>> Fallen; // oldest first
	TMap<FName, EWarBlood> BloodOfRace, BloodOfUnit;
	TMap<FName, EWarMagic> MagicOfUnit;
	TMap<FName, FVector2f> Staffs; // cm ahead of him and over the ground
	TMap<FName, FWarGazer> Gazers;
	TMap<FName, float> Blows; // how large the dust is, 1 as under a stone of the Catapult
	TMap<FName, FSweeper> Sweepers;
	TMap<FName, TArray<FPart>> FallsOf;
	TArray<FSweep> Sweeps;
	TArray<FFall> Falling;
	int32 ScrapedOff = 0;
	TArray<FBreath> Breaths;
	TArray<FBurning> Fires;
	TArray<FCrumbling> Crumbles;
	TArray<FOverload> Overloads;
	TArray<FFlash> Flashes;
	TArray<FHeld> Beams;
	TSet<uint32> Witnessed;                          // the balls of a titan the player saw dying
	bool bWitnessed = false;                         // what is made now belongs to such a death
	TArray<double> RingEnds;                         // one for each instance of Shocks
	TMap<uint32, TPair<int32, double>> Balls;        // the shots of lightning in the air: the orb of each, and when that was born
	TArray<double> PuffBorn;
	TSet<FName> DryTags, DryRaces, DryUnits;
	int32 NextPuff = 0, NextStain = 0, NextLine = 0, NextShock = 0, MostStains = 0, MostFallen = 0;
	float BreathSeconds = 0.f, BreathWidth = 0.f, JetWidth = 0.f, BreathLight = 0.f;
	float OrbRadius = 0.f, OrbStarts = 0.f, OrbBursts = 0.f, BallRadius = 0.f, BlueLight = 0.f;
	float StainSeconds = 0.f, FadeSeconds = 0.f, LieSeconds = 0.f;
};
