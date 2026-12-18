#pragma once
#include "human_combat.hpp"
#include <string>

struct Price { int gold = 0, metal = 0, crystal = 0, stone = 0; };

// The game's seconds run at 8 ticks per 3 seconds, so that a Barracks that
// takes 30 seconds in the reference takes 4 here.
constexpr int compressed(int seconds) { return seconds*8/3; }

// Human buildings, from the reference record named on each row.
struct BuildingType {
    const char* kind;
    const char* name;
    int palace; // Level needed. One is not enforced: a side may build before its first Palace.
    Price price;
    int ticks;  // Peasant work
    int hits, combat;
    int piercing, crushing, slashing, fire, magic;
    int body;   // Radius on the ground, in hundredths of a world unit
    int damage = 0, range100 = 0, speed = 0; // Towers only
};

inline constexpr int palace_body = 202;

// A Hero's conversion of the mines and enemy buildings in reach; a Palace takes
// twice as long. For buildings this is a guess: the reference time is unknown.
inline constexpr int conversion_ticks = 200;
// Peasants and the Hero repair their own buildings for free, one hit point
// every repair_ticks each (10 a second). Rate and price are guesses (T104).
inline constexpr int repair_ticks = 2;

// Conversion radii, in hundredths (owner, T102). A starting Hero reaches the
// four mines around its start position with a small margin: the farthest is
// 7.62 units away. Each Command point above the start adds a fifth of a unit,
// a guess. The manual says the Keep covers a wide area: 15 units is a guess.
inline constexpr int hero_conversion_radius = 800;
inline constexpr int command_radius_step = 20;
inline constexpr int palace_conversion_radius = 1500;

// Terror: run away from enemies at -2 speed for 15 seconds.
inline constexpr int terror_ticks = compressed(15);
inline constexpr int terror_flight = 1000; // How far a terrified unit runs, in hundredths
// Heal Group (spells.json): 50 points to every ally in the command radius.
// Its 15 mana are modelled as the time to regain them at one per second.
inline constexpr int heal_amount = 50, heal_radius = 600, heal_ticks = compressed(15);
inline constexpr BuildingType human_buildings[] = {
    {"palace",       "Palace",       1,{100,0,0,100},    compressed(60),500,15, 4,3,4,3,3, palace_body},   // BKP0
    {"barracks",     "Barracks",     1,{100,0,0,100},    compressed(30),600,10, 4,3,4,4,3, palace_body},   // BABA
    {"smithy",       "Smithy",       1,{100,0,0,100},    compressed(30),500,10, 4,3,4,2,2, 190},           // BPSM
    {"archery range","Archery Range",2,{100,0,0,0},      compressed(45),400,10, 4,4,4,0,2, 140},           // BPAC
    {"stables",      "Stables",      2,{150,0,0,150},    compressed(30),600,10, 3,3,3,0,2, 190},           // BPSB
    {"market",       "Market",       2,{200,0,0,50},     compressed(30),450,10, 4,3,3,0,2, 190},           // BPMA
    {"eyrie",        "Eyrie",        3,{100,0,0,200},    compressed(45),300,10, 4,4,4,2,2, 130},           // BAE0
    {"cathedral",    "Cathedral",    3,{200,0,0,200},    compressed(45),600,10, 4,4,4,2,2, 180},           // BPCA
    {"library",      "Library",      4,{100,0,0,200},    compressed(30),650,10, 4,4,4,3,2, 150},           // BPLI
    {"tower",        "Tower",        1,{350,0,0,250},    compressed(75),300,13, 4,4,4,4,3, 100, 25,900,1}, // BWTC
    {"wall",         "Wall",         1,{20,0,0,40},      compressed(15),600,20, 4,4,4,4,3, 50},            // BWG0
    // Common temples stand on the map from the start; nobody builds them.
    // Combat 10 and the radius are guesses.
    {"celestial temple","Celestial Temple",1,{},         0,600,10, 4,4,4,4,4, 190},                        // BTCE
    {"dragon temple",   "Dragon Temple",   1,{},         0,600,10, 4,4,4,4,4, 190},                        // BTDR
    {"elemental temple","Elemental Temple",1,{},         0,600,10, 4,4,4,4,4, 190},                        // BTEL
    {"infernal temple", "Infernal Temple", 1,{},         0,600,10, 4,4,4,4,4, 190},                        // BTIN
};

// Neutral at the start, taken by conversion, usable by any race.
inline bool temple(const std::string& kind) { return kind.ends_with(" temple"); }

inline const BuildingType* building_type(const std::string& kind) {
    for (const auto& type : human_buildings) if (kind == type.kind) return &type;
    return nullptr;
}

// Wall sections this far apart leave no gap for a unit.
inline constexpr int wall_step = 110;

// The levels above the first, from BKP1 to BKP4 and BAE1 to BAE2. Each adds 100 hits.
struct Upgrade { const char* kind; int level; Price price; int ticks; int palace = 1; };
inline constexpr Upgrade human_upgrades[] = {
    {"palace",2,{300,0,0,100},compressed(60)}, {"palace",3,{500,0,0,100},compressed(60)},
    {"palace",4,{1000,0,0,200},compressed(60)}, {"palace",5,{1000,500,500,500},compressed(120)},
    {"eyrie",2,{300,0,0,300},compressed(60),4}, {"eyrie",3,{500,0,0,500},compressed(90),5},
};

inline const Upgrade* next_upgrade(const std::string& kind, int level) {
    for (const auto& next : human_upgrades) if (kind == next.kind && next.level == level+1) return &next;
    return nullptr;
}

// What each building trains and what it takes, from Building.cfg.
struct RecruitType {
    Role role;
    const char* site;
    Price price;
    int ticks;
    int palace = 1;
    const char* needs[2] = {};
    bool unique = false;
    int level = 1; // Of the building that trains it
};

inline constexpr RecruitType human_recruits[] = {
    {Role::Peasant,   "palace",   {20,0,0,0},            compressed(25)},
    {Role::Pikeman,   "barracks", {0,40,0,0},            compressed(20)},
    {Role::Squire,    "barracks", {60,0,0,0},            compressed(25),1,{"archery range"}},
    {Role::Catapult,  "smithy",   {120,0,0,60},          compressed(45),1,{"library"}},
    {Role::Mercenary, "stables",  {100,0,0,0},           compressed(40)},
    {Role::Knight,    "stables",  {150,150,0,0},         compressed(110),1,{"cathedral"}},
    {Role::KnightLord,"stables",  {300,300,0,0},         compressed(200),1,{"cathedral","library"}},
    {Role::WhiteMage, "library",  {0,0,200,0},           compressed(120),4},
    {Role::RedMage,   "library",  {100,0,100,0},         compressed(120),5},
    {Role::BlackMage, "library",  {200,0,200,0},         compressed(120),5},
    {Role::Sirian,    "cathedral",{1200,1200,1200,1200}, compressed(600),5,{},true},
    {Role::Eagle,     "eyrie",    {45,0,0,0},            compressed(30)},
    {Role::Pegasus,   "eyrie",    {100,0,100,0},         compressed(60),1,{},false,2},
    {Role::Dragon,    "eyrie",    {1000,0,1000,0},       compressed(360),1,{},false,3},
    // Temples, from the [PRODUCTION] rows of BTCE to BTIN and the unit records.
    {Role::Archon,        "celestial temple",{600,0,600,0},  compressed(120)},
    {Role::Dragon,        "dragon temple",   {1000,0,1000,0},compressed(360)},
    {Role::AirElemental,  "elemental temple",{0,0,300,0},    compressed(80)},
    {Role::FireElemental, "elemental temple",{0,100,250,0},  compressed(80)},
    {Role::EarthElemental,"elemental temple",{0,0,0,300},    compressed(80)},
    {Role::WaterElemental,"elemental temple",{0,0,200,0},    compressed(60)},
    {Role::Daemon,        "infernal temple", {550,550,0,0},  compressed(90)},
};

// A unit trained in more than one building is looked up by the building.
inline const RecruitType* recruit_type(Role role, const std::string& site = "") {
    for (const auto& type : human_recruits)
        if (type.role == role && (site.empty() || site == type.site)) return &type;
    return nullptr;
}

// Research, from Building.cfg [PRODUCTION] side H. Prices and seconds come from
// the reference executable (0x4334e0); effects from Help.cfg and 0x431700.
// Left out: Rites of Dawn (no night), Grand Paladin (no Undead), Holy Word
// (no evil units), Mysticism and Spell or Arcane Research (no spells).
struct ResearchType {
    const char* code;
    const char* name;
    const char* site;
    Price price;
    int ticks;
    int level = 1;              // Of the building that offers it
    const char* needs = nullptr; // Research learned first
    const char* effect = "";
};

inline constexpr ResearchType human_research[] = {
    {"PPGU","Palace Guard",   "palace",       {150,150,0,0},    compressed(60), 1,nullptr,"+4 Combat for Pikemen"},
    {"PRGU","Royal Guard",    "palace",       {250,250,0,0},    compressed(90), 3,"PPGU", "+9 Combat for Pikemen"},
    {"PWE0","Weaponsmith I",  "smithy",       {200,200,0,0},    compressed(60), 1,nullptr,"+5 melee damage"},
    {"PWE1","Weaponsmith II", "smithy",       {400,400,0,0},    compressed(90), 1,"PWE0", "+10 melee damage"},
    {"PAR0","Armorer I",      "smithy",       {200,200,0,0},    compressed(60), 1,nullptr,"+1 Armor for all units"},
    {"PAR1","Armorer II",     "smithy",       {400,400,0,0},    compressed(90), 1,"PAR0", "+2 Armor for all units"},
    {"PWAR","Warhorse",       "stables",      {200,0,0,0},      compressed(60), 1,nullptr,"+2 Combat for cavalry"},
    {"PFLE","Fletcher",       "archery range",{300,0,0,0},      compressed(60), 1,nullptr,"+5 arrow damage"},
    {"PBOW","Bowyer",         "archery range",{200,0,0,0},      compressed(60), 1,nullptr,"+2 arrow range"},
    {"PFLA","Flaming Arrows", "archery range",{800,0,1000,0},   compressed(180),1,nullptr,"Arrows do fire damage"},
    {"PIB0","Income I",       "market",       {120,120,120,120},compressed(60), 1,nullptr,"+1 income from all mines"},
    {"PIB1","Income II",      "market",       {200,200,200,200},compressed(90), 1,"PIB0", "+2 income from all mines"},
    {"PIB2","Income III",     "market",       {300,300,300,300},compressed(120),1,"PIB1", "+4 income from all mines"},
    {"PTRA","Trade",          "market",       {500,500,500,500},compressed(60), 1,nullptr,"Trade one resource for another"},
    {"PHOC","Holy Relic",     "cathedral",    {200,0,400,0},    compressed(120),1,nullptr,"25% faster conversions"},
    {"PKNI","Knightly Order", "cathedral",    {0,200,300,0},    compressed(60), 1,nullptr,"+2 Combat and +2 Speed for Knights"},
    {"PPAL","Paladin",        "cathedral",    {0,400,400,0},    compressed(120),1,nullptr,"Knights do double damage"},
};

inline const ResearchType* research_type(const std::string& code) {
    for (const auto& type : human_research) if (code == type.code) return &type;
    return nullptr;
}

// What a Market pays back, in percent of what is sold (Skills.cfg SPECL_TEXT_105).
inline constexpr int trade_percent = 50;

// The rate a mine gains from the Income research, in the units of Deposit::rate().
inline int income_bonus(bool first, bool second, bool third) {
    return 10*(third ? 4 : second ? 2 : first ? 1 : 0);
}

inline bool knight(Role role) { return role == Role::Knight || role == Role::KnightLord; }

// Each research adds to what the earlier ones gave, so that the totals match
// Help.cfg: Royal Guard +5 over Palace Guard, Weaponsmith II +5 over I.
inline void improve(Stats& s, const std::string& code) {
    if (!s.combat) return;
    if (code == "PPGU" && s.role == Role::Pikeman) s.combat += 4;
    if (code == "PRGU" && s.role == Role::Pikeman) s.combat += 5;
    if ((code == "PWE0" || code == "PWE1") && !s.missile) s.damage += 5;
    if (code == "PAR0" || code == "PAR1")
        for (int* armor : {&s.piercing,&s.crushing,&s.slashing,&s.fire}) *armor += 1;
    if (code == "PWAR" && cavalry(s.role)) s.combat += 2;
    if (code == "PFLE" && s.role == Role::Squire) s.damage += 5;
    if (code == "PBOW" && s.role == Role::Squire) s.range100 += 150; // Two missile tiles
    if (code == "PFLA" && s.role == Role::Squire) s.type = DamageType::Fire;
    if (code == "PKNI" && knight(s.role)) { s.combat += 2; s.speed += 2; }
    if (code == "PPAL" && knight(s.role)) s.damage *= 2;
}
