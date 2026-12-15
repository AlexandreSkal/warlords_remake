#pragma once
#include <algorithm>
#include <cstdint>

enum class Role { Knight, Peasant, BlackMage, Mercenary, RedMage, WhiteMage, KnightLord };
inline const char* role_name(Role role) {
    constexpr const char* names[] = {"Knight","Peasant","Black Mage","Mercenary","Red Mage","White Mage","Knight Lord"};
    return names[int(role)];
}

struct Stats {
    int team = 1, max_hp = 100, damage = 20, period = 20, range100 = 210;
    Role role = Role::Knight;
    // Zero combat denotes an untyped, fixed-damage sandbox actor.
    int combat = 0, piercing = 2, slashing = 2, magic = 2;
    bool operator==(const Stats&) const = default;
};

inline Stats human_stats(Role role) {
    // AHBX, AHGB and AHDX. Keep the prototype cooldown and map scale.
    if (role == Role::Peasant) return {1,10,5,20,210,role,1,1,1,1};
    if (role == Role::BlackMage) return {1,120,40,20,450,role,10,1,1,4};
    if (role == Role::Mercenary) return {1,120,20,20,210,role,9,2,2,2};
    if (role == Role::RedMage) return {1,100,35,20,600,role,10,1,1,4};
    if (role == Role::WhiteMage) return {1,120,40,20,450,role,10,2,2,4};
    if (role == Role::KnightLord) return {1,220,40,20,210,role,16,3,4,2};
    return {1,150,30,20,210,role,11,3,4,2};
}

inline int64_t strike_damage(const Stats& a, const Stats& b, int roll, bool adjacent=false) {
    if (!a.combat) return a.damage;
    int64_t damage = a.damage;
    int armor = b.slashing;
    if (a.role == Role::BlackMage || a.role == Role::WhiteMage || a.role == Role::RedMage) {
        // Combat 10, halved at point blank. No elevation or weather modifiers.
        if (roll > (adjacent ? 35 : 60)) return 0;
        armor = b.magic;
    } else {
        if (a.role == Role::Peasant) armor = b.piercing;
        // Cumulative melee thresholds for the current Human matchups.
        struct Odds { int death, critical, good, marginal; };
        Odds odds;
        switch (a.combat-b.combat) {
            case -14: odds={1,2,18,36}; break;
            case -10: odds={1,3,20,40}; break;
            case -9: odds={1,3,21,41}; break;
            case -4: odds={2,4,23,46}; break;
            case 1: odds={2,5,27,55}; break;
            case 10: odds={4,10,45,90}; break;
            case -15: odds={1,2,17,35}; break;
            case -8: odds={1,3,21,42}; break;
            case -7: odds={1,3,22,43}; break;
            case -6: odds={1,3,22,44}; break;
            case -5: odds={2,4,23,45}; break;
            case -2: odds={2,4,24,48}; break;
            case -1: odds={2,4,25,49}; break;
            case 2: odds={3,6,30,60}; break;
            case 5: odds={3,7,37,75}; break;
            case 6: odds={3,7,39,78}; break;
            case 7: odds={4,8,40,81}; break;
            case 8: odds={4,8,42,84}; break;
            case 15: odds={5,15,55,97}; break;
            default: odds={2,5,25,50}; break;
        }
        if (roll <= odds.death) damage *= 4;
        else if (roll <= odds.critical) damage *= 2;
        else if (roll > odds.marginal) damage = 1;
        else if (roll > odds.good) damage /= 2;
    }
    constexpr int percent[] = {150,120,100,80,60,50,40,30,20};
    return armor >= 9 ? 0 : std::max<int64_t>(1,damage*percent[armor]/100);
}
