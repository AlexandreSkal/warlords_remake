#pragma once
#include <string>

// Human buildings. Hits, combat and armor follow the reference records named
// on each row. Costs of the first three are still prototype values.
struct BuildingType {
    const char* kind;
    int gold, stone;
    int ticks;  // Peasant work, at 8 ticks per 3 seconds of reference build time
    int hits, combat;
    int piercing, crushing, slashing, fire, magic;
    int body;   // Radius on the ground, in hundredths of a world unit
    int damage = 0, range100 = 0, speed = 0; // Towers only
};

inline constexpr int palace_body = 202;
inline constexpr BuildingType human_buildings[] = {
    {"palace",    0,  0,  80, 500,15, 4,3,4,3,3, palace_body},            // BKP0
    {"barracks", 50, 30,  80, 600,10, 4,3,4,4,3, palace_body},            // BABA
    {"shrine",   50, 30,  80, 500,10, 4,3,4,3,3, palace_body},            // BMSH
    {"tower",   350,250, 200, 300,13, 4,4,4,4,3, 100, 25,900,1},          // BWTC
};

inline const BuildingType* building_type(const std::string& kind) {
    for (const auto& type : human_buildings) if (kind == type.kind) return &type;
    return nullptr;
}
