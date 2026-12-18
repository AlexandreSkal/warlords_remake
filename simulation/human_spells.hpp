#pragma once
#include "human_buildings.hpp"
#include <string>
#include <vector>

// Human spells from spells.json, at their normal (unmastered) strength. Cure
// is left out: there is no disease or poison to cure yet.
// Mana: every mage holds up to mana_max and regains one a second; heroes have
// none yet. The pool size and that mages start full are guesses.
inline constexpr int mana_max = 40;
inline constexpr int mana_scale = 8;  // Mana is kept in eighths...
inline constexpr int mana_regen = 3;  // ...three a tick: one a compressed second
inline constexpr int kill_mana = 5;   // A Black Mage's gain per enemy unit killed

enum class SpellEffect { Heal, Burn, ResistFire, Freeze, Drain };

struct SpellType {
    const char* code;
    const char* name;
    Role caster;
    SpellEffect effect;
    int mana;
    int radius;     // Hundredths of a world unit around the caster
    int amount = 0; // Hit points healed or taken
    int ticks = 0;  // How long it lasts
    const char* summary = "";
};

// The command radius is taken as 600, the Heal Group radius from T088. Ring of
// Fire reaches 6 grid squares of 75 (the missile tile).
inline constexpr SpellType human_spells[] = {
    {"HEAL", "Heal Group",  Role::WhiteMage,SpellEffect::Heal,      15,heal_radius,heal_amount,0,"Heals 50 on allies around"},
    {"RING", "Ring of Fire",Role::RedMage,  SpellEffect::Burn,      30,450,60,0,"60 fire damage to enemies around"},
    {"RFIR", "Resist Fire", Role::RedMage,  SpellEffect::ResistFire,7, heal_radius,0,compressed(60),"Allies around ignore fire for a minute"},
    {"ICE",  "Hand of Ice", Role::BlackMage,SpellEffect::Freeze,    10,heal_radius,20,0,"20 damage to enemies around"},
    {"DRAIN","Drain Mana",  Role::BlackMage,SpellEffect::Drain,     12,heal_radius,0,0,"Empties the mana of enemy casters around"},
};

inline const SpellType* spell_type(const std::string& code) {
    for (const auto& spell : human_spells) if (code == spell.code) return &spell;
    return nullptr;
}

// A caster's spells in key order: Q, then Z.
inline std::vector<const SpellType*> spells_of(Role role) {
    std::vector<const SpellType*> result;
    for (const auto& spell : human_spells) if (spell.caster == role) result.push_back(&spell);
    return result;
}

inline bool caster(Role role) { return !spells_of(role).empty(); }

// A dying Sirian explodes, hurting every unit this close (both guesses).
inline constexpr int sirian_blast_damage = 100, sirian_blast_radius = 300;
