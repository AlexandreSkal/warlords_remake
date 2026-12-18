#include "world.hpp"
#include <cassert>
#include <iostream>

// Owner, T114: a gate in a wall lets its owner's units through and keeps the
// enemy out. Enemies can attack it; a destroyed gate leaves a gap. A locked
// gate is shut to everyone.

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

static Stats enemy(Role role = Role::Knight) {
    auto s = human_stats(role);
    s.team = 2;
    return s;
}

// Trees in every cell of the row z in [0,200] except x in [0,200], where a
// finished gate (id 50) of team 1 stands: the only way across.
static void gated_row(World& w) {
    for (int x=nav::west+100; x<nav::east; x+=nav::cell)
        if (x != 100) w.add_tree({x,100});
    w.schedule(1,{50,"gate",1,1});
}

// Walks until the unit is past the row or the time runs out.
static bool crosses(World& w, int id, int ticks = 400) {
    for (int t=0; t<ticks; ++t) {
        w.step();
        if (look(w,id) && look(w,id)->z100 > 600) return true;
    }
    return false;
}

static void own_pass_enemies_do_not() {
    World w;
    gated_row(w);
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Knight)});
    w.schedule(1,{2,"unit",3,-6,enemy()});
    w.step();
    assert(w.sites().contains(50) && !w.sites().at(50).construction);
    // The enemy finds no way across: the gate is a wall to it.
    assert(!w.move_to(2,100,800));
    assert(w.move_to(1,100,800));
    assert(crosses(w,1));
    assert(look(w,2)->z100 < 0);
    // A group of the owner crosses too, one at a time.
    World g;
    gated_row(g);
    std::vector<int> ids;
    for (int i=0; i<4; ++i) {
        ids.push_back(10+i);
        g.schedule(1,{10+i,"unit",-3+2*i,-8,human_stats(Role::Knight)});
    }
    g.step();
    assert(g.move_group(ids,100,1200));
    bool all = false;
    for (int t=0; t<1500 && !all; ++t) {
        g.step();
        all = std::all_of(ids.begin(),ids.end(),[&](int id) { return look(g,id)->z100 > 600; });
    }
    assert(all);
}

// A gate under construction blocks its owner too.
static void unfinished_gate_blocks() {
    World w;
    for (int x=nav::west+100; x<nav::east; x+=nav::cell)
        if (x != 100) w.add_tree({x,100});
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",3,-6,human_stats(Role::Knight)});
    w.credit("gold",1000);
    w.credit("stone",1000);
    w.step();
    assert(w.build(1,"gate",100,100));
    const int gate = int(w.sites().rbegin()->first);
    assert(look(w,gate)->type == "gate" && w.sites().at(gate).construction);
    assert(!w.move_to(2,100,800));
    for (int t=0; t<400 && w.sites().at(gate).construction; ++t) w.step();
    assert(!w.sites().at(gate).construction);
    assert(w.move_to(2,100,800) && crosses(w,2));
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

// Enemies attack a gate like any building; once it falls, the cell is free
// for everyone.
static void destroyed_gate_leaves_gap() {
    World w;
    gated_row(w);
    w.schedule(1,{2,"unit",1,-3,enemy()});
    w.step();
    assert(!w.move_to(2,100,800));
    w.wound(50,look(w,50)->hp-1);
    assert(w.attack(2,50));
    for (int t=0; t<200 && look(w,50); ++t) w.step();
    assert(!look(w,50) && !w.sites().contains(50));
    assert(w.move_to(2,100,800) && crosses(w,2));
}

// Peasants and the Hero build a gate on their own wall: it replaces the
// sections it covers, with nothing paid back. Enemy walls and other
// buildings stay in the way.
static void gate_replaces_own_wall() {
    World w;
    w.schedule(1,{1,"unit",-1,-6,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",5,-6,human_stats(Role::Hero)});
    w.schedule(1,{30,"wall",1,1});
    w.schedule(1,{31,"wall",3,1});
    w.schedule(1,{32,"tower",-5,1});
    Stats theirs = enemy();
    w.schedule(1,{33,"wall",7,1,theirs});
    w.credit("gold",1000);
    w.credit("stone",1000);
    w.step();
    const auto price = building_type("gate")->price;
    assert(w.build_refusal(1,"gate",100,100) == "");
    assert(w.build_refusal(1,"gate",700,100) == "Cell occupied");
    assert(w.build_refusal(1,"gate",-500,100) == "Cell occupied");
    assert(w.build_refusal(1,"wall",100,100) == "Cell occupied");
    assert(w.build(1,"gate",100,100));
    assert(!look(w,30) && !w.sites().contains(30) && look(w,31));
    assert(w.balance("gold") == 1000-price.gold && w.balance("stone") == 1000-price.stone);
    // The Hero builds the next one on the other section.
    assert(w.build(2,"gate",300,100));
    assert(!look(w,31));
    int gates = 0;
    for (const auto& e : w.snapshot()) gates += e.type == "gate";
    assert(gates == 2);
    for (int t=0; t<600; ++t) w.step();
    for (const auto& [id,site] : w.sites())
        if (look(w,id)->type == "gate") assert(!site.construction);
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
    price_from_catalog();
    deterministic();
    std::cerr << "Gates passed\n";
}
