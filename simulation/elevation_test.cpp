#include "balance.hpp"
#include "fixture.hpp"
#include <cassert>
#include <fstream>
#include <iostream>
#include <sstream>

// Owner, T107: every cell is low, middle or high ground, joined by ramps.
// Units walk uphill at x0.8 and downhill at x1.2; a ranged attack from a
// higher cell deals x1.2 to a lower target. Elsewhere a change of height is a
// cliff that only fliers cross.

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

// Ticks a unit takes to walk to the point, or -1.
static int walk(World& w, int id, nav::Point to) {
    assert(w.move_to(id,to.x,to.z));
    for (int ticks=1; ticks<2000; ++ticks) {
        w.step();
        if (look(w,id)->x100 == to.x && look(w,id)->z100 == to.z) return ticks;
    }
    return -1;
}

// A ramp ten cells long, x 0 to 2000, two cells wide (z 0 to 400), rising
// from low ground to the middle plateau east of it.
static nav::Elevation long_ramp() {
    nav::Elevation ground;
    ground.raise({2000,-2000,4000,2000},1);
    ground.add_ramp({{0,0,2000,400},0,nav::Ramp::plus_x});
    return ground;
}

// An untyped unit walks 15 hundredths a tick: 1200 take 80 ticks on the
// flat, 100 uphill (12 a tick) and 67 downhill (18 a tick).
static void slope_speed() {
    World w;
    w.set_ground(long_ramp());
    w.schedule(1,{1,"unit",2,2});
    w.schedule(1,{2,"unit",-10,-10});
    w.step();
    assert(walk(w,1,{1400,200}) == 100);
    assert(walk(w,1,{200,200}) == 67);
    // Across the ramp the height does not change.
    assert(walk(w,1,{200,100}) == 7);
    assert(walk(w,2,{200,-1000}) == 80);
}

// A middle plateau, x 1000 to 3000 and z -1000 to 1000. Without a ramp no
// walker gets on it; fliers do. With one on the west side, a walker climbs it
// and never crosses a cliff: from tick to tick its cell changes by at most
// half a level.
static void cliffs_and_ramps() {
    nav::Elevation ground;
    ground.raise({1000,-1000,3000,1000},1);
    World w;
    w.set_ground(ground);
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",0,4,human_stats(Role::Eagle)});
    w.step();
    assert(!w.move_to(1,2000,0));
    assert(walk(w,2,{2000,0}) > 0);

    ground.add_ramp({{600,-200,1000,200},0,nav::Ramp::plus_x});
    World v;
    v.set_ground(ground);
    v.schedule(1,{1,"unit",0,8});
    v.step();
    assert(v.move_to(1,2000,800));
    bool ramp = false;
    int before = 0;
    for (int tick=0; tick<1000 && look(v,1)->x100 != 2000; ++tick) {
        v.step();
        const nav::Point p{int(look(v,1)->x100),int(look(v,1)->z100)};
        const int now = ground.ground(p);
        assert(std::abs(now-before) <= 1);
        ramp |= now == 1;
        before = now;
    }
    assert(ramp && look(v,1)->x100 == 2000 && look(v,1)->z100 == 800 && before == 2);
}

// Hits the target takes from the first blow of the attacker, both untyped
// (fixed damage 30), with the attacker at a and the target at b, beside a
// middle plateau at x 1000 to 3000.
static int first_blow(nav::Point a, nav::Point b, bool missile) { // Whole units
    nav::Elevation ground;
    ground.raise({1000,-1000,3000,1000},1);
    World w;
    w.set_ground(ground);
    Stats shooter{1,100,30,20,missile ? 600 : 210};
    shooter.missile = missile;
    w.schedule(1,{1,"unit",a.x/100,a.z/100,shooter});
    w.schedule(1,{2,"unit",b.x/100,b.z/100,Stats{2,100,30,20,210}});
    w.step();
    assert(w.attack(1,2));
    w.step();
    return 100-look(w,2)->hp;
}

// A ranged blow from the plateau down to low ground deals x1.2; on the
// level, from below and in melee it deals the same 30.
static void high_ground() {
    assert(first_blow({1200,0},{700,0},true) == 36);
    assert(first_blow({700,0},{1200,0},true) == 30);
    assert(first_blow({700,0},{300,0},true) == 30);
    assert(first_blow({1100,0},{900,0},false) == 30);
}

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

static void set_parameter(BalanceFiles& files, const char* mechanic, const char* id, const Json::Value& value) {
    for (auto& p : files.mechanics[mechanic]["parameters"])
        if (p["id"] == id) { p["default"] = value; return; }
    assert(false);
}

// The multipliers come from the slope-speed and high-ground mechanics.
static void values_from_files() {
    const auto rules = load_catalog(content()).rules;
    assert(rules.uphill == 800 && rules.downhill == 1200 && rules.high_ground == 1200 && rules.high_ground_ranged_only);
    assert(rules == Catalog::builtin().rules);
    auto files = content();
    set_parameter(files,"slope-speed","uphill",0.5);
    set_parameter(files,"slope-speed","downhill",1.5);
    set_parameter(files,"high-ground","multiplier",2);
    set_parameter(files,"high-ground","ranged-only",false);
    const auto changed = load_catalog(files).rules;
    assert(changed.uphill == 500 && changed.downhill == 1500 && changed.high_ground == 2000 && !changed.high_ground_ranged_only);
    set_parameter(files,"high-ground","ranged-only",1);
    bool refused = false;
    try { load_catalog(files); } catch (const std::invalid_argument&) { refused = true; }
    assert(refused);
}

// The scene raises rectangles of cells, in world units with even edges, and
// lays ramps; bad ones are refused.
static void scene_ground() {
    const std::string scene = R"({"version":1,
      "ground":[{"x0":10,"z0":-10,"x1":30,"z1":10,"level":1},{"x0":16,"z0":-4,"x1":24,"z1":4,"level":2}],
      "ramps":[{"x0":6,"z0":-2,"x1":10,"z1":2,"level":0,"up":"+x"},{"x0":16,"z0":4,"x1":20,"z1":8,"level":1,"up":"-z"}],
      "entities":[{"id":1,"type":"unit","tick":1,"x":0,"z":0,"name":"Peasant"}]})";
    auto w = load_scene(scene,false);
    const auto& g = w.ground();
    assert(g.ground({0,0}) == 0 && g.ground({800,0}) == 1 && g.ground({1200,0}) == 2 && g.ground({2000,0}) == 4);
    assert(g.ground({1800,500}) == 3 && g.height({1800,800}) == 1000 && g.height({1800,400}) == 2000);
    assert(g.height({700,0}) == 250);
    const auto reject = [&](const std::string& field) {
        std::string bad = scene;
        bad.replace(bad.find("\"entities\""),0,field + ",");
        try { load_scene(bad,false); } catch (const std::invalid_argument&) { return; }
        assert(false);
    };
    reject(R"("ground":[{"x0":11,"z0":0,"x1":20,"z1":10,"level":1}])");
    reject(R"("ground":[{"x0":10,"z0":0,"x1":20,"z1":10,"level":3}])");
    reject(R"("ground":{})");
    reject(R"("ramps":[{"x0":6,"z0":-2,"x1":10,"z1":2,"level":2,"up":"+x"}])");
    reject(R"("ramps":[{"x0":6,"z0":-2,"x1":10,"z1":2,"level":0,"up":"up"}])");
}

// A building stands on level ground: all its cells at one level, none on a ramp.
static void buildings_on_level_ground() {
    nav::Elevation ground;
    ground.raise({1000,-1000,3000,1000},1);
    ground.add_ramp({{600,-200,1000,200},0,nav::Ramp::plus_x});
    World w;
    w.set_ground(ground);
    w.schedule(1,{1,"unit",-20,-6,human_stats(Role::Peasant)});
    w.credit("gold",5000);
    w.credit("stone",5000);
    w.step();
    assert(w.can_build(1,"palace",-400,-600) && w.can_build(1,"palace",2000,600));
    assert(!w.can_build(1,"palace",1000,600));   // Across the cliff
    assert(!w.can_build(1,"tower",700,100));    // On the ramp
    assert(w.can_build(1,"tower",1100,100));
}

// A group sent near the edge of a plateau lines up on the plateau, not at
// the foot of its cliff; so does a group of more than ten.
static void groups_stay_on_the_level() {
    nav::Elevation ground;
    ground.raise({1000,-1000,3000,1000},1);
    ground.add_ramp({{600,-200,1000,200},0,nav::Ramp::plus_x});
    for (int size : {6,12}) {
        World w;
        w.set_ground(ground);
        std::vector<int> ids;
        for (int i=0; i<size; ++i) {
            ids.push_back(1+i);
            w.schedule(1,{1+i,"unit",-8-2*(i/6),-5+2*(i%6)});
        }
        w.step();
        assert(w.move_group(ids,2000,900));
        for (int tick=0; tick<3000; ++tick) w.step();
        for (int id : ids) assert(w.ground().ground({int(look(w,id)->x100),int(look(w,id)->z100)}) == 2);
    }
}

// The prototype map has middle and high ground, and a walker reaches the top
// of every hill from either start.
static void prototype_hills() {
    const auto text = text_of("../content/prototype/scene.json");
    auto w = load_scene(text,false);
    const auto doc = parse_document(text,"scene");
    assert(doc["ground"].size() >= 6 && doc["ramps"].size() >= 6);
    w.step();
    for (const auto& hill : doc["ground"]) {
        const nav::Point top{100*hill["x0"].asInt()+100,100*hill["z0"].asInt()+100}; // Its first cell
        assert(w.ground().ground(top) == 2*hill["level"].asInt());
        for (int id : {1,5}) assert(w.move_to(id,top.x,top.z));
    }
}

int main() {
    prototype_hills();
    groups_stay_on_the_level();
    values_from_files();
    scene_ground();
    buildings_on_level_ground();
    slope_speed();
    cliffs_and_ramps();
    high_ground();
    std::cerr << "Elevation passed\n";
}
