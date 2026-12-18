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

// Mages start with full mana, spend it on spells and regain one a second.
static void mana_pool() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::RedMage,1)});
    w.schedule(1,{2,"unit",3,0,on(Role::Knight,2)});
    w.schedule(1,{3,"unit",-30,0,on(Role::Knight,1)});
    w.step();
    assert(w.mana(1) == mana_max && w.mana(3) == 0 && w.mana(2) == 0);
    assert(spells_of(Role::RedMage).size() == 2 && spells_of(Role::Knight).empty());
    assert(spells_of(Role::WhiteMage)[0]->code == std::string("HEAL"));
    assert(w.cast(1,"RING"));
    assert(w.mana(1) == mana_max-30);
    assert(!w.cast(1,"RING")); // Not enough left
    assert(!w.cast(1,"HEAL") && !w.cast(3,"RING")); // Not its spell
    run(w,compressed(20)+1);
    assert(w.mana(1) == mana_max-10);
    run(w,compressed(60));
    assert(w.mana(1) == mana_max);
}

// Heal Group restores 50 to hurt allies near the White Mage for 15 mana.
static void heal_group() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::WhiteMage,1)});
    w.schedule(1,{2,"unit",3,0,on(Role::Knight,1)});
    w.schedule(1,{3,"unit",30,0,on(Role::Knight,1)});
    w.step();
    assert(!w.cast(1,"HEAL")); // Nobody hurt
    w.wound(2,120);
    w.wound(3,100);
    assert(w.heal_group(1));
    assert(look(w,2)->hp == 80 && look(w,3)->hp == 50 && w.mana(1) == mana_max-15);
}

// Ring of Fire burns enemy units within 450 for 60; allies and those farther
// off are spared. Its flames show as fire missiles.
static void ring_of_fire() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::RedMage,1)});
    w.schedule(1,{2,"unit",4,0,on(Role::Knight,2)});
    w.schedule(1,{3,"unit",7,0,on(Role::Knight,2)});
    w.schedule(1,{4,"unit",-3,0,on(Role::Knight,1)});
    w.step();
    assert(w.cast(1,"RING"));
    w.step();
    assert(look(w,2)->hp == 90 && look(w,3)->hp == 150 && look(w,4)->hp == 150);
    assert(std::any_of(w.shots().begin(),w.shots().end(),[](const Shot& s) {
        return s.from == 1 && s.to == 2 && s.type == DamageType::Fire;
    }));
    World empty;
    empty.schedule(1,{1,"unit",0,0,on(Role::RedMage,1)});
    empty.step();
    assert(!empty.cast(1,"RING") && empty.mana(1) == mana_max);
}

// Resist Fire makes allies near the Red Mage immune to fire for a minute.
static void resist_fire() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::RedMage,1)});
    w.schedule(1,{2,"unit",3,0,on(Role::Knight,1)});
    auto enemy = on(Role::RedMage,2);
    enemy.max_hp = 100000; // Outlasts the Knight's answer
    w.schedule(1,{3,"unit",5,3,enemy});
    w.step();
    assert(w.cast(1,"RFIR") && w.mana(1) == mana_max-7);
    assert(w.cast(3,"RING",2));
    w.step();
    assert(look(w,1)->hp == 100 && look(w,2)->hp == 150);
    assert(w.attack(3,2,false));
    run(w,60);
    assert(look(w,2)->hp == 150); // Fire missiles do nothing either
    run(w,compressed(60));
    assert(w.cast(3,"RING",2) || true);
    for (int i=0; i<200 && look(w,2)->hp == 150; ++i) w.step();
    assert(look(w,2)->hp < 150);
}

// Hand of Ice strikes every enemy in the command radius for 20.
static void hand_of_ice() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::BlackMage,1)});
    w.schedule(1,{2,"unit",5,0,on(Role::Knight,2)});
    w.schedule(1,{3,"unit",0,-5,on(Role::Pikeman,2)});
    w.schedule(1,{4,"unit",9,0,on(Role::Knight,2)});
    w.step();
    assert(w.cast(1,"ICE"));
    w.step();
    assert(look(w,2)->hp == 130 && look(w,3)->hp == 20 && look(w,4)->hp == 150);
    assert(w.mana(1) == mana_max-10);
}

// Drain Mana empties enemy casters in the command radius.
static void drain_mana() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::BlackMage,1)});
    w.schedule(1,{2,"unit",5,0,on(Role::WhiteMage,2)});
    w.schedule(1,{3,"unit",0,5,on(Role::Knight,2)});
    w.step();
    assert(w.cast(1,"DRAIN"));
    assert(w.mana(2) == 0 && w.mana(1) == mana_max-12);
    assert(!w.cast(1,"DRAIN")); // Nothing left to drain
}

// A Black Mage gains 5 mana for each enemy unit it kills.
static void black_mage_gains() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::BlackMage,1)});
    w.schedule(1,{2,"unit",7,0,on(Role::Peasant,2)}); // Out of the command radius
    w.schedule(1,{3,"unit",0,5,on(Role::Knight,2)});
    w.step();
    assert(w.cast(1,"ICE") && w.cast(1,"ICE") && w.cast(1,"ICE"));
    const int left = w.mana(1);
    assert(w.attack(1,2));
    int ticks = 0;
    while (look(w,2) && ticks < 200) { w.step(); ++ticks; }
    assert(!look(w,2));
    assert(w.mana(1) == std::min(mana_max,left + 5 + 3*ticks/8));
}

// A dying Sirian explodes: every unit around it takes the blast, which may
// kill in turn.
static void sirian_blast() {
    World w;
    auto sirian = on(Role::Sirian,1);
    sirian.damage = 1;
    w.schedule(1,{1,"unit",0,0,sirian});
    w.schedule(1,{2,"unit",2,0,on(Role::Hero,2)}); // Heroes do not flee
    w.schedule(1,{3,"unit",0,-2,on(Role::Knight,1)});
    w.schedule(1,{4,"unit",-2,0,on(Role::Peasant,2)});
    w.schedule(1,{5,"unit",10,0,on(Role::Knight,2)});
    w.step();
    w.wound(1,10000);
    assert(look(w,1)->hp == 1);
    assert(w.attack(2,1));
    for (int i=0; i<100 && look(w,1); ++i) w.step();
    assert(!look(w,1));
    assert(look(w,2)->hp <= 300-sirian_blast_damage && look(w,3)->hp == 150-sirian_blast_damage);
    assert(!look(w,4) && look(w,5)->hp == 150);
}

// Red's mages cast on their own when enemies crowd them.
static void red_casts() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::RedMage,2)});
    w.schedule(1,{2,"unit",3,0,on(Role::Knight,1)});
    w.schedule(1,{3,"unit",0,3,on(Role::Knight,1)});
    w.schedule(1,{4,"unit",40,0,on(Role::BlackMage,2)});
    w.schedule(1,{5,"unit",44,0,on(Role::Knight,1)});
    w.schedule(1,{6,"unit",40,4,on(Role::Knight,1)});
    w.step();
    run(w,2);
    assert(w.mana(1) < mana_max && w.mana(4) < mana_max);
    assert(look(w,2)->hp < 150 && look(w,6)->hp < 150);
}

int main() {
    mana_pool();
    heal_group();
    ring_of_fire();
    resist_fire();
    hand_of_ice();
    drain_mana();
    black_mage_gains();
    sirian_blast();
    red_casts();
}
