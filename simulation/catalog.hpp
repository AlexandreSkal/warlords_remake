#pragma once
#include "human_buildings.hpp"
#include <array>
#include <map>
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
    // Day, then night, in ticks of 50 ms (weather-modifier: 8 and 4 minutes).
    int day_ticks = 8*60*20, night_ticks = 4*60*20;
    // Speed going up and down a ramp (slope-speed), and the damage of a
    // ranged attack from a higher cell (high-ground), in thousandths.
    int uphill = 800, downhill = 1200, high_ground = 1200;
    bool high_ground_ranged_only = true;
    // Footprints in cells per side, by building kind and "mine" (building-grid).
    // A tree fills one cell. Kinds not listed take two.
    std::map<std::string,int> footprints = {
        {"palace",2},{"barracks",2},{"smithy",2},{"archery range",2},{"stables",2},
        {"market",2},{"eyrie",2},{"cathedral",2},{"library",2},{"tower",1},{"wall",1},{"gate",1},
        {"celestial temple",2},{"dragon temple",2},{"elemental temple",2},
        {"infernal temple",2},{"mine",2}};
    int footprint(const std::string& kind) const {
        auto size = footprints.find(kind);
        return size == footprints.end() ? 2 : size->second;
    }
    // Long footprints (T118): cells along their length, footprint cells deep.
    // A gate runs along x, or along z when turned. Kinds not listed are square.
    std::map<std::string,int> lengths = {{"gate",4}};
    int length(const std::string& kind) const {
        auto size = lengths.find(kind);
        return size == lengths.end() ? footprint(kind) : size->second;
    }
    // Prices and Peasant work read from content, by kind (mechanics/gate,
    // T114). Kinds not listed keep the values of human_buildings.
    std::map<std::string,Price> prices = {{"gate",building_type("gate")->price}};
    std::map<std::string,int> build_ticks = {{"gate",building_type("gate")->ticks}};
    Price price(const std::string& kind) const {
        auto found = prices.find(kind);
        return found != prices.end() ? found->second : building_type(kind)->price;
    }
    int ticks(const std::string& kind) const {
        auto found = build_ticks.find(kind);
        return found != build_ticks.end() ? found->second : building_type(kind)->ticks;
    }
    bool operator==(const Rules&) const = default;
};

// Combat a unit gains or loses by day, by night, in fine weather and in rain,
// from its race's row of the weather-modifier table.
struct WeatherCombat {
    int day = 0, night = 0, fine = 0, rain = 0;
    bool operator==(const WeatherCombat&) const = default;
};

// Everything a match knows about its units: stats and traits per role, what
// each building trains at what price and time, and the mechanic values.
struct Catalog {
    std::array<Stats,role_count> units{};
    std::array<WeatherCombat,role_count> weather{};
    std::vector<RecruitType> recruits;
    Rules rules;

    const Stats& stats(Role role) const { return units[int(role)]; }
    const WeatherCombat& weather_combat(Role role) const { return weather[int(role)]; }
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
        // Humans, and the Hero, who is Human, fight at -1 by night. The temple
        // creatures have no race row.
        for (int i = 0; i <= int(Role::Pegasus); ++i) catalog.weather[i].night = -1;
        catalog.recruits.assign(std::begin(human_recruits),std::end(human_recruits));
        return catalog;
    }
};
