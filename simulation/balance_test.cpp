#include "balance.hpp"
#include "fixture.hpp"
#include <cassert>
#include <fstream>
#include <sstream>

// Tests read the repository's content files and replace single files with
// fixtures, the way the game stages them.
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

static const Entity& named(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return e;
    assert(false);
    std::abort();
}

static std::string refusal(const BalanceFiles& files) {
    try { load_catalog(files); } catch (const std::invalid_argument& e) { return e.what(); }
    return "";
}

static const char* scene = R"({"version":1,"resources":{"gold":1000,"metal":1000,"crystal":1000,"stone":1000},
  "entities":[{"id":1,"type":"unit","tick":1,"x":0,"z":0,"name":"Knight"},
              {"id":2,"type":"stables","tick":1,"x":10,"z":0,"team":1},
              {"id":3,"type":"cathedral","tick":1,"x":-10,"z":0,"team":1}]})";

int main() {
    // A Knight with 500 hits in its Balance file has 500 hits in the match,
    // whether it starts on the map or is trained.
    auto files = content();
    files.units["knight"] = parse_document(text_of("fixtures/knight-500-hits.json"), "knight");
    auto w = load_scene(scene, true, load_catalog(files));
    w.step();
    assert(named(w,1).hp == 500 && named(w,1).stats.max_hp == 500);
    assert(w.recruit(2,Role::Knight));
    for (int i = 0; i < 400; ++i) w.step();
    int trained = 0;
    for (const auto& e : w.snapshot())
        if (e.id > 3 && e.stats.role == Role::Knight) trained = e.stats.max_hp;
    assert(trained == 500);

    // Unknown versions and formats are refused, naming the file.
    auto future = content();
    future.units["knight"]["version"] = 2;
    assert(refusal(future) == "balance/units/knight: unsupported version 2 of warlords-balance-unit, expected 1");
    auto stranger = content();
    stranger.mechanics["conversion"]["format"] = "warlords-unit";
    assert(refusal(stranger).starts_with("mechanics/conversion: unknown format \"warlords-unit\""));
    auto missing = content();
    missing.units.erase("pikeman");
    assert(refusal(missing) == "balance/units/pikeman: missing file");

    // Mechanic parameters reach the match: a Hero converting within 10.5
    // cells, at 2.5 per Command point above 10, and a repair every 1.5 s.
    auto tuned = content();
    for (auto& p : tuned.mechanics["conversion"]["parameters"]) {
        if (p["id"] == "radius") p["default"] = 10.5;
        if (p["id"] == "radius-per-command") p["default"] = 2.5;
    }
    tuned.mechanics["repair"]["parameters"][0]["default"] = 1.5;
    const auto rules = load_catalog(tuned).rules;
    assert(rules.hero_radius == 1050 && rules.radius_per_command == 250 && rules.repair_ticks == 4);
    auto hero = load_scene(R"({"version":1,"entities":[{"id":1,"type":"unit","tick":1,"x":0,"z":0,"name":"Hero"}]})",
                           true, load_catalog(tuned));
    hero.step();
    assert(hero.conversion_radius(1) == 1050);

    // Fractions round half up once, at load: 150.5 hits are 151, a Knight
    // speed of 13.5 counts as 14 (pace 15), a range of 1.01 tiles is 76.
    auto fractions = content();
    fractions.units["knight"]["stats"]["hits"] = 150.5;
    fractions.units["knight"]["stats"]["speed"] = 13.5;
    fractions.units["squire"]["stats"]["range"] = 1.01;
    const auto rounded = load_catalog(fractions);
    assert(rounded.stats(Role::Knight).max_hp == 151 && rounded.stats(Role::Knight).speed == 15);
    assert(rounded.stats(Role::Squire).range100 == 76 && rounded.stats(Role::Squire).missile);

    // Rules and tags carry the unit traits: a Knight without the cavalry tag
    // takes plain damage from Pikemen; a Pikeman's multiplier comes from its rule.
    auto traits = content();
    traits.units["knight"]["tags"] = Json::Value(Json::arrayValue);
    traits.units["pikeman"]["rules"][0]["params"]["multiplier"] = 1.5;
    const auto changed = load_catalog(traits);
    assert(!changed.stats(Role::Knight).cavalry && changed.stats(Role::Mercenary).cavalry);
    assert(changed.stats(Role::Pikeman).vs_cavalry == 150);

    // Footprints come from the building-grid mechanic (T106): a Palace of 3x3
    // cells stands on a cell center, a mine of 1x1 too.
    auto grid = content();
    for (auto& p : grid.mechanics["building-grid"]["parameters"]) {
        if (p["id"] == "palace-size") p["default"] = 3;
        if (p["id"] == "mine-size") p["default"] = 1;
    }
    const auto sized = load_catalog(grid);
    assert(sized.rules.footprint("palace") == 3 && sized.rules.footprint("mine") == 1);
    assert(sized.rules.footprint("tower") == 1 && sized.rules.footprint("barracks") == 2);
    assert(sized.rules.footprint("dragon temple") == 2 && sized.rules.footprint("archery range") == 2);
    auto big = load_scene(R"({"version":1,"entities":[{"id":1,"type":"palace","tick":1,"x":0,"z":0,"team":1}],
        "deposits":[{"kind":"gold","x":10,"z":0,"amount":100}]})", true, sized);
    big.step();
    assert(named(big,1).x100 == 100 && named(big,1).z100 == 100);
    assert(big.deposits()[0].location == (nav::Point{1100,100}));
    auto broken = content();
    for (auto& p : broken.mechanics["building-grid"]["parameters"])
        if (p["id"] == "tower-size") p["default"] = 0;
    assert(refusal(broken) == "mechanics/building-grid tower-size: expected a whole number of cells from 1 to 5");

    // The gate (T114, T118): gate-length cells long and one deep, from
    // building-grid; price and Peasant work from mechanics/gate.
    const auto plain = load_catalog(content()).rules;
    assert(plain.footprint("gate") == 1 && plain.length("gate") == 4);
    assert(plain.length("palace") == plain.footprint("palace"));
    assert((plain.price("gate") == Price{80,0,0,160}) && plain.ticks("gate") == 133);
    auto gate = content();
    for (auto& p : gate.mechanics["building-grid"]["parameters"])
        if (p["id"] == "gate-length") p["default"] = 2;
    for (auto& p : gate.mechanics["gate"]["parameters"]) {
        if (p["id"] == "gold") p["default"] = 15;
        if (p["id"] == "crystal") p["default"] = 5;
        if (p["id"] == "build-seconds") p["default"] = 6;
    }
    const auto gated = load_catalog(gate).rules;
    assert(gated.footprint("gate") == 1 && gated.length("gate") == 2 && gated.ticks("gate") == 16);
    assert((gated.price("gate") == Price{15,0,5,160}));
    auto free_gate = content();
    for (auto& p : free_gate.mechanics["gate"]["parameters"])
        if (p["id"] == "build-seconds") p["default"] = 0;
    assert(refusal(free_gate) == "mechanics/gate: build-seconds must last a tick");
}
