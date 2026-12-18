#pragma once
// Builds the match catalog from the Balance and mechanic files of content/
// (formats in hub/public/editable.js). The host reads and parses the files;
// this loader only checks and converts them. Numbers become fixed point once,
// here: every value is first rounded half up to thousandths, then scaled with
// integer arithmetic, so the same files give the same match on every machine.
#include "catalog.hpp"
#include <json/json.h>
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <map>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

struct BalanceFiles {
    std::map<std::string,Json::Value> units;     // By file id, as in balance/units/<id>.json
    std::map<std::string,Json::Value> mechanics; // By file id, as in mechanics/<id>.json
};

// The Balance file of each role, in Role order.
inline constexpr const char* balance_unit_names[role_count] = {
    "knight","peasant","black-mage","mercenary","red-mage","white-mage","knight-lord",
    "pikeman","squire","catapult","titan-human","human-hero","eagle","pegasus","dragon",
    "archon","daemon","air-elemental","fire-elemental","earth-elemental","water-elemental"};

inline std::vector<std::string> balance_unit_ids() {
    return {std::begin(balance_unit_names),std::end(balance_unit_names)};
}
inline std::vector<std::string> balance_mechanic_ids() {
    return {"conversion","repair","splash-damage","fear-effect","movement-speed","sight","damage-multiplier","weather-modifier",
            "building-grid","slope-speed","high-ground","gate"};
}

inline Json::Value parse_document(const std::string& text, const std::string& name) {
    Json::CharReaderBuilder reader;
    Json::CharReaderBuilder::strictMode(&reader.settings_);
    Json::Value doc;
    std::string error;
    std::istringstream input(text);
    if (!Json::parseFromStream(reader, input, &doc, &error))
        throw std::invalid_argument(name + ": invalid JSON: " + error);
    return doc;
}

namespace balance {

[[noreturn]] inline void fail(const std::string& where, const std::string& message) {
    throw std::invalid_argument(where + ": " + message);
}

// A nonnegative number in thousandths, rounded half up.
inline int64_t thousandths(const Json::Value& value, const std::string& where) {
    if (!value.isNumeric() || value.isBool()) fail(where,"expected a number");
    const double number = value.asDouble();
    if (!std::isfinite(number) || number < 0 || number > 1e9) fail(where,"expected a number from 0 to 1e9");
    return int64_t(std::floor(number*1000 + 0.5));
}
inline int whole(const Json::Value& value, const std::string& where) {
    return int((thousandths(value,where) + 500)/1000);
}
// Reference seconds run at 8 ticks per 3, rounded down as compressed() does.
inline int ticks(const Json::Value& value, const std::string& where) {
    return int(thousandths(value,where)*8/3000);
}
// World units (cells) to hundredths.
inline int hundredths(const Json::Value& value, const std::string& where) {
    return int((thousandths(value,where) + 5)/10);
}

inline void check_format(const Json::Value& doc, const std::string& id, const std::string& where, const char* format) {
    const auto& name = where;
    if (!doc.isObject()) fail(name,"expected an object");
    if (doc["format"] != Json::Value(format))
        fail(name,"unknown format " + Json::writeString(Json::StreamWriterBuilder{},doc["format"]).substr(0,60) +
                  ", expected " + format);
    if ((doc["version"].type() != Json::intValue && doc["version"].type() != Json::uintValue) || doc["version"].asInt64() != 1)
        fail(name,"unsupported version " + Json::writeString(Json::StreamWriterBuilder{},doc["version"]).substr(0,30) +
                  " of " + format + ", expected 1");
    if (doc["id"] != Json::Value(id)) fail(name,"the id field does not match the file name");
}

inline const Json::Value& file(const std::map<std::string,Json::Value>& files, const std::string& id,
                               const char* folder, const char* format) {
    auto found = files.find(id);
    if (found == files.end()) fail(std::string(folder) + "/" + id,"missing file");
    check_format(found->second,id,std::string(folder) + "/" + id,format);
    return found->second;
}

// The default value of a declared mechanic parameter.
inline const Json::Value& parameter(const Json::Value& mechanic, const std::string& id) {
    for (const auto& p : mechanic["parameters"])
        if (p["id"] == Json::Value(id) && p.isMember("default")) return p["default"];
    fail("mechanics/" + mechanic["id"].asString(),"parameter " + id + " needs a default");
}

// Rows of a mechanic table, by table id.
inline const Json::Value& table(const Json::Value& mechanic, const char* id) {
    for (const auto& t : mechanic["tables"])
        if (t["id"] == Json::Value(id) && t["rows"].isArray() && !t["rows"].empty()) return t["rows"];
    fail("mechanics/" + mechanic["id"].asString(),std::string("table ") + id + " is missing or empty");
}

// A rule parameter, else the mechanic's default.
inline const Json::Value& rule_value(const Json::Value& rule, const Json::Value& mechanic, const std::string& id) {
    if (rule["params"].isObject() && rule["params"].isMember(id)) return rule["params"][id];
    return parameter(mechanic,id);
}

} // namespace balance

inline Catalog load_catalog(const BalanceFiles& files) {
    using namespace balance;
    const auto mechanic = [&](const char* id) -> const Json::Value& {
        return file(files.mechanics,id,"mechanics","warlords-mechanic");
    };
    Catalog catalog = Catalog::builtin();
    auto& rules = catalog.rules;

    const auto& conversion = mechanic("conversion");
    const auto at = [](const char* id, const char* name) { return std::string("mechanics/") + id + " " + name; };
    rules.hero_radius = hundredths(parameter(conversion,"radius"),at("conversion","radius"));
    rules.radius_per_command = hundredths(parameter(conversion,"radius-per-command"),at("conversion","radius-per-command"));
    rules.base_command = whole(parameter(conversion,"base-command"),at("conversion","base-command"));
    rules.palace_radius = hundredths(parameter(conversion,"palace-radius"),at("conversion","palace-radius"));
    rules.convert_ticks = ticks(parameter(conversion,"time"),at("conversion","time"));
    rules.palace_convert_ticks = ticks(parameter(conversion,"palace-time"),at("conversion","palace-time"));
    if (rules.convert_ticks < 1 || rules.palace_convert_ticks < 1) fail("mechanics/conversion","times must last a tick");
    rules.repair_ticks = ticks(parameter(mechanic("repair"),"seconds-per-hit"),at("repair","seconds-per-hit"));
    if (rules.repair_ticks < 1) fail("mechanics/repair","seconds-per-hit must last a tick");
    const auto& splash = mechanic("splash-damage");
    rules.splash_radius = hundredths(parameter(splash,"radius"),at("splash-damage","radius"));
    const auto& fear = mechanic("fear-effect");
    rules.terror_ticks = ticks(parameter(fear,"duration"),at("fear-effect","duration"));
    const auto& multiplier = mechanic("damage-multiplier");

    // Day and night last whole minutes of play or fractions of them, at 20 ticks a second.
    const auto& weather = mechanic("weather-modifier");
    const auto minutes = [&](const char* id) {
        return int(thousandths(parameter(weather,id),at("weather-modifier",id))*1200/1000);
    };
    // Footprints in whole cells (T106): "<kind>-size", spaces as hyphens; the
    // common temples share temple-size.
    const auto& grid = mechanic("building-grid");
    const auto cells = [&](const std::string& id) {
        const auto& value = parameter(grid,id);
        const std::string where = "mechanics/building-grid " + id;
        if (!value.isNumeric() || value.isBool() || thousandths(value,where) % 1000) fail(where,"expected a whole number of cells from 1 to 5");
        const int n = whole(value,where);
        if (n < 1 || n > 5) fail(where,"expected a whole number of cells from 1 to 5");
        return n;
    };
    for (const auto& type : human_buildings) {
        // A gate is one cell deep and gate-length cells long (T118).
        if (std::string(type.kind) == "gate") {
            rules.footprints["gate"] = 1;
            rules.lengths["gate"] = cells("gate-length");
            continue;
        }
        std::string id = temple(type.kind) ? "temple" : type.kind;
        std::replace(id.begin(),id.end(),' ','-');
        rules.footprints[type.kind] = cells(id + "-size");
    }
    rules.footprints["mine"] = cells("mine-size");
    // The gate's price and Peasant work (T114); other buildings keep the compiled table.
    const auto& gate = mechanic("gate");
    const auto cost = [&](const char* id) { return whole(parameter(gate,id),at("gate",id)); };
    rules.prices["gate"] = {cost("gold"),cost("metal"),cost("crystal"),cost("stone")};
    rules.build_ticks["gate"] = ticks(parameter(gate,"build-seconds"),at("gate","build-seconds"));
    if (rules.build_ticks["gate"] < 1) fail("mechanics/gate","build-seconds must last a tick");
    // Slopes and high ground (T107), in thousandths.
    const auto& slope = mechanic("slope-speed");
    rules.uphill = int(thousandths(parameter(slope,"uphill"),at("slope-speed","uphill")));
    rules.downhill = int(thousandths(parameter(slope,"downhill"),at("slope-speed","downhill")));
    if (rules.uphill < 1 || rules.downhill < 1 || rules.uphill > 10000 || rules.downhill > 10000)
        fail("mechanics/slope-speed","speeds must be above 0 and at most 10");
    const auto& high = mechanic("high-ground");
    rules.high_ground = int(thousandths(parameter(high,"multiplier"),at("high-ground","multiplier")));
    if (rules.high_ground > 10000) fail("mechanics/high-ground","multiplier must be at most 10");
    if (!parameter(high,"ranged-only").isBool()) fail("mechanics/high-ground","ranged-only must be true or false");
    rules.high_ground_ranged_only = parameter(high,"ranged-only").asBool();
    rules.day_ticks = minutes("day-minutes");
    rules.night_ticks = minutes("night-minutes");
    if (rules.day_ticks + rules.night_ticks < 1) fail("mechanics/weather-modifier","day and night together must last a tick");
    // Race rows by name, lower case with hyphens: "High Elf" is high-elf. A
    // race id may be the plural: "humans" reads the Human row. Races without a
    // row (common, neutral) have no modifier.
    const auto slug = [](const std::string& name) {
        std::string id;
        for (char c : name) id += c == ' ' ? '-' : char(std::tolower(static_cast<unsigned char>(c)));
        return id;
    };
    std::map<std::string,WeatherCombat> by_race;
    {
        const auto& rows = table(weather,"combat-by-race");
        Json::Value columns;
        for (const auto& t : weather["tables"]) if (t["id"] == "combat-by-race") columns = t["columns"];
        std::map<std::string,int> column;
        for (Json::ArrayIndex i = 0; i < columns.size(); ++i) column[columns[i].asString()] = int(i);
        for (const char* name : {"Race","Day","Night","Fine","Rain"})
            if (!column.contains(name)) fail("mechanics/weather-modifier",std::string("combat-by-race needs a ") + name + " column");
        for (const auto& row : rows) {
            if (!row.isArray() || row.size() != columns.size() || !row[column["Race"]].isString())
                fail("mechanics/weather-modifier","combat-by-race rows need a race and four modifiers");
            const auto value = [&](const char* name) {
                const auto& cell = row[column[name]];
                if (!cell.isInt()) fail("mechanics/weather-modifier",std::string("combat-by-race ") + name + " must be a whole number");
                return cell.asInt();
            };
            by_race[slug(row[column["Race"]].asString())] = {value("Day"),value("Night"),value("Fine"),value("Rain")};
        }
    }
    const auto race_row = [&](const std::string& name) {
        const auto race = slug(name);
        if (by_race.contains(race)) return by_race.at(race);
        if (race.ends_with('s') && by_race.contains(race.substr(0,race.size()-1))) return by_race.at(race.substr(0,race.size()-1));
        return WeatherCombat{};
    };
    if (!parameter(weather,"hero-race").isString()) fail("mechanics/weather-modifier","hero-race must name a race");

    // Speed on the reference scale to hundredths of a unit per tick: the row
    // with the highest speed not above the unit's.
    std::vector<std::pair<int,int>> paces;
    for (const auto& row : table(mechanic("movement-speed"),"pace")) {
        if (!row.isArray() || row.size() != 2) fail("mechanics/movement-speed","pace rows need two values");
        paces.emplace_back(whole(row[0],"mechanics/movement-speed pace"),whole(row[1],"mechanics/movement-speed pace"));
        if (paces.back().second < 1 || (paces.size() > 1 && paces.back().first <= paces[paces.size()-2].first))
            fail("mechanics/movement-speed","pace rows need rising speeds and a pace of at least 1");
    }
    std::map<std::string,int> sight;
    for (const auto& row : table(mechanic("sight"),"view-range")) {
        if (!row.isArray() || row.size() != 2 || !row[0].isString()) fail("mechanics/sight","view-range rows need a view and a distance");
        sight[row[0].asString()] = hundredths(row[1],"mechanics/sight view-range");
    }
    const std::map<std::string,DamageType> types{{"piercing",DamageType::Piercing},{"crushing",DamageType::Crushing},
        {"slashing",DamageType::Slashing},{"fire",DamageType::Fire},{"magic",DamageType::Magic}};
    for (int i = 0; i < role_count; ++i) {
        const Role role = Role(i);
        const std::string id = balance_unit_names[i], where = "balance/units/" + id;
        const auto& doc = file(files.units,id,"balance/units","warlords-balance-unit");
        const auto& stats = doc["stats"];
        if (!stats.isObject()) fail(where,"expected stats");
        const auto field = [&](const Json::Value& parent, const char* key, const std::string& prefix) {
            if (!parent.isMember(key)) fail(where,prefix + key + " is required");
            return whole(parent[key],where + " " + prefix + key);
        };
        Stats s{};
        s.role = role;
        s.max_hp = field(stats,"hits","stats.");
        if (s.max_hp < 1) fail(where,"stats.hits must be at least 1");
        s.damage = field(stats,"damage","stats.");
        s.combat = field(stats,"combat","stats.");
        if (s.combat < 1) fail(where,"stats.combat must be at least 1");
        const int speed = field(stats,"speed","stats.");
        s.speed = paces.front().second;
        for (auto [rank,pace] : paces) if (rank <= speed) s.speed = pace;
        // Range is counted in missile tiles of 75 hundredths; none is melee.
        const int64_t range = stats.isMember("range") ? thousandths(stats["range"],where + " stats.range") : 0;
        s.missile = range > 0;
        s.range100 = s.missile ? int((range*75 + 500)/1000) : 210;
        const std::string view = stats.isMember("view") ? stats["view"].asString() : "average";
        if (!sight.contains(view)) fail(where,"no sight distance for view " + view);
        s.sight100 = sight.at(view);
        if (!doc["damageType"].isString() || !types.contains(doc["damageType"].asString()))
            fail(where,"unknown damageType");
        s.type = types.at(doc["damageType"].asString());
        const auto& armor = doc["armor"];
        const auto guard = [&](const char* key) { return armor.isMember(key) ? field(armor,key,"armor.") : 0; };
        s.piercing = guard("piercing");
        s.crushing = guard("crushing");
        s.slashing = guard("slashing");
        s.fire = guard("fire");
        s.magic = guard("magic");
        for (const auto& tag : doc["tags"]) {
            if (tag == "flier") s.flier = true;
            if (tag == "cavalry") s.cavalry = true;
        }
        std::optional<bool> air;
        for (const auto& rule : doc["rules"]) {
            const std::string name = rule["mechanic"].asString();
            if (name == "splash-damage") s.splash = true;
            if (name == "ignore-armor") s.type = DamageType::Pure;
            if (name == "fear-effect") s.terror = rule_value(rule,fear,"effect") == "terror";
            if (name == "damage-multiplier" && rule["params"]["vs-tag"] == "cavalry")
                s.vs_cavalry = int((thousandths(rule_value(rule,multiplier,"multiplier"),where + " damage-multiplier")+5)/10);
            if (name == "allowed-targets" && rule["params"].isMember("air")) {
                if (!rule["params"]["air"].isBool()) fail(where,"allowed-targets air must be true or false");
                air = rule["params"]["air"].asBool();
            }
        }
        s.air_attack = air.value_or(s.flier || s.missile);
        if (role == Role::Hero) s.command = rules.base_command;
        // The Hero file is shared by every race; the prototype Hero is the hero-race.
        catalog.weather[i] = race_row(role == Role::Hero ? parameter(weather,"hero-race").asString()
                                                          : doc["race"].asString());
        catalog.units[i] = s;

        // Training price and time, for the roles a building trains.
        for (auto& type : catalog.recruits) {
            if (type.role != role) continue;
            const auto& cost = doc["cost"];
            const auto pay = [&](const char* key) { return cost.isMember(key) ? field(cost,key,"cost.") : 0; };
            type.price = {pay("gold"),pay("metal"),pay("crystal"),pay("stone")};
            if (!stats.isMember("buildTime")) fail(where,"stats.buildTime is required for a trained unit");
            type.ticks = ticks(stats["buildTime"],where + " stats.buildTime");
            if (type.ticks < 1) fail(where,"stats.buildTime must last a tick");
        }
    }
    return catalog;
}
