#include "world.hpp"
#include <cassert>
#include <iostream>

// Owner, T114 and T118: a gate in a wall lets its owner's units through and
// keeps the enemy out. It is 4 cells long and 1 deep, like Age of Empires,
// and turns with its wall. Enemies can attack it; a destroyed gate leaves a
// gap. A locked gate is shut to everyone.

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

static Stats enemy(Role role = Role::Knight) {
    auto s = human_stats(role);
    s.team = 2;
    return s;
}

// Trees in every cell of the row z in [0,200] except the cells whose
// centers are in open.
static void tree_row(World& w, std::initializer_list<int> open) {
    for (int x=nav::west+100; x<nav::east; x+=nav::cell)
        if (std::find(open.begin(),open.end(),x) == open.end()) w.add_tree({x,100});
}

// The row with a finished gate (id 50) of team 1 across x in [-400,400]:
// four cells, the only way across.
static void gated_row(World& w) {
    tree_row(w,{-300,-100,100,300});
    w.schedule(1,{50,"gate",0,1});
}

// Walks until the unit is past the row or the time runs out.
static bool crosses(World& w, int id, int ticks = 400) {
    for (int t=0; t<ticks; ++t) {
        w.step();
        if (look(w,id) && look(w,id)->z100 > 600) return true;
    }
    return false;
}

// Ticks until four Knights abreast are all past the row, or 0.
static int group_crossing(World& w) {
    std::vector<int> ids;
    for (int i=0; i<4; ++i) {
        ids.push_back(10+i);
        w.schedule(1,{10+i,"unit",-3+2*i,-8,human_stats(Role::Knight)});
    }
    w.step();
    assert(w.move_group(ids,0,1200));
    for (int t=1; t<1500; ++t) {
        w.step();
        if (std::all_of(ids.begin(),ids.end(),[&](int id) { return look(w,id)->z100 > 600; })) return t;
    }
    return 0;
}

static void own_pass_enemies_do_not() {
    World w;
    gated_row(w);
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Knight)});
    w.schedule(1,{2,"unit",3,-6,enemy()});
    w.step();
    assert(w.sites().contains(50) && !w.sites().at(50).construction);
    // The enemy finds no way across: the gate is a wall to it, all four cells.
    for (int x : {-300,-100,100,300}) assert(!w.move_to(2,x,800));
    assert(w.move_to(1,300,800));
    assert(crosses(w,1));
    assert(look(w,2)->z100 < 0);
    // Four of the owner cross side by side, faster than through one cell.
    World wide;
    gated_row(wide);
    World narrow;
    tree_row(narrow,{100});
    const int through_gate = group_crossing(wide), through_cell = group_crossing(narrow);
    assert(through_gate && through_cell);
    assert(through_gate < through_cell);
}

// A gate under construction blocks its owner too.
static void unfinished_gate_blocks() {
    World w;
    tree_row(w,{-300,-100,100,300});
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",3,-6,human_stats(Role::Knight)});
    w.credit("gold",1000);
    w.credit("stone",1000);
    w.step();
    assert(w.build(1,"gate",0,100));
    const int gate = int(w.sites().rbegin()->first);
    assert(look(w,gate)->type == "gate" && w.sites().at(gate).construction);
    assert(look(w,gate)->x100 == 0 && look(w,gate)->z100 == 100);
    assert(!w.move_to(2,100,800));
    for (int t=0; t<400 && w.sites().at(gate).construction; ++t) w.step();
    assert(!w.sites().at(gate).construction);
    assert(w.move_to(2,-300,800) && crosses(w,2));
}

// Lock (owner's order): shut to everyone, own units too. A unit standing in
// the gate is not shut in: the gate closes once it has left.
static void lock_shuts_everyone() {
    World w;
    gated_row(w);
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Knight)});
    w.schedule(1,{2,"unit",3,-6,enemy()});
    w.step();
    assert(!w.lock_gate(2,true,2) && !w.lock_gate(50,true,2)); // Not a gate; not theirs
    assert(w.lock_gate(50,true));
    assert(w.gate_state(50) == "locked");
    assert(!w.move_to(1,100,800));
    assert(w.lock_gate(50,false));
    assert(w.gate_state(50) == "closed");
    assert(w.move_to(1,100,800));
    // Lock it while the Knight is inside: it walks on and out.
    bool inside = false;
    for (int t=0; t<200 && !inside; ++t) {
        w.step();
        inside = look(w,1)->z100 > 0 && look(w,1)->z100 < 200;
    }
    assert(inside && w.gate_state(50) == "open");
    assert(w.lock_gate(50,true));
    assert(crosses(w,1));
    w.step();
    assert(w.gate_state(50) == "locked");
    assert(!w.move_to(1,100,-600));
}

// Enemies attack a gate like any building, at any of its cells; once it
// falls, its four cells are free for everyone.
static void destroyed_gate_leaves_gap() {
    World w;
    gated_row(w);
    w.schedule(1,{2,"unit",3,-1,enemy()});
    w.step();
    assert(!w.move_to(2,100,800));
    w.wound(50,look(w,50)->hp-1);
    assert(w.attack(2,50));
    for (int t=0; t<200 && look(w,50); ++t) w.step();
    assert(!look(w,50) && !w.sites().contains(50));
    // It struck from where it stood, beside the gate's end cell.
    assert(look(w,2)->x100 == 300 && look(w,2)->z100 == -100);
    for (int x : {-300,-100,100}) assert(w.move_to(2,x,800));
    assert(w.move_to(2,-300,800) && crosses(w,2));
    // From afar, the enemy walks up to the gate and strikes it.
    World far;
    gated_row(far);
    far.schedule(1,{2,"unit",9,-9,enemy()});
    far.step();
    far.wound(50,look(far,50)->hp-1);
    assert(far.attack(2,50));
    for (int t=0; t<400 && look(far,50); ++t) far.step();
    assert(!look(far,50));
}

// Peasants and the Hero build a gate on their own straight wall: it turns
// with the wall and replaces the 4 sections it covers, with nothing paid
// back. A bend refuses it; enemy walls and other buildings stay in the way.
static void gate_replaces_own_wall() {
    World w;
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",-9,-6,human_stats(Role::Hero)});
    // A wall along x: cells 100 to 700 at z 100.
    for (int i=0; i<4; ++i) w.schedule(1,{30+i,"wall",1+2*i,1});
    // A wall along z: cells 100 to 700 at x -900.
    for (int i=0; i<4; ++i) w.schedule(1,{40+i,"wall",-9,1+2*i});
    // An L: x 1300 to 1700 at z 100, then up at x 1700.
    for (int i=0; i<3; ++i) w.schedule(1,{60+i,"wall",13+2*i,1});
    w.schedule(1,{63,"wall",17,3});
    w.schedule(1,{64,"wall",17,5});
    Stats theirs = enemy();
    w.schedule(1,{70,"wall",25,1,theirs});
    w.schedule(1,{71,"tower",-17,1});
    w.credit("gold",1000);
    w.credit("stone",1000);
    w.step();
    const auto price = w.catalog().rules.price("gate");
    // Over a wall the gate turns with it, whatever was asked.
    assert(!w.facing("gate",300,100,false) && !w.facing("gate",300,100,true));
    assert(w.facing("gate",-900,300,false) && w.facing("gate",-900,300,true));
    // On free ground it faces as asked.
    assert(!w.facing("gate",300,-900,false) && w.facing("gate",300,-900,true));
    assert(w.build_refusal(1,"gate",300,100) == "");
    assert(w.build_refusal(1,"gate",300,100,1,true) == "");
    assert(w.build_refusal(1,"gate",1300,100) == "Gate must run along a straight wall");
    assert(w.build_refusal(1,"gate",2300,100) == "Cell occupied");
    assert(w.build_refusal(1,"gate",-1500,100) == "Cell occupied");
    assert(w.build_refusal(1,"wall",300,100) == "Cell occupied");
    assert(w.build(1,"gate",300,100,1,true));
    for (int i=0; i<4; ++i) assert(!look(w,30+i) && !w.sites().contains(30+i));
    const int first = int(w.sites().rbegin()->first);
    assert(look(w,first)->x100 == 400 && look(w,first)->z100 == 100 && !look(w,first)->turned);
    assert(w.balance("gold") == 1000-price.gold && w.balance("stone") == 1000-price.stone);
    // The Hero builds one in the wall along z.
    assert(w.build(2,"gate",-900,300));
    for (int i=0; i<4; ++i) assert(!look(w,40+i));
    const int second = int(w.sites().rbegin()->first);
    assert(look(w,second)->x100 == -900 && look(w,second)->z100 == 400 && look(w,second)->turned);
    // A turned gate fills four cells along z, one along x.
    assert(w.build_refusal(1,"wall",-900,-100) == "");
    assert(w.build_refusal(1,"wall",-700,300) == "");
    int gates = 0;
    for (const auto& e : w.snapshot()) gates += e.type == "gate";
    assert(gates == 2);
    for (int t=0; t<800; ++t) w.step();
    for (const auto& [id,site] : w.sites())
        if (look(w,id)->type == "gate") assert(!site.construction);
}

// On free ground the player turns the gate (R): it then runs along z.
static void turned_on_free_ground() {
    World w;
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Peasant)});
    w.credit("gold",1000);
    w.credit("stone",1000);
    w.step();
    assert((w.site("gate",300,300) == nav::Point{400,300}));
    assert((w.site("gate",300,300,true) == nav::Point{300,400}));
    assert(w.build(1,"gate",300,300,1,true));
    const int gate = int(w.sites().rbegin()->first);
    assert(look(w,gate)->turned);
    for (int z : {100,300,500,700}) assert(w.build_refusal(1,"wall",300,z) == "Cell occupied");
    assert(w.build_refusal(1,"wall",300,900) == "" && w.build_refusal(1,"wall",500,300) == "");
}

// Price and build time come from the catalog, so content can change them.
static void price_from_catalog() {
    World w;
    auto catalog = Catalog::builtin();
    catalog.rules.prices["gate"] = {7,0,0,9};
    catalog.rules.build_ticks["gate"] = 5;
    w.use(catalog);
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Peasant)});
    w.credit("gold",7);
    w.credit("stone",8);
    w.step();
    assert(w.build_refusal(1,"gate",100,100) == "Not enough stone");
    w.credit("stone",1);
    assert(w.build(1,"gate",100,100));
    assert(w.balance("gold") == 0 && w.balance("stone") == 0);
    const int gate = int(w.sites().rbegin()->first);
    assert(w.sites().at(gate).construction == 5);
    // The built-in price is the owner's: 80 gold, 160 stone, 50 s of work.
    const auto& rules = Catalog::builtin().rules;
    assert((rules.price("gate") == Price{80,0,0,160}) && rules.ticks("gate") == 133);
}

// The same orders give the same walk: the route through a gate is deterministic.
static void deterministic() {
    auto run = [] {
        World w;
        gated_row(w);
        for (int i=0; i<3; ++i) w.schedule(1,{10+i,"unit",-2+2*i,-8,human_stats(Role::Knight)});
        w.schedule(1,{20,"unit",5,-8,enemy()});
        w.step();
        w.move_group({10,11,12},100,1200);
        w.move_to(20,100,1200);
        for (int t=0; t<600; ++t) w.step();
        return w.snapshot();
    };
    assert(run() == run());
}

int main() {
    own_pass_enemies_do_not();
    unfinished_gate_blocks();
    lock_shuts_everyone();
    destroyed_gate_leaves_gap();
    gate_replaces_own_wall();
    turned_on_free_ground();
    price_from_catalog();
    deterministic();
    std::cerr << "Gates passed\n";
}
