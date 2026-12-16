#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) { for (int i=0;i<ticks;++i) w.step(); }

static const Entity* unit(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

static bool near(const World& w, int id, nav::Point p, int reach = 5) {
    return nav::distance2({int(unit(w,id)->x100),int(unit(w,id)->z100)},p) <= nav::square(reach);
}

// Peasant 1, Knight 2, a weak red Knight 3 and a blue mine at (-8,0). Sites get ids from 4.
static World camp() {
    World w;
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{2,"unit",0,-6});
    w.schedule(1,{3,"unit",8,-6,{2,30,1,20,210}});
    w.add_deposit("gold",{-800,0},20,1,1);
    w.credit("gold",200);
    w.credit("stone",200);
    w.step();
    return w;
}

static void build_then_walk() {
    auto w = camp();
    assert(w.queue_build({1},"barracks",600,0));
    assert(w.queue_move({1},600,600));
    assert((w.waypoints(1) == std::vector<nav::Point>{{600,0},{600,600}}));
    run(w,60);
    assert(w.sites().at(4).construction > 0 && w.sites().at(4).construction < 80);
    assert(unit(w,1)->z100 < 300);
    run(w,120);
    assert(w.sites().at(4).construction == 0);
    assert(near(w,1,{600,600}) && w.waypoints(1).empty());
}

static void the_first_command_needs_no_shift() {
    auto w = camp();
    assert(w.build(1,"barracks",600,0) && w.queue_move({1},600,600));
    run(w,180);
    assert(w.sites().at(4).construction == 0 && near(w,1,{600,600}));
}

static void sites_are_paid_at_once_and_built_in_turn() {
    auto w = camp();
    assert(w.queue_move({1},0,600));
    assert(w.queue_build({1},"barracks",600,600) && w.queue_build({1},"smithy",600,0));
    assert(w.balance("gold") == 0 && w.balance("stone") == 0 && w.sites().size() == 2);
    assert(!w.queue_build({1},"barracks",1200,0));
    assert(!w.queue_build({2},"barracks",1200,0));
    run(w,38);
    assert(near(w,1,{0,600},60) && w.sites().at(4).construction == 80);
    run(w,120);
    assert(w.sites().at(4).construction == 0 && w.sites().at(5).construction > 0);
    run(w,120);
    assert(w.sites().at(5).construction == 0 && w.idle_peasants(1).size() == 1);
}

static void a_direct_order_drops_the_rest() {
    auto w = camp();
    assert(w.queue_build({1},"barracks",600,0) && w.queue_build({1},"smithy",600,600));
    run(w,60);
    assert(w.move_group({1},0,-300));
    run(w,200);
    assert(near(w,1,{0,-300}) && w.sites().at(5).construction == 80);
    assert(w.queue_resume({1},5) && w.queue_resume({1},4) && !w.queue_resume({2},4));
    run(w,350);
    assert(!w.sites().at(4).construction && !w.sites().at(5).construction);
}

static void attack_then_walk() {
    auto w = camp();
    assert(w.attack_group({2},3) && w.queue_move({2},0,-1200));
    run(w,30);
    assert(unit(w,2)->x100 > 300);
    run(w,200);
    assert(!unit(w,3) && near(w,2,{0,-1200}));
    w = camp();
    assert(w.queue_move({2},0,-1200) && w.queue_attack({2},3) && !w.queue_attack({2},1));
    run(w,30);
    assert(unit(w,3) && unit(w,3)->hp == 30);
    run(w,200);
    assert(!unit(w,3));
}

static void gathering_has_its_place() {
    // Planned ahead: build, then go into the mine for good.
    auto w = camp();
    assert(w.queue_build({1},"barracks",-500,600) && w.queue_gather({1},0));
    run(w,300);
    assert(!w.sites().at(4).construction && w.deposits()[0].inside.size() == 1 && !unit(w,1));
    // Still on the way with nothing planned: the new command goes first.
    w = camp();
    assert(w.gather(1,0));
    run(w,20);
    assert(w.queue_move({1},0,900));
    run(w,120);
    assert(near(w,1,{0,900}) && w.deposits()[0].inside.empty());
    w = camp();
    assert(w.queue_move({1},-300,0) && w.queue_gather({1},0) && !w.queue_gather({2},0));
    run(w,30);
    assert(w.queue_move({1},0,900));
    run(w,120);
    assert(near(w,1,{0,900}) && w.deposits()[0].inside.empty());
}

static void impossible_commands_are_skipped() {
    auto w = camp();
    assert(w.queue_move({2},0,600) && w.queue_attack({2},3) && w.queue_move({2},600,600));
    w.schedule(w.tick()+1,{9,"unit",10,-6,{1,100,60,20,210}});
    w.step();
    assert(w.attack(9,3));
    run(w,10);
    assert(!unit(w,3));
    run(w,170);
    assert(near(w,2,{600,600}));
}

static void waiting_helpers_are_not_idle_and_take_over() {
    auto w = camp();
    w.schedule(w.tick()+1,{8,"unit",-2,2,{1,100,20,20,210,Role::Peasant}});
    w.step();
    assert(w.queue_build({1,8},"barracks",600,0) && w.queue_move({1,8},600,600));
    run(w,50);
    assert(w.idle_peasants(1).empty());
    assert(w.move_to(1,0,-300));
    run(w,220);
    assert(!w.sites().begin()->second.construction && near(w,8,{600,600}));
}

static void attack_points_follow_a_visible_victim() {
    auto w = camp();
    w.enable_fog();
    w.step();
    assert(w.queue_move({2},0,-700) && w.queue_attack({2},3));
    assert(w.move_to(3,900,-900));
    run(w,30);
    assert((w.waypoints(2).back() == nav::Point{900,-900}));
    // Out of sight, the dot must not give the enemy away.
    w = camp();
    w.enable_fog();
    w.step();
    assert(w.queue_move({2},-2000,-600) && w.queue_attack({2},3));
    assert(w.move_to(3,3500,-900));
    run(w,60);
    assert((w.waypoints(2).back() == nav::Point{800,-600}));
}

// A site placed where the builder of another meant to stand.
static void the_way_to_a_site_can_change() {
    auto w = camp();
    assert(w.build(1,"barracks",600,0));
    run(w,2);
    w.schedule(w.tick()+1,{50,"unit",3,0});
    w.schedule(w.tick()+1,{51,"unit",3,1});
    w.schedule(w.tick()+1,{52,"unit",3,-1});
    run(w,300);
    assert(w.sites().at(4).construction == 0);
}

int main() {
    the_way_to_a_site_can_change();
    attack_points_follow_a_visible_victim();
    build_then_walk();
    the_first_command_needs_no_shift();
    sites_are_paid_at_once_and_built_in_turn();
    a_direct_order_drops_the_rest();
    attack_then_walk();
    gathering_has_its_place();
    impossible_commands_are_skipped();
    waiting_helpers_are_not_idle_and_take_over();
}
