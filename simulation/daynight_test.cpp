#include "balance.hpp"
#include "fixture.hpp"
#include <cassert>
#include <fstream>
#include <sstream>

// Day and night from the weather-modifier mechanic: the cycle lengths and the
// Combat each race gains or loses by day and by night.
static std::string text_of(const std::string& path) {
    std::ifstream file(path);
    assert(file);
    std::ostringstream data;
    data << file.rdbuf();
    return data.str();
}

static BalanceFiles content() {
    BalanceFiles files;
    for (const auto& id : balance_unit_ids())
        files.units[id] = parse_document(text_of("../content/balance/units/" + id + ".json"), id);
    for (const auto& id : balance_mechanic_ids())
        files.mechanics[id] = parse_document(text_of("../content/mechanics/" + id + ".json"), id);
    return files;
}

static void set_parameter(BalanceFiles& files, const char* id, const Json::Value& value) {
    for (auto& p : files.mechanics["weather-modifier"]["parameters"])
        if (p["id"] == id) { p["default"] = value; return; }
    assert(false);
}

static void step_to(World& w, uint64_t tick) {
    while (w.tick() < tick) w.step();
}

static const char* duel = R"({"version":1,"entities":[
  {"id":1,"type":"unit","tick":1,"x":0,"z":0,"name":"Knight","team":1},
  {"id":2,"type":"unit","tick":1,"x":2,"z":0,"name":"Knight","team":2},
  {"id":3,"type":"unit","tick":1,"x":-20,"z":0,"name":"Hero","team":1},
  {"id":4,"type":"unit","tick":1,"x":-20,"z":10,"name":"Archon","team":1}]})";

int main() {
    // The owner's defaults: 8 minutes of day, then 4 of night, at 20 ticks a second.
    const auto rules = load_catalog(content()).rules;
    assert(rules.day_ticks == 9600 && rules.night_ticks == 4800);
    // The built-in values of standalone tests match the files.
    assert(load_catalog(content()).weather == Catalog::builtin().weather);

    // The cycle switches at the configured times: 3 s of day and 1.5 s of night.
    auto quick = content();
    set_parameter(quick, "day-minutes", 0.05);
    set_parameter(quick, "night-minutes", 0.025);
    auto w = load_scene(duel, false, load_catalog(quick));
    assert(!w.night());
    step_to(w, 59);
    assert(!w.night() && w.daylight_change() == 1);
    step_to(w, 60);
    assert(w.night() && w.daylight_change() == 30);
    step_to(w, 89);
    assert(w.night());
    step_to(w, 90);
    assert(!w.night());
    step_to(w, 150);
    assert(w.night());

    // An Orc has +2 Combat at night and none by day. Humans lose 1 at night,
    // the Hero too (hero-race Human); a temple creature has no race row.
    auto orcs = quick;
    orcs.units["knight"]["race"] = "orcs";
    auto o = load_scene(duel, false, load_catalog(orcs));
    o.step();
    const int knight = load_catalog(orcs).stats(Role::Knight).combat;
    const int hero = load_catalog(orcs).stats(Role::Hero).combat;
    const int archon = load_catalog(orcs).stats(Role::Archon).combat;
    assert(!o.night() && o.combat(1) == knight && o.combat(3) == hero && o.combat(4) == archon);
    step_to(o, 60);
    assert(o.night() && o.combat(1) == knight + 2 && o.combat(3) == hero - 1 && o.combat(4) == archon);
    auto humans = load_scene(duel, false, load_catalog(quick));
    step_to(humans, 60);
    assert(humans.combat(1) == knight - 1);

    // The modifier reaches hit resolution: an Orc Knight deals more damage to
    // a Human Pikeman in a night fight (+3 Combat apart) than by day, with the
    // same rolls.
    const auto fight = [](bool at_night) {
        auto files = content();
        files.units["knight"]["race"] = "orcs";
        files.units["pikeman"]["stats"]["hits"] = 100000;
        set_parameter(files, at_night ? "day-minutes" : "night-minutes", 0.05);
        set_parameter(files, at_night ? "night-minutes" : "day-minutes", 30);
        auto f = load_scene(R"({"version":1,"entities":[
          {"id":1,"type":"unit","tick":1,"x":0,"z":0,"name":"Knight","team":1},
          {"id":2,"type":"unit","tick":1,"x":2,"z":0,"name":"Pikeman","team":2}]})", false, load_catalog(files));
        step_to(f, 61);
        assert(f.night() == at_night);
        assert(f.attack(1, 2));
        step_to(f, 461);
        for (const auto& e : f.snapshot()) if (e.id == 2) return int64_t(100000 - e.hp);
        assert(false);
        return int64_t(0);
    };
    const auto night_damage = fight(true), day_damage = fight(false);
    assert(day_damage > 0 && night_damage > day_damage);
}
