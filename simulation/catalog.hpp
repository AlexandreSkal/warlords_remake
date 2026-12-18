#pragma once
#include "human_buildings.hpp"
#include <array>
#include <string>
#include <vector>

// Mechanic values the simulation applies, in its own units: ticks and
// hundredths of a world unit. A match loads them from content/mechanics
// (balance.hpp); the defaults are the built-in baseline of standalone tests.
struct Rules {
    int hero_radius = hero_conversion_radius;
    int radius_per_command = command_radius_step;
    int base_command = hero_command; // Command of a starting Hero
    int palace_radius = palace_conversion_radius;
    int convert_ticks = conversion_ticks;
    int palace_convert_ticks = 2*conversion_ticks;
    int repair_ticks = ::repair_ticks;
    int splash_radius = 150;
    int terror_ticks = ::terror_ticks;
    bool operator==(const Rules&) const = default;
};

// Everything a match knows about its units: stats and traits per role, what
// each building trains at what price and time, and the mechanic values.
struct Catalog {
    std::array<Stats,role_count> units{};
    std::vector<RecruitType> recruits;
    Rules rules;

    const Stats& stats(Role role) const { return units[int(role)]; }
    // A unit trained in more than one building is looked up by the building.
    const RecruitType* recruit(Role role, const std::string& site = "") const {
        for (const auto& type : recruits)
            if (type.role == role && (site.empty() || site == type.site)) return &type;
        return nullptr;
    }

    // The values compiled into the simulation, for tests without data files.
    static Catalog builtin() {
        Catalog catalog;
        for (int i = 0; i < role_count; ++i) catalog.units[i] = human_stats(Role(i));
        catalog.recruits.assign(std::begin(human_recruits),std::end(human_recruits));
        return catalog;
    }
};
