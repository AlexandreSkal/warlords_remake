#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static const Entity& look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return e;
    std::abort();
}

static Stats on(Role role, int team) {
    auto stats = human_stats(role);
    stats.team = team;
    return stats;
}

// A Sirian's blow terrifies: the Pikeman stops fighting and runs at -2 speed
// for 15 compressed seconds, then is free again.
static void terror() {
    World w;
    auto sirian = on(Role::Sirian,2);
    sirian.damage = 1; // Keep the Pikeman alive
    w.schedule(1,{1,"unit",0,0,sirian});
    w.schedule(1,{2,"unit",2,0,on(Role::Pikeman,1)});
    w.schedule(1,{3,"unit",-3,0,on(Role::Knight,1)}); // Not struck, not afraid
    w.step();
    assert(w.attack(2,1) && w.attack(1,2));
    for (int i=0; i<40 && !w.terrified(2); ++i) w.step();
    assert(w.terrified(2) && !w.terrified(3) && !w.terrified(1));
    assert(!w.attack(2,1));
    const auto start = look(w,2).x100;
    const int hp = look(w,1).hp;
    w.step();
    const auto step = look(w,2).x100 - start;
    assert(step == human_stats(Role::Pikeman).speed - 2); // Away from the Sirian, slower
    assert(w.move_to(1,-3000,0)); // The Sirian leaves
    run(w,10);
    assert(look(w,1).hp == hp);
    run(w,compressed(15));
    assert(!w.terrified(2) && w.attack(2,1));
}

// Dragons terrify too. A Hero and another terror-causer do not flee.
static void who_fears() {
    World w;
    auto dragon = on(Role::Dragon,2);
    dragon.damage = 1;
    w.schedule(1,{1,"unit",0,0,dragon});
    w.schedule(1,{2,"unit",2,0,on(Role::Hero,1)});
    w.schedule(1,{3,"unit",0,2,on(Role::Sirian,1)});
    w.schedule(1,{4,"unit",-2,0,on(Role::Squire,1)});
    w.step();
    assert(w.attack(1,4));
    for (int i=0; i<40 && !w.terrified(4); ++i) w.step();
    assert(w.terrified(4));
    assert(w.attack(1,2));
    run(w,40);
    assert(!w.terrified(2));
    assert(w.attack(1,3));
    run(w,40);
    assert(!w.terrified(3));
}

// Heal Group restores 50 to every ally near the White Mage, for 15 of its
// 40 mana (T096).
static void heal_group() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::WhiteMage,1)});
    w.schedule(1,{2,"unit",3,0,on(Role::Knight,1)});
    w.schedule(1,{3,"unit",0,4,on(Role::Pikeman,1)});
    w.schedule(1,{4,"unit",30,0,on(Role::Knight,1)}); // Too far
    w.schedule(1,{5,"unit",4,4,on(Role::Knight,2)});  // An enemy
    w.step();
    w.wound(2,100);
    w.wound(3,35);
    w.wound(4,100);
    w.wound(5,100);
    assert(!w.heal_group(2));
    assert(w.heal_group(1));
    assert(look(w,2).hp == 100 && look(w,3).hp == 40 && look(w,4).hp == 50 && look(w,5).hp == 50);
    assert(w.heal_group(1) && look(w,2).hp == 150);
    w.wound(2,100);
    assert(!w.heal_group(1)); // 10 mana left
    run(w,compressed(6));
    assert(look(w,2).hp == 100); // Cast again on its own once it has 15
}

// An idle White Mage heals by itself when an ally near it is hurt.
static void heals_by_itself() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::WhiteMage,1)});
    w.schedule(1,{2,"unit",3,0,on(Role::Knight,1)});
    w.step();
    run(w,heal_ticks);
    assert(look(w,2).hp == 150);
    w.wound(2,60);
    w.step();
    assert(look(w,2).hp == 140);
}

int main() {
    terror();
    who_fears();
    heal_group();
    heals_by_itself();
}
