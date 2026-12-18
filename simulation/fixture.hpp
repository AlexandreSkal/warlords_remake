#pragma once
#include "world.hpp"
#include <json/json.h>
#include <sstream>
#include <map>
#include <set>
#include <stdexcept>

// The catalog holds the unit and mechanic values of the match, normally read
// from the Balance files (balance.hpp). Without one the built-in values apply.
inline World load_scene(const std::string& text, bool play_match = true,
                        const Catalog& catalog = Catalog::builtin()) {
    Json::CharReaderBuilder reader;
    Json::Value doc;
    std::string error;
    std::istringstream input(text);
    Json::CharReaderBuilder::strictMode(&reader.settings_);
    if (!Json::parseFromStream(reader, input, &doc, &error))
        throw std::invalid_argument("Invalid JSON: " + error);
    if (!doc.isObject() || doc["version"] != Json::Value(1))
        throw std::invalid_argument("Expected version 1");
    if (!doc["entities"].isArray())
        throw std::invalid_argument("Expected entities array");

    World world;
    world.use(catalog);
    if (play_match && doc.isMember("enemy_attack_tick")) {
        auto& tick = doc["enemy_attack_tick"];
        if (tick.type() != Json::intValue || !tick.isInt() || tick.asInt() < 1)
            throw std::invalid_argument("Expected positive enemy_attack_tick");
        world.start_match(tick.asInt());
    }
    if (play_match && doc.isMember("fog")) {
        if (!doc["fog"].isBool()) throw std::invalid_argument("Expected boolean fog");
        if (doc["fog"].asBool()) world.enable_fog();
    }
    const std::set<std::string> kinds{"gold","stone","metal","crystal"};
    auto stock = [&](const char* field, int team) {
        if (!doc.isMember(field)) return;
        const auto& resources = doc[field];
        if (!resources.isObject()) throw std::invalid_argument(std::string("Expected object ")+field);
        for (const auto& kind : resources.getMemberNames()) {
            auto& count = resources[kind];
            if (!kinds.contains(kind) || count.type() != Json::intValue || !count.isInt() || count.asInt()<0)
                throw std::invalid_argument("Invalid resource " + kind);
            world.credit(kind,count.asInt(),team);
        }
    };
    stock("resources",1);
    stock("enemy_resources",2);
    if (doc.isMember("deposits")) {
        if (!doc["deposits"].isArray()) throw std::invalid_argument("Expected deposits array");
        for (const auto& d : doc["deposits"]) {
            if (!d.isObject() || !d["kind"].isString() || !kinds.contains(d["kind"].asString()))
                throw std::invalid_argument("Invalid deposit kind");
            for (auto field : {"amount","x","z"})
                if (d[field].type() != Json::intValue || !d[field].isInt())
                    throw std::invalid_argument("Expected integer deposit field");
            int x = d["x"].asInt(), z = d["z"].asInt(), amount = d["amount"].asInt();
            if (!nav::inside({100*x,100*z}) || amount <= 0)
                throw std::invalid_argument("Invalid deposit coordinates or amount");
            auto choice = [&](const char* key, int fallback, int low, int high) {
                if (!d.isMember(key)) return fallback;
                if (d[key].type() != Json::intValue || !d[key].isInt() || d[key].asInt() < low || d[key].asInt() > high)
                    throw std::invalid_argument(std::string("Invalid deposit ") + key);
                return d[key].asInt();
            };
            world.add_deposit(d["kind"].asString(),{100*x,100*z},amount,choice("level",1,1,3),choice("team",0,0,2));
        }
    }
    if (doc.isMember("trees100")) {
        if (!doc["trees100"].isArray()) throw std::invalid_argument("Expected tree array");
        for (const auto& tree : doc["trees100"]) {
            if (!tree.isArray() || tree.size() != 2 || !tree[0].isInt() || !tree[1].isInt())
                throw std::invalid_argument("Expected tree coordinate pair");
            nav::Point point{tree[0].asInt(),tree[1].asInt()};
            if (!nav::inside(point)) throw std::invalid_argument("Invalid tree location");
            world.add_tree(point);
        }
    }
    // Heights (T107): rectangles of cells raised in order, then ramps, all in
    // world units with even edges.
    if (doc.isMember("ground") || doc.isMember("ramps")) {
        nav::Elevation land;
        const auto box = [](const Json::Value& area, const char* what) {
            if (!area.isObject()) throw std::invalid_argument(std::string("Expected ") + what + " objects");
            for (auto field : {"x0","z0","x1","z1","level"})
                if (area[field].type() != Json::intValue || !area[field].isInt())
                    throw std::invalid_argument(std::string("Expected integer ") + what + " " + field);
            return nav::Box{100*area["x0"].asInt(),100*area["z0"].asInt(),100*area["x1"].asInt(),100*area["z1"].asInt()};
        };
        for (const char* key : {"ground","ramps"})
            if (doc.isMember(key) && !doc[key].isArray()) throw std::invalid_argument(std::string("Expected ") + key + " array");
        for (const auto& area : doc["ground"]) land.raise(box(area,"ground"),area["level"].asInt());
        const std::map<std::string,nav::Ramp::Up> ups{{"+x",nav::Ramp::plus_x},{"-x",nav::Ramp::minus_x},
                                                      {"+z",nav::Ramp::plus_z},{"-z",nav::Ramp::minus_z}};
        for (const auto& ramp : doc["ramps"]) {
            const auto area = box(ramp,"ramp");
            if (!ramp["up"].isString() || !ups.contains(ramp["up"].asString()))
                throw std::invalid_argument("Expected ramp up +x, -x, +z or -z");
            land.add_ramp({area,ramp["level"].asInt(),ups.at(ramp["up"].asString())});
        }
        world.set_ground(std::move(land));
    }
    // Free ground kept for the Common temples (T094).
    std::vector<std::pair<std::string,nav::Point>> shrines;
    if (doc.isMember("temple_sites")) {
        if (!doc["temple_sites"].isArray()) throw std::invalid_argument("Expected temple_sites array");
        for (const auto& site : doc["temple_sites"]) {
            if (!site.isObject() || !site["x"].isInt() || !site["z"].isInt())
                throw std::invalid_argument("Expected temple site coordinates");
            nav::Point point{100*site["x"].asInt(),100*site["z"].asInt()};
            if (!nav::inside(point)) throw std::invalid_argument("Invalid temple site");
            world.add_temple_site(point);
            // A site may name the neutral temple standing on it (T094).
            if (site.isMember("kind")) {
                if (!site["kind"].isString() || !temple(site["kind"].asString()) || !building_type(site["kind"].asString()))
                    throw std::invalid_argument("Unknown temple kind");
                shrines.emplace_back(site["kind"].asString(),point);
            }
        }
    }
    std::set<int> ids;
    for (const auto& row : doc["entities"]) {
        if (!row.isObject()) throw std::invalid_argument("Expected entity object");
        for (auto field : {"id", "tick", "x", "z"}) {
            if (row[field].type() != Json::intValue || !row[field].isInt())
                throw std::invalid_argument(std::string("Expected integer ") + field);
        }
        int id = row["id"].asInt();
        int tick = row["tick"].asInt();
        if (id <= 0 || tick <= 0) throw std::invalid_argument("Expected positive id and tick");
        if (!ids.insert(id).second) throw std::invalid_argument("duplicate id " + std::to_string(id));
        if (!row["type"].isString() || (row["type"] != "unit" && row["type"] != "building" &&
                                         !building_type(row["type"].asString())))
            throw std::invalid_argument("Unknown type for id " + std::to_string(id));
        Stats stats;
        // Any Human building may be placed finished; it needs a side. Temples
        // may also be neutral.
        if (building_type(row["type"].asString())) {
            const bool neutral = temple(row["type"].asString()) && row["team"] == 0;
            if (!row["team"].isInt() || (row["team"] != 1 && row["team"] != 2 && !neutral))
                throw std::invalid_argument("Expected Palace team");
            stats.team = row["team"].asInt();
        }
        if (row["type"] == "unit") {
            auto stat = [&](const char* key, int fallback, int minimum = 1) {
                if (!row.isMember(key)) return fallback;
                if (row[key].type() != Json::intValue || !row[key].isInt() || row[key].asInt() < minimum)
                    throw std::invalid_argument(std::string("Invalid unit ") + key);
                return row[key].asInt();
            };
            const auto name = row.get("name","Knight");
            int index = 0;
            while (index <= role_count-1 && name != role_name(Role(index))) ++index;
            if (index > role_count-1) throw std::invalid_argument("Unknown Human unit name");
            stats.role = Role(index);
            stats = catalog.stats(stats.role);
            stats.team = stat("team",stats.team);
            stats.max_hp = stat("hp",stats.max_hp);
            stats.damage = stat("damage",stats.damage);
            stats.period = stat("period",stats.period);
            stats.range100 = stat("range100",stats.range100,130);
        }
        world.schedule(tick, {id, row["type"].asString(), row["x"].asInt(), row["z"].asInt(),stats});
    }
    for (const auto& [kind,point] : shrines) world.add_temple(kind,point);
    return world;
}
