#pragma once
#include "world.hpp"
#include <json/json.h>
#include <sstream>
#include <set>
#include <stdexcept>

inline World load_scene(const std::string& text) {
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
        if (row["type"] != "unit" && row["type"] != "building")
            throw std::invalid_argument("Unknown type for id " + std::to_string(id));
        Stats stats;
        if (row["type"] == "unit") {
            auto stat = [&](const char* key, int fallback, int minimum = 1) {
                if (!row.isMember(key)) return fallback;
                if (row[key].type() != Json::intValue || !row[key].isInt() || row[key].asInt() < minimum)
                    throw std::invalid_argument(std::string("Invalid unit ") + key);
                return row[key].asInt();
            };
            stats.team = stat("team",stats.team);
            stats.max_hp = stat("hp",stats.max_hp);
            stats.damage = stat("damage",stats.damage);
            stats.period = stat("period",stats.period);
            stats.range100 = stat("range100",stats.range100,110);
        }
        world.schedule(tick, {id, row["type"].asString(), row["x"].asInt(), row["z"].asInt(),stats});
    }
    return world;
}
