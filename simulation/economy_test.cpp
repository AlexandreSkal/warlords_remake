#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

// A unit's body stays off the square of the given half side (T106).
static bool outside(const Entity& e, nav::Point center, int half) {
    int64_t dx = std::max<int64_t>(0,std::abs(e.x100-center.x)-half), dz = std::max<int64_t>(0,std::abs(e.z100-center.z)-half);
    return dx*dx + dz*dz >= 55*55;
}

int main() {
    World w;
    w.schedule(1,{8,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{9,"building",5,0});
    w.add_tree({-400,0});
    w.add_deposit("stone",{0,500},200);
    w.step();
    assert(!w.build(8,"barracks",0,-500));
    w.credit("gold",150);
    w.credit("stone",130);
    assert(!w.build(8,"barracks",0,0));
    assert(!w.build(8,"barracks",300,0));
    assert(!w.build(8,"barracks",-300,0));
    assert(!w.build(8,"barracks",0,500));
    assert(!w.build(8,"barracks",nav::east-100,0));
    assert(!w.build(8,"unknown",0,-500));
    assert(w.balance("gold") == 150 && w.balance("stone") == 130);
    assert(w.build(8,"barracks",0,-500));
    assert(w.balance("gold") == 50 && w.balance("stone") == 30);
    assert(!w.build(8,"smithy",0,-500));
    assert(w.snapshot().back().id == 10 && w.snapshot().back().type == "barracks");
    while (w.sites().at(10).construction == 80 && w.tick()<60) w.step();
    run(w,78);
    assert(w.sites().at(10).construction == 1);
    w.step();
    assert(w.sites().at(10).construction == 0);
    assert(!w.recruit(9,Role::Pikeman) && !w.recruit(10,Role::Pikeman));
    w.credit("metal",90);
    assert(w.recruit(10,Role::Pikeman) && w.recruit(10,Role::Pikeman));
    assert(w.balance("gold") == 50 && w.balance("metal") == 10);
    assert(!w.recruit(10,Role::Pikeman));
    run(w,52);
    assert(w.snapshot().size() == 3);
    w.step();
    auto recruit = w.snapshot().back();
    assert(recruit.id == 11 && recruit.type == "unit" && recruit.stats.team == 1);
    // The barracks asked for at (0,-5) stands on the cells x -2 to 2, z -6 to -2.
    assert(outside(recruit,{0,-400},200));
    run(w,53);
    auto second = w.snapshot().back();
    assert(second.id == 12 && w.sites().at(10).queued() == 0);
    assert(nav::square(recruit.x100-second.x100)+nav::square(recruit.z100-second.z100) >= 110*110);
    assert(w.move_group({11,12},500,500));

    w.reset();
    w.schedule(1,{1,"unit",-3,-3,{1,100,20,20,210,Role::Peasant}});
    w.step();
    w.credit("gold",100);
    w.credit("metal",40);
    w.credit("stone",100);
    assert(w.build(1,"barracks",0,0));
    run(w,80);
    int next = 3;
    for (auto p : {nav::Point{0,3},{3,0},{-3,0},{0,-3},{2,2},{-2,2},{2,-2}})
        w.schedule(82,{next++,"unit",p.x,p.z});
    w.step();
    assert(w.recruit(2,Role::Pikeman));
    run(w,65);
    assert(w.sites().at(2).queued() == 1 && w.snapshot().size() == 9);
    assert(w.move_to(3,0,600));
    run(w,30);
    assert(w.snapshot().size() == 10 && w.sites().at(2).queued() == 0);

    // A worker en route reserves its approach even before reaching the deposit.
    w.reset();
    // The mine fills x 4 to 8; the Peasant will stand at x 3.22 in front of it.
    w.schedule(1,{1,"unit",-2,0,{1,100,20,20,210,Role::Peasant}});
    w.add_deposit("gold",{600,0},100,1,1);
    w.credit("gold",100);
    w.credit("stone",100);
    w.step();
    assert(w.can_build(1,"barracks",200,0));
    assert(w.gather(1,0));
    assert(!w.can_build(1,"barracks",200,0));
    assert(!w.build(1,"barracks",200,0));
    assert(w.balance("gold") == 100 && w.balance("stone") == 100);
    assert(w.move_to(1,0,200));
    assert(w.can_build(1,"barracks",200,0));

    w.reset();
    w.add_deposit("crystal",{0,0},10,1,1);
    w.schedule(1,{1,"unit",-4,0,{1,100,20,20,210,Role::Peasant}});
    w.step();
    assert(w.move_to(1,400,0));
    for (int t=0; t<120; ++t) {
        w.step();
        assert(outside(w.snapshot().front(),{0,0},200));
    }
    assert(w.snapshot().front().x100 == 400);
    run(w,400); // The last three payouts come from a dry mine.
    assert(w.balance("crystal") == 13 && !w.deposits()[0].left);
    assert(!w.move_to(1,0,0)); // Still occupies its ground.

    w.reset();
    w.add_deposit("metal",{0,0},100);
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.step();
    assert(w.snapshot().size() == 1);
    auto spawn = w.snapshot().front();
    assert(outside(spawn,{0,0},200));
    assert(w.move_to(1,400,0));
    run(w,100);
    assert(w.snapshot().front().x100 == 400);
}
