#pragma once
#include <algorithm>
#include <cstdint>

enum class Role { Knight, Peasant, BlackMage, Mercenary, RedMage, WhiteMage, KnightLord,
                  Pikeman, Squire, Catapult, Sirian, Hero, Eagle, Pegasus, Dragon,
                  Archon, Daemon, AirElemental, FireElemental, EarthElemental, WaterElemental };
inline constexpr int role_count = 21;
inline const char* role_name(Role role) {
    constexpr const char* names[] = {"Knight","Peasant","Black Mage","Mercenary","Red Mage","White Mage","Knight Lord",
                                     "Pikeman","Squire","Catapult","Sirian","Hero","Eagle","Pegasus","Dragon",
                                     "Archon","Daemon","Air Elemental","Fire Elemental","Earth Elemental","Water Elemental"};
    return names[int(role)];
}

// Pure damage ignores armor.
enum class DamageType { Piercing, Crushing, Slashing, Fire, Magic, Pure };

// Built-in baseline for standalone tests. A match loads these traits from the
// Balance files instead (balance.hpp).
inline bool cavalry(Role role) {
    return role == Role::Mercenary || role == Role::Knight || role == Role::KnightLord;
}

struct Stats {
    int team = 1, max_hp = 100, damage = 20, period = 20, range100 = 210;
    Role role = Role::Knight;
    // Zero combat denotes an untyped, fixed-damage sandbox actor.
    int combat = 0, piercing = 2, slashing = 2, magic = 2;
    int crushing = 2, fire = 2;
    DamageType type = DamageType::Slashing;
    bool missile = false;
    int speed = 15; // hundredths per tick
    int sight100 = 1000;
    int command = 0; // Heroes only: widens the conversion radius
    // Traits from the unit's tags and rules (balance.hpp), set by human_stats here.
    bool flier = false, cavalry = false, splash = false, terror = false;
    bool air_attack = false;   // Can strike fliers
    int vs_cavalry = 100;      // Damage against cavalry, in percent
    bool operator==(const Stats&) const = default;
};

// Command skill of a level 1 Hero. A guess, like its Conversion skill of 10.
inline constexpr int hero_command = 10;

inline bool flies(Role role) {
    return role == Role::Eagle || role == Role::Pegasus || role == Role::Dragon;
}

// Enemies struck by these run away (manual, Psychological Effects).
inline bool elemental(Role role) {
    return role == Role::AirElemental || role == Role::FireElemental ||
           role == Role::EarthElemental || role == Role::WaterElemental;
}
inline bool terrifies(Role role) { return role == Role::Sirian || role == Role::Dragon || elemental(role); }

// Blows that also hurt the enemies around the target.
inline bool splashes(Role role) {
    return role == Role::Catapult || role == Role::Sirian || role == Role::Dragon;
}

inline Stats base_human_stats(Role role) {
    // Reference records AHBX to ASCA. One missile tile is 75 hundredths. Cooldown
    // and speed are prototype values.
    using enum DamageType;
    if (role == Role::Peasant) return {1,10,5,20,210,role,1,1,1,1,1,1,Piercing};
    if (role == Role::BlackMage) return {1,120,40,20,450,role,10,1,1,4,1,1,Magic,true};
    if (role == Role::Mercenary) return {1,120,20,20,210,role,9,2,2,2,2,2,Slashing};
    if (role == Role::RedMage) return {1,100,35,20,600,role,10,1,1,4,1,5,Fire,true};
    if (role == Role::WhiteMage) return {1,100,25,20,450,role,10,2,2,4,2,2,Magic,true};
    if (role == Role::KnightLord) return {1,220,40,20,210,role,16,4,4,2,4,3,Slashing};
    if (role == Role::Pikeman) return {1,40,10,20,210,role,7,2,2,2,2,2,Piercing};
    if (role == Role::Squire) return {1,30,8,20,450,role,2,1,1,2,1,2,Piercing,true};
    if (role == Role::Catapult) return {1,50,60,20,1050,role,10,3,3,1,2,0,Crushing,true};
    if (role == Role::Eagle) return {1,60,10,20,210,role,7,0,1,1,1,1,Slashing};
    if (role == Role::Pegasus) return {1,110,30,20,210,role,9,2,2,2,2,2,Crushing};
    if (role == Role::Dragon) return {1,400,50,20,300,role,20,3,4,4,4,4,Fire,true};
    if (role == Role::Sirian) return {1,850,140,20,210,role,35,6,7,6,7,6,Pure};
    // Common creatures from the temples, records AAAR to AAEW.
    if (role == Role::Archon) return {1,180,40,20,210,role,16,2,2,4,2,4,Fire};
    if (role == Role::Daemon) return {1,240,50,20,210,role,15,3,3,4,3,4,Slashing};
    if (role == Role::AirElemental) return {1,150,25,20,210,role,13,3,3,3,3,3,Crushing};
    if (role == Role::FireElemental) return {1,120,25,20,600,role,10,2,2,4,2,4,Fire,true};
    if (role == Role::EarthElemental) return {1,200,50,20,210,role,18,4,4,3,4,4,Crushing};
    if (role == Role::WaterElemental) return {1,150,50,20,300,role,10,4,4,2,4,1,Magic,true};
    // A level 1 Human hero, as observed in a WBC2 skirmish.
    if (role == Role::Hero) return {1,300,21,20,210,role,10,2,2,2,2,2,Slashing};
    return {1,150,30,20,210,role,11,3,4,2,3,3,Slashing};
}

inline Stats human_stats(Role role) {
    auto stats = base_human_stats(role);
    // Compress the reference speed ranks around the original Knight pace.
    switch (role) {
    case Role::Catapult: stats.speed = 9; break;
    case Role::Peasant: case Role::BlackMage: case Role::WhiteMage: stats.speed = 11; break;
    case Role::Pikeman: case Role::RedMage: stats.speed = 12; break;
    case Role::Hero: stats.speed = 13; stats.command = hero_command; break;
    case Role::Squire: case Role::Eagle: stats.speed = 14; break;
    case Role::Knight: case Role::Dragon: break;
    case Role::KnightLord: case Role::Sirian: stats.speed = 16; break;
    case Role::Pegasus: stats.speed = 17; break;
    case Role::Mercenary: stats.speed = 18; break;
    // Temple creatures, mapped from reference speeds 3 to 16 (a guess).
    case Role::Archon: break;
    case Role::Daemon: stats.speed = 13; break;
    case Role::AirElemental: stats.speed = 17; break;
    case Role::FireElemental: stats.speed = 12; break;
    case Role::EarthElemental: stats.speed = 8; break;
    case Role::WaterElemental: stats.speed = 10; break;
    }
    stats.flier = flies(role);
    stats.cavalry = cavalry(role);
    stats.splash = splashes(role);
    stats.terror = terrifies(role);
    stats.air_attack = stats.flier || (stats.missile && role != Role::Catapult);
    if (role == Role::Pikeman) stats.vs_cavalry = 300;
    switch (role) {
    case Role::Knight: case Role::KnightLord: stats.sight100 = 900; break;
    case Role::Catapult: case Role::Mercenary: stats.sight100 = 1200; break;
    case Role::Dragon: stats.sight100 = 1400; break;
    case Role::Eagle: stats.sight100 = 1600; break;
    case Role::Archon: stats.sight100 = 1200; break;
    case Role::Daemon: stats.sight100 = 1400; break;
    case Role::FireElemental: stats.sight100 = 800; break;
    default: break;
    }
    return stats;
}

// Land fighters cannot strike fliers. Neither can a Catapult.
inline bool reaches(const Stats& a, const Stats& b) {
    return !b.flier || a.air_attack;
}

inline int armor_against(const Stats& s, DamageType type) {
    switch (type) {
    case DamageType::Piercing: return s.piercing;
    case DamageType::Crushing: return s.crushing;
    case DamageType::Slashing: return s.slashing;
    case DamageType::Fire: return s.fire;
    case DamageType::Magic: case DamageType::Pure: break;
    }
    return s.magic;
}

// Tables from the game, see reverse-engineering/notes/combat.md. Melee rows run
// from a combat difference of -20 to +20: death blow, critical, good, marginal.
inline constexpr int melee_odds[41][4] = {
    {1,2,15,30},{1,2,16,31},{1,2,16,32},{1,2,17,33},{1,2,17,34},{1,2,18,35},{1,2,18,36},
    {1,2,19,37},{1,2,19,38},{1,2,20,39},{1,3,20,40},{1,3,21,41},{1,3,21,42},{1,3,22,43},
    {1,3,22,44},{2,4,23,45},{2,4,23,46},{2,4,24,47},{2,4,24,48},{2,4,25,49},{2,5,25,50},
    {2,5,27,55},{3,6,30,60},{3,6,32,65},{3,7,35,70},{3,7,37,75},{3,7,39,78},{4,8,40,81},
    {4,8,42,84},{4,9,43,87},{4,10,45,90},{4,11,46,92},{4,12,48,94},{4,13,49,95},{4,14,50,96},
    {5,15,55,97},{6,16,60,98},{7,17,65,99},{8,18,70,99},{9,19,75,99},{10,20,80,99},
};
inline constexpr int missile_odds[] = {1,10,20,25,30,35,40,45,50,55,60,65,70,75,78,81,84,87,90,92,94,95,96,97,98,99};
inline constexpr int armor_percent[] = {150,120,100,80,60,50,40,30,20};

inline int64_t strike_damage(const Stats& a, const Stats& b, int roll, bool adjacent=false) {
    if (!a.combat) return a.damage;
    int64_t damage = a.damage;
    if (b.cavalry) damage = damage*a.vs_cavalry/100;
    if (a.missile) {
        // Halved at point blank. No elevation or weather modifiers.
        if (roll > missile_odds[std::clamp(adjacent ? a.combat/2 : a.combat,0,25)]) return 0;
    } else {
        const auto* odds = melee_odds[std::clamp(a.combat-b.combat,-20,20)+20];
        if (roll <= odds[0]) damage *= 4;
        else if (roll <= odds[1]) damage *= 2;
        else if (roll > odds[3]) damage = 1;
        else if (roll > odds[2]) damage /= 2;
    }
    if (a.type == DamageType::Pure) return std::max<int64_t>(1,damage);
    const int armor = armor_against(b,a.type);
    return armor >= 9 ? 0 : std::max<int64_t>(1,damage*armor_percent[armor]/100);
}

// Only small or medium land units fit in a tower.
inline bool garrisons(Role role) {
    return !flies(role) && role != Role::Catapult && role != Role::Sirian && role != Role::Archon &&
           role != Role::Daemon && !elemental(role);
}

// What one unit adds to the tower it stands in (manual, page 19).
struct Support { int speed, combat, damage, range; };
inline Support tower_support(Role role) {
    switch (role) {
    case Role::Peasant: case Role::Pikeman: return {1,3,0,0};
    case Role::Squire: return {0,0,10,1};
    case Role::Knight: case Role::Mercenary: case Role::KnightLord: return {2,6,0,0};
    case Role::BlackMage: case Role::RedMage: case Role::WhiteMage: return {0,0,20,1};
    case Role::Hero: return {2,6,20,2};
    case Role::Catapult: case Role::Sirian: case Role::Eagle: case Role::Pegasus: case Role::Dragon:
    case Role::Archon: case Role::Daemon: case Role::AirElemental: case Role::FireElemental:
    case Role::EarthElemental: case Role::WaterElemental: break;
    }
    return {};
}
