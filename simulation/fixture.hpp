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
        world.schedule(tick, {id, row["type"].asString(), row["x"].asInt(), row["z"].asInt()});
    }
    return world;
}
