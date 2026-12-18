#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

static Stats on(Role role, int team) {
    auto stats = human_stats(role);
    stats.team = team;
    return stats;
}

static void fund(World& w, int team) {
    for (auto kind : {"gold","metal","crystal","stone"}) w.credit(kind,1000,team);
}

// Blue Hero 1 next to red Barracks 2, red Palace 3 far away, blue Palace 4.
static World field() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::Hero,1)});
    w.schedule(1,{2,"barracks",4,0,{2}});
    w.schedule(1,{3,"palace",60,0,{2}});
    w.schedule(1,{4,"palace",-60,0,{1}});
    w.schedule(1,{5,"unit",62,4,on(Role::Peasant,2)});
    w.step();
    fund(w,1);
    fund(w,2);
    return w;
}

// A Hero converts an enemy building with the mine order. Its hit points stay,
// its queue is lost without refund.
static void hero_converts() {
    auto w = field();
    assert(w.recruit(2,Role::Pikeman,2));
    w.wound(2,100);
    const int hp = look(w,2)->hp;
    const auto metal = w.balance("metal",2);
    assert(w.convertible(1) == 1);
    assert(w.convert(1));
    run(w,conversion_ticks-1);
    assert(look(w,2)->stats.team == 2);
    run(w,2);
    assert(look(w,2)->stats.team == 1 && look(w,2)->hp == hp);
    assert(w.sites().at(2).queued() == 0 && w.balance("metal",2) == metal);
    assert(w.recruit(2,Role::Pikeman) && !w.recruit(2,Role::Pikeman,2));
    assert(w.convertible(1) == 0);
}

// A new order stops the conversion.
static void order_stops() {
    auto w = field();
    assert(w.convert(1));
    run(w,10);
    assert(w.move_to(1,-500,0));
    run(w,conversion_ticks);
    assert(look(w,2)->stats.team == 2);
}

// The garrison of a converted tower is put out, still on its own side.
static void garrison_ejected() {
    World w;
    auto hero = on(Role::Hero,1);
    hero.max_hp = 100000; // Outlasts the tower
    w.schedule(1,{1,"unit",0,0,hero});
    w.schedule(1,{2,"tower",4,0,{2}});
    w.schedule(1,{3,"unit",5,3,on(Role::Pikeman,2)});
    w.step();
    assert(w.garrison({3},2));
    run(w,60);
    assert(w.crew(2).size() == 1);
    assert(w.convert(1));
    run(w,conversion_ticks+1);
    assert(look(w,2)->stats.team == 1 && w.crew(2).empty());
    assert(look(w,3) && look(w,3)->stats.team == 2);
}

// A building of another race counts as owned but does nothing for its owner.
static void foreign_race() {
    auto w = field();
    w.set_race(2,"Orc");
    assert(w.convert(1));
    run(w,conversion_ticks+1);
    assert(look(w,2)->stats.team == 1 && !w.usable(2));
    assert(!w.recruit(2,Role::Pikeman) && !w.study(2,"PWE0") && !w.upgrade(2));
    assert(w.usable(4));
}

// Taking the last Palace ends the match like destroying it.
static void last_palace() {
    World w;
    w.start_match(100000);
    w.schedule(1,{1,"unit",0,0,on(Role::Hero,1)});
    w.schedule(1,{3,"palace",4,0,{2}});
    w.step();
    assert(w.convert(1));
    run(w,conversion_ticks+1);
    assert(look(w,3)->stats.team == 1 && w.outcome() == "victory");
}

// Red's Hero converts the player's buildings it knows of.
static void red_converts() {
    World w;
    w.start_match(100000);
    w.schedule(1,{1,"unit",0,0,on(Role::Hero,2)});
    w.schedule(1,{2,"barracks",4,0,{1}});
    w.schedule(1,{3,"palace",-60,0,{2}});
    w.schedule(1,{4,"palace",60,0,{1}});
    w.schedule(1,{5,"unit",-62,4,on(Role::Peasant,2)});
    w.step();
    run(w,conversion_ticks+40);
    assert(look(w,2)->stats.team == 2);
}

// Under fog, a team that loses a building out of sight keeps it on the map as
// last seen, without learning the new owner.
static void fog_memory() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0,on(Role::Hero,2)});
    w.schedule(1,{2,"barracks",4,0,{1}});
    w.schedule(1,{4,"unit",-80,0,on(Role::Knight,1)});
    w.step();
    assert(w.convert(1,-1,2));
    run(w,conversion_ticks+1);
    assert(look(w,2)->stats.team == 2);
    bool found = false;
    for (const auto& seen : w.view(1))
        if (seen.entity.id == 2) {
            found = true;
            assert(!seen.visible && seen.entity.stats.team == 0);
        }
    assert(found);
}

int main() {
    hero_converts();
    order_stops();
    garrison_ejected();
    foreign_race();
    last_palace();
    red_converts();
    fog_memory();
}
