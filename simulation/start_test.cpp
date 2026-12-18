#include "world.hpp"
#include <cassert>

// Match start (T102): no Palace at tick 1. The Hero and Peasants found the
// base; every Palace converts what lies in its radius.
static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static Entity person(int id, int x, int z, Role role, int team = 1) {
    auto stats = human_stats(role);
    stats.team = team;
    return {id,"unit",x,z,stats};
}

static int newest(const World& w) {
    int id = 0;
    for (const auto& e : w.snapshot()) id = std::max(id,e.id);
    return id;
}

static int palaces(const World& w, int team, bool finished) {
    int count = 0;
    for (const auto& e : w.snapshot())
        count += e.type == "palace" && e.stats.team == team && (!finished || !w.sites().at(e.id).construction);
    return count;
}

// The Hero and a Peasant each raise a Palace for 100 gold and 100 stone.
static void hero_and_peasant_build_palaces() {
    World w;
    w.schedule(1,person(1,0,0,Role::Hero));
    w.schedule(1,person(2,0,5,Role::Peasant));
    w.schedule(1,person(3,0,-5,Role::Knight));
    w.step();
    for (auto kind : {"gold","stone"}) w.credit(kind,300);
    assert(w.level(1) == 0);
    assert(!w.can_build(3,"palace",-800,0)); // Soldiers do not build
    assert(w.build(1,"palace",-800,0));
    const int first = newest(w);
    assert(w.balance("gold") == 200 && w.balance("stone") == 200);
    assert(w.build(2,"palace",800,0)); // Several Palaces are allowed
    const int second = newest(w);
    assert(w.recruit(first,Role::Peasant) == false); // Not built yet
    run(w,compressed(60)+100);
    assert(palaces(w,1,true) == 2 && w.level(1) == 1);
    assert(!w.sites().at(first).construction && !w.sites().at(second).construction);
    assert(w.recruit(first,Role::Peasant) && w.recruit(second,Role::Peasant));
    // In a group with its Hero, the Peasant does the work.
    w.credit("gold",100);
    w.credit("stone",100);
    assert(w.queue_build({1,2},"barracks",0,-900));
    run(w,1);
    for (const auto& [id,site] : w.sites()) if (site.construction) assert(site.builder == 2);
}

// Every Palace converts the mines in its own radius, once it stands, and
// nothing farther away. 15 units is the prototype's wide Palace radius.
static void a_palace_converts_its_mines() {
    World w;
    w.schedule(1,person(1,0,0,Role::Peasant));
    w.add_deposit("gold",{-800,1400},1000,3);  // 14 units from the Palace
    w.add_deposit("stone",{-800,-1600},1000,3); // 16 units
    w.step();
    for (auto kind : {"gold","stone"}) w.credit(kind,100);
    assert(w.build(1,"palace",-800,0));
    const int palace = newest(w);
    run(w,10);
    assert(w.sites().at(palace).construction && !w.convert(palace)); // Still a site
    assert(w.conversion_radius(palace) == 0);
    run(w,compressed(60)+100);
    assert(!w.sites().at(palace).construction);
    assert(w.conversion_radius(palace) == 1500 && w.convertible(palace) == 1);
    assert(w.convert(palace));
    run(w,2*conversion_ticks+1);
    assert(w.deposits()[0].team == 1 && w.deposits()[1].team == 0);
}

// A Hero's radius starts at 8 units and grows by a fifth of a unit per
// Command point above its starting 10.
static void command_widens_the_hero_radius() {
    for (int command : {10,20}) {
        World w;
        auto hero = person(1,0,0,Role::Hero);
        assert(hero.stats.command == 10);
        hero.stats.command = command;
        w.schedule(1,hero);
        w.add_deposit("gold",{790,0},1000,3);
        w.add_deposit("stone",{0,-950},1000,3);
        w.step();
        assert(w.conversion_radius(1) == (command == 10 ? 800 : 1000));
        assert(w.convert(1));
        run(w,conversion_ticks+1);
        assert(w.deposits()[0].team == 1 && w.deposits()[1].team == (command == 10 ? 0 : 1));
    }
}

// Red starts like blue, with a Hero and a Peasant: it founds a Palace, then
// goes on to its Barracks and trains troops.
static void red_founds_its_base() {
    World w;
    w.start_match(100000);
    w.schedule(1,person(1,-40,-40,Role::Knight));
    w.schedule(1,person(4,10,0,Role::Hero,2));
    w.schedule(1,person(5,12,0,Role::Peasant,2));
    int x = 8;
    for (auto kind : {"gold","stone","metal","crystal"}) {
        w.add_deposit(kind,{100*x,-700},100000,3);
        x += 3;
    }
    w.step();
    for (auto kind : {"gold","stone","metal","crystal"}) w.credit(kind,300,2);
    assert(w.level(2) == 0);
    for (int i=0; i<2000 && w.level(2) == 0; ++i) w.step();
    assert(palaces(w,2,true) == 1);
    auto troops = [&] {
        int count = 0;
        for (const auto& e : w.snapshot())
            count += e.stats.team == 2 && e.type == "unit" && e.stats.role != Role::Hero && e.stats.role != Role::Peasant;
        return count;
    };
    for (int i=0; i<4000 && troops() == 0; ++i) w.step();
    assert(w.owns("barracks",2) && troops() > 0 && palaces(w,2,false) == 1);
}

// Without a Peasant, red's Hero founds the Palace.
static void red_hero_founds_alone() {
    World w;
    w.start_match(100000);
    w.schedule(1,person(1,-40,-40,Role::Knight));
    w.schedule(1,person(4,10,0,Role::Hero,2));
    w.step();
    for (auto kind : {"gold","stone"}) w.credit(kind,300,2);
    for (int i=0; i<2000 && w.level(2) == 0; ++i) w.step();
    assert(palaces(w,2,true) == 1);
}

int main() {
    hero_and_peasant_build_palaces();
    a_palace_converts_its_mines();
    command_widens_the_hero_radius();
    red_founds_its_base();
    red_hero_founds_alone();
}
