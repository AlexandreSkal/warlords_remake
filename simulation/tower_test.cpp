#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

// A finished blue tower at the origin with id 2, and its Peasant with id 1.
static World guarded() {
    World w;
    w.schedule(1,{1,"unit",-3,0,human_stats(Role::Peasant)});
    w.credit("gold",350);
    w.credit("stone",250);
    w.step();
    assert(w.build(1,"tower",0,0));
    run(w,260);
    assert(!w.sites().at(2).construction);
    return w;
}

static Stats dummy(int hp = 10000) { return {2,hp,1,20,210}; }

static void construction() {
    World w;
    w.schedule(1,{1,"unit",-3,0,human_stats(Role::Peasant)});
    w.schedule(1,{9,"unit",5,0,dummy()});
    w.credit("gold",349);
    w.credit("stone",250);
    w.step();
    assert(!w.build(1,"tower",0,0));
    w.credit("gold",1);
    assert(w.build(1,"tower",0,0));
    assert(w.balance("gold")==0 && w.balance("stone")==0);
    const auto* tower = look(w,10);
    assert(tower && tower->type=="tower" && tower->hp==300 && tower->stats.combat==13);
    assert(tower->stats.piercing==4 && tower->stats.crushing==4 && tower->stats.magic==3);
    // Build time 75 against 30 for barracks, on the same compressed clock.
    assert(w.sites().at(10).construction==200);
    run(w,150);
    assert(w.sites().at(10).construction && look(w,9)->hp==10000);
    run(w,200);
    assert(!w.sites().at(10).construction && look(w,9)->hp<10000);
    assert(!w.recruit(10,Role::Pikeman) && !w.upgrade(10));
}

// A tower fills one cell, x and z from 0 to 2 when asked at the origin; a
// barracks fills two by two. Neighbours may touch it (T106).
static void footprint() {
    auto w = guarded();
    w.credit("gold",2000);
    w.credit("stone",2000);
    assert(look(w,2)->x100==100 && look(w,2)->z100==100);
    assert(!w.can_build(1,"tower",150,150) && w.can_build(1,"tower",100,-100));
    assert(!w.can_build(1,"barracks",200,0) && w.can_build(1,"barracks",400,0));
    assert(w.move_to(1,100,-60));
}

static void shooting() {
    auto w = guarded();
    const auto now = w.tick();
    w.schedule(now+1,{5,"unit",0,8,dummy()});
    w.schedule(now+1,{6,"unit",0,-10,dummy()});
    run(w,200);
    assert(look(w,5)->hp<10000 && look(w,6)->hp==10000);
    assert(!w.attack(2,1) && !w.attack(2,99));
    assert(!w.rally(2,500,500)); // Nothing is recruited here

    // The closest enemy is shot first, unless the player picks another one.
    w.schedule(w.tick()+1,{7,"unit",0,5,dummy()});
    w.step();
    int far = look(w,5)->hp;
    run(w,200);
    assert(look(w,5)->hp==far && look(w,7)->hp<10000);
    assert(w.attack(2,5));
    run(w,1);
    int close = look(w,7)->hp;
    run(w,200);
    assert(look(w,5)->hp<far && look(w,7)->hp==close);
    // Out of range, the chosen enemy does not silence the tower.
    assert(w.attack(2,6));
    run(w,200);
    assert(look(w,6)->hp==10000 && look(w,7)->hp<close);
}

static void killing() {
    auto w = guarded();
    w.schedule(w.tick()+1,{5,"unit",0,5,dummy(10)});
    w.step();
    assert(w.attack(2,5));
    run(w,200);
    assert(!look(w,5));
    w.schedule(w.tick()+1,{6,"unit",0,5,dummy(10)});
    run(w,200);
    assert(!look(w,6));
}

// It fires on its own cooldown and reports the shots for the renderer.
static void cadence() {
    auto w = guarded();
    w.schedule(w.tick()+1,{5,"unit",0,5,dummy()});
    w.step();
    int shots = 0;
    for (int i=0; i<100; ++i) {
        w.step();
        for (const auto& shot : w.shots()) {
            assert(shot.from==2 && shot.to==5 && shot.type==DamageType::Piercing);
            ++shots;
        }
    }
    assert(shots==5);
}

static void blind() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",-3,0,human_stats(Role::Peasant)});
    w.credit("gold",350);
    w.credit("stone",250);
    w.step();
    assert(w.build(1,"tower",0,0));
    run(w,260);
    w.schedule(w.tick()+1,{5,"unit",0,8,dummy()});
    run(w,100);
    assert(look(w,5)->hp<10000); // The tower sees farther than it shoots.
}

static void garrison() {
    auto w = guarded();
    auto squad = std::vector<Role>{Role::Knight,Role::BlackMage,Role::RedMage,Role::Knight,Role::Knight};
    for (size_t i=0; i<squad.size(); ++i)
        w.schedule(w.tick()+1,{20+int(i),"unit",-6,int(2*i),human_stats(squad[i])});
    w.schedule(w.tick()+1,{30,"unit",6,6,{2}});
    w.step();
    assert(w.tower(2)==(Tower{13,25,900,1,DamageType::Piercing}));
    assert(!w.garrison({30},2) && !w.garrison({20},1) && !w.garrison({20},99));

    assert(w.garrison({20},2));
    run(w,80);
    assert(!look(w,20) && w.crew(2).size()==1 && w.crew(2)[0].id==20);
    assert(w.tower(2)==(Tower{19,25,900,3,DamageType::Piercing})); // Advanced infantry
    assert(!w.move_to(20,0,0) && !w.attack(20,30));

    assert(w.garrison({21,22},2));
    run(w,120);
    // Two casters, one tile each. The Red Mage, closer to the tower (one cell
    // from the origin, T106), enters first and decides the missile.
    assert(w.crew(2)[1].id==22);
    assert(w.tower(2)==(Tower{19,65,1050,3,DamageType::Fire}));

    // Four places. The last unit stays outside and stops waiting.
    assert(w.garrison({23,24},2));
    run(w,200);
    assert(w.crew(2).size()==4 && bool(look(w,23))!=bool(look(w,24)));
    int left = look(w,23) ? 23 : 24;
    assert(!w.garrison({left},2));

    // One by one, then everyone.
    assert(!w.unload(2,99) && w.unload(2,20));
    assert(look(w,20) && w.crew(2).size()==3);
    assert(w.move_to(20,-600,0));
    assert(w.unload(2) && w.crew(2).empty() && !w.unload(2));
    for (int id : {20,21,22,23,24}) assert(look(w,id) && look(w,id)->hp==look(w,id)->stats.max_hp);
    for (const auto& a : w.snapshot())
        for (const auto& b : w.snapshot())
            if (a.id<b.id && a.type=="unit" && b.type=="unit")
                assert(nav::square(a.x100-b.x100)+nav::square(a.z100-b.z100)>=110*110);
}

// More speed means more shots.
static void faster() {
    auto w = guarded();
    for (int i=0; i<4; ++i) w.schedule(w.tick()+1,{20+i,"unit",-6,2*i,human_stats(Role::Knight)});
    w.step();
    assert(w.garrison({20,21,22,23},2));
    run(w,200);
    assert(w.tower(2).speed==9 && w.tower(2).combat==37);
    w.schedule(w.tick()+1,{5,"unit",0,5,dummy()});
    w.step();
    int shots = 0;
    for (int i=0; i<100; ++i) { w.step(); shots += int(w.shots().size()); }
    assert(shots==10);
}

static void orders() {
    auto w = guarded();
    w.schedule(w.tick()+1,{20,"unit",-6,0,human_stats(Role::Knight)});
    w.step();
    // A new order cancels the walk to the tower.
    assert(w.garrison({20},2));
    run(w,5);
    assert(w.move_to(20,-600,300));
    run(w,120);
    assert(look(w,20) && w.crew(2).empty());
    // It can be chained after others.
    assert(w.queue_move({20},-600,-300) && w.queue_garrison({20},2));
    run(w,10);
    assert(w.waypoints(20).size()==2);
    run(w,200);
    assert(!look(w,20) && w.crew(2).size()==1);
    assert(w.idle_peasants(1)==std::vector<int>{1});
    assert(w.garrison({1},2));
    run(w,60);
    assert(w.idle_peasants(1).empty() && w.crew(2).size()==2);
}

// The crew survives a fallen tower, and still counts for its side meanwhile.
static void collapse() {
    World w;
    w.start_match(5000);
    w.schedule(1,{1,"unit",-3,0,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",-3,-3,{2,100000,1,20,210,Role::Knight}});
    w.credit("gold",350);
    w.credit("stone",250);
    w.step();
    assert(w.build(1,"tower",0,0));
    run(w,260);
    assert(w.garrison({1},3));
    run(w,30);
    assert(!look(w,1) && w.crew(3).size()==1 && w.outcome()=="playing");
    w.schedule(w.tick()+1,{40,"unit",2,0,{2,100000,400,20,210}});
    w.step();
    assert(w.attack(40,3));
    run(w,2);
    assert(!look(w,3) && look(w,1) && w.outcome()=="playing");
    assert(w.move_to(1,-600,0));
}

// Owner, T112: nothing stops at two towers. With the price at hand one
// Peasant raises four in a row, and the Hero a fifth.
static void many_towers() {
    World w;
    w.schedule(1,{1,"unit",-3,0,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",-3,4,human_stats(Role::Hero)});
    w.credit("gold",5*350);
    w.credit("stone",5*250);
    w.step();
    for (int x : {0,400,800,1200}) {
        assert(w.build(1,"tower",x,-600));
        run(w,300);
    }
    assert(w.build(2,"tower",0,600));
    run(w,300);
    int towers = 0;
    for (const auto& e : w.snapshot())
        if (e.type == "tower") towers += !w.sites().at(e.id).construction;
    assert(towers == 5 && w.balance("gold") == 0 && w.balance("stone") == 0);
}

int main() {
    many_towers();
    construction();
    footprint();
    shooting();
    killing();
    cadence();
    blind();
    garrison();
    faster();
    orders();
    collapse();
}
