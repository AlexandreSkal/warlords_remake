#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

int main() {
    World w;
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{2,"unit",5,5,{2}});
    w.add_deposit("gold",{300,0},13);
    w.step();
    assert(!w.gather(2,0) && !w.gather(1,9));
    assert(w.gather(1,0));
    run(w,20);
    assert(w.balance("gold") == 0);
    run(w,20);
    assert(w.balance("gold") == 10);
    auto worker = w.snapshot().front();
    assert(nav::square(worker.x100-300)+nav::square(worker.z100) >= 110*110);
    assert(w.move_group({1},0,0));
    run(w,50);
    assert(w.balance("gold") == 10);
    assert(w.gather(1,0));
    run(w,100);
    assert(w.balance("gold") == 13 && w.deposits()[0].left == 0);
    assert(!w.gather(1,0));
    w.reset();
    assert(w.balance("gold") == 0 && w.deposits().empty());

    w.schedule(1,{8,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{9,"building",5,0});
    w.add_tree({-400,0});
    w.add_deposit("stone",{0,500},200);
    w.step();
    assert(!w.build(8,"barracks",0,-500));
    w.credit("gold",100);
    w.credit("stone",60);
    assert(!w.build(8,"barracks",0,0));
    assert(!w.build(8,"barracks",300,0));
    assert(!w.build(8,"barracks",-300,0));
    assert(!w.build(8,"barracks",0,500));
    assert(!w.build(8,"barracks",3500,0));
    assert(!w.build(8,"unknown",0,-500));
    assert(w.balance("gold") == 100 && w.balance("stone") == 60);
    assert(w.build(8,"barracks",0,-500));
    assert(w.balance("gold") == 50 && w.balance("stone") == 30);
    assert(!w.build(8,"shrine",0,-500));
    assert(w.snapshot().back().id == 10 && w.snapshot().back().type == "barracks");
    while (w.sites().at(10).construction == 80 && w.tick()<60) w.step();
    run(w,78);
    assert(w.sites().at(10).construction == 1);
    w.step();
    assert(w.sites().at(10).construction == 0);
    assert(!w.train(9) && !w.train(10));
    w.credit("metal",30);
    assert(w.train(10) && w.train(10));
    assert(w.balance("gold") == 10 && w.balance("metal") == 10);
    assert(!w.train(10));
    run(w,59);
    assert(w.snapshot().size() == 3);
    w.step();
    auto recruit = w.snapshot().back();
    assert(recruit.id == 11 && recruit.type == "unit" && recruit.stats.team == 1);
    assert(nav::square(recruit.x100)+nav::square(recruit.z100+500) >= 257*257);
    run(w,60);
    auto second = w.snapshot().back();
    assert(second.id == 12 && w.sites().at(10).queued() == 0);
    assert(nav::square(recruit.x100-second.x100)+nav::square(recruit.z100-second.z100) >= 110*110);
    assert(w.move_group({11,12},500,500));
    w.credit("gold",80);
    w.credit("crystal",10);
    assert(w.build(8,"shrine",-600,-500));
    assert(!w.train(13));
    run(w,180);
    assert(w.train(13));
    run(w,60);
    assert(w.snapshot().back().stats.range100 == 450 && w.balance("crystal") == 0);

    w.reset();
    w.schedule(1,{1,"unit",-2,-2,{1,100,20,20,210,Role::Peasant}});
    w.step();
    w.credit("gold",70);
    w.credit("metal",10);
    w.credit("stone",30);
    assert(w.build(1,"barracks",0,0));
    run(w,80);
    int next = 3;
    for (auto p : {nav::Point{0,3},{3,0},{-3,0},{0,-3},{2,2},{-2,2},{2,-2}})
        w.schedule(82,{next++,"unit",p.x,p.z});
    w.step();
    assert(w.train(2));
    run(w,65);
    assert(w.sites().at(2).queued() == 1 && w.snapshot().size() == 9);
    assert(w.move_to(3,0,600));
    run(w,30);
    assert(w.snapshot().size() == 10 && w.sites().at(2).queued() == 0);

    // A worker en route reserves its approach even before reaching the deposit.
    w.reset();
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.add_deposit("gold",{600,0},100);
    w.credit("gold",50);
    w.credit("stone",30);
    w.step();
    assert(w.can_build(1,"barracks",300,0));
    assert(w.gather(1,0));
    assert(!w.can_build(1,"barracks",300,0));
    assert(!w.build(1,"barracks",300,0));
    assert(w.balance("gold") == 50 && w.balance("stone") == 30);
    assert(w.move_to(1,0,200));
    assert(w.can_build(1,"barracks",300,0));

    w.reset();
    w.add_deposit("crystal",{0,0},10);
    w.schedule(1,{1,"unit",-4,0,{1,100,20,20,210,Role::Peasant}});
    w.step();
    assert(w.move_to(1,400,0));
    for (int t=0; t<120; ++t) {
        w.step();
        auto& unit = w.snapshot().front();
        assert(nav::square(unit.x100)+nav::square(unit.z100) >= 141*141);
    }
    assert(w.snapshot().front().x100 == 400);
    assert(w.gather(1,0));
    run(w,120);
    assert(w.balance("crystal") == 10);
    assert(w.move_to(1,0,0));
    run(w,40);
    assert(w.snapshot().front().x100 == 0 && w.snapshot().front().z100 == 0);

    w.reset();
    w.add_deposit("metal",{0,0},100);
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.step();
    assert(w.snapshot().size() == 1);
    auto spawn = w.snapshot().front();
    assert(nav::square(spawn.x100)+nav::square(spawn.z100) >= 141*141);
    assert(w.move_to(1,400,0));
    run(w,100);
    assert(w.snapshot().front().x100 == 400);
}
