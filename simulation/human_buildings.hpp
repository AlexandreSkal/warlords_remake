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
    int palace; // Level needed. One is not enforced: every side starts there.
    Price price;
    int ticks;  // Peasant work
    int hits, combat;
    int piercing, crushing, slashing, fire, magic;
    int body;   // Radius on the ground, in hundredths of a world unit
    int damage = 0, range100 = 0, speed = 0; // Towers only
};

inline constexpr int palace_body = 202;
inline constexpr BuildingType human_buildings[] = {
    {"palace",       "Palace",       1,{},               compressed(60),500,15, 4,3,4,3,3, palace_body},   // BKP0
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
};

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
};

inline const RecruitType* recruit_type(Role role) {
    for (const auto& type : human_recruits) if (type.role == role) return &type;
    return nullptr;
}
