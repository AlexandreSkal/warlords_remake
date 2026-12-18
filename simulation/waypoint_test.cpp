#include "world.hpp"
#include <cassert>

using Points = std::vector<nav::Point>;

static void run(World& w, int ticks) { for (int i=0;i<ticks;++i) w.step(); }

static const Entity* unit(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

static bool at(const World& w, int id, nav::Point p, int reach = 1) {
    return nav::distance2({int(unit(w,id)->x100),int(unit(w,id)->z100)},p) <= nav::square(reach);
}

static void units_visit_queued_points_in_order() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.step();
    assert(w.waypoints(1).empty());
    assert(w.queue_move({1},600,0));
    assert(w.queue_move({1},600,600) && w.queue_move({1},0,600));
    assert((w.waypoints(1) == Points{{600,0},{600,600},{0,600}}));
    run(w,42);
    assert(at(w,1,{600,0},60) && (w.waypoints(1) == Points{{600,600},{0,600}}));
    run(w,42);
    assert(at(w,1,{600,600},60) && (w.waypoints(1) == Points{{0,600}}));
    run(w,60);
    assert(at(w,1,{0,600}) && w.waypoints(1).empty());
}

static World trio() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",0,2});
    w.schedule(1,{3,"unit",0,4,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{4,"unit",12,-12,{2,5000,1,20,210}});
    w.add_deposit("gold",{-800,0},100,1,1);
    w.credit("gold",100);
    w.credit("stone",100);
    w.step();
    assert(w.queue_move({1,2,3},1000,0) && w.queue_move({1,2,3},1000,1000));
    return w;
}

static void any_direct_order_replaces_the_route() {
    auto w = trio();
    assert(w.move_group({1},0,-500));
    assert((w.waypoints(1) == Points{{0,-500}}));
    assert(w.move_to(1,0,-600) && w.waypoints(1).empty());
    assert(w.attack(2,4) && w.waypoints(2).empty());
    assert(w.gather(3,0) && w.waypoints(3).empty());
    w = trio();
    assert(w.build(3,"barracks",-400,800) && (w.waypoints(3) == Points{{-400,800}}));
    // The others carry on without it.
    assert((w.waypoints(1) == Points{{1000,0},{1000,1000}}));
    run(w,200);
    assert(at(w,1,{1000,1000},200) && at(w,2,{1000,1000},200));
}

static void part_of_a_group_can_extend_its_own_route() {
    auto w = trio();
    assert(w.queue_move({2,1},0,1000)); // Selection order does not matter
    assert((w.waypoints(1) == Points{{1000,0},{1000,1000},{0,1000}}));
    assert((w.waypoints(3) == Points{{1000,0},{1000,1000}}));
    run(w,300);
    assert(at(w,1,{0,1000},200) && at(w,2,{0,1000},200) && at(w,3,{1000,1000},300));
}

static void groups_survive_casualties() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",0,2,{1,1,20,20,210}});
    w.schedule(1,{3,"unit",2,3,{2,5000,50,20,210}});
    w.step();
    assert(w.queue_move({1,2},600,0) && w.queue_move({1,2},600,600));
    assert(w.attack(3,2,false));
    run(w,150);
    assert(!unit(w,2) && at(w,1,{600,600}));
    assert(w.waypoints(1).empty() && w.waypoints(2).empty());
}

// Unit 2 is fenced in, so it never reaches a stop. Unit 1 must still explore.
static void a_stuck_unit_does_not_hold_the_group() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",0,-10});
    w.step();
    assert(w.queue_move({1,2},600,0) && w.queue_move({1,2},600,600));
    for (auto p : {nav::Point{0,-800},{160,-840},{-160,-840},{200,-1000},{-200,-1000},
                   {0,-1200},{160,-1160},{-160,-1160}}) w.add_tree(p);
    run(w,220);
    assert(unit(w,2)->z100 < -850);
    assert(at(w,1,{600,600},100));
}

static void unreachable_points_are_skipped() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.step();
    for (int x=nav::west;x<=nav::east;x+=200) w.add_tree({x,-2000});
    assert(w.queue_move({1},600,0) && w.queue_move({1},0,-3000) && w.queue_move({1},600,600));
    run(w,150);
    assert(at(w,1,{600,600}) && w.waypoints(1).empty());
}

static void points_stay_on_the_map() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.step();
    assert(w.queue_move({1},99000,0) && w.queue_move({1},0,-99000));
    assert((w.waypoints(1) == Points{{nav::east,0},{0,-nav::limit}}));
}

static World town() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    w.schedule(1,{2,"palace",30,0,{2}});
    w.schedule(1,{3,"unit",0,-5});
    w.add_deposit("gold",{-1000,0},500,1,1);
    w.credit("gold",100);
    w.step();
    return w;
}

static void recruits_walk_to_the_flag() {
    auto w = town();
    assert(!w.sites().at(1).rally);
    assert(w.rally(1,800,500));
    assert((*w.sites().at(1).rally == nav::Point{800,500}));
    assert(!w.rally(2,800,500) && !w.rally(3,800,500) && !w.rally(99,0,0));
    assert(w.recruit(1,Role::Peasant) && w.recruit(1,Role::Peasant));
    run(w,66);
    assert((w.waypoints(4) == Points{{800,500}}));
    run(w,160);
    // The second recruit finds room next to the first.
    assert(at(w,4,{800,500},200) && at(w,5,{800,500},300));
    assert(w.clear_rally(1) && !w.sites().at(1).rally);
    assert(w.recruit(1,Role::Peasant));
    run(w,80);
    assert(at(w,6,{0,300}));
}

static void peasants_gather_at_a_flagged_deposit() {
    auto w = town();
    assert(w.rally(1,-1000,0) && w.recruit(1,Role::Peasant));
    run(w,180);
    assert(w.deposits()[0].inside.size() == 1 && w.idle_peasants(1).empty());
}

// A flag on blocked ground must not trap or lose the recruit.
static void flags_anywhere_are_safe() {
    auto w = town();
    for (int x=nav::west;x<=nav::east;x+=200) w.add_tree({x,-2000});
    assert(w.rally(1,0,-3000) && w.recruit(1,Role::Peasant));
    run(w,80);
    assert(unit(w,4) && at(w,4,{0,300}));
    assert(w.rally(1,99000,0) && (*w.sites().at(1).rally == nav::Point{nav::east,0}));
}

// T120: P sends a group back and forth until another order replaces it.
static bool reach(World& w, int id, nav::Point p, int ticks) {
    for (int i=0; i<ticks; ++i) {
        if (at(w,id,p,60)) return true;
        w.step();
    }
    return at(w,id,p,60);
}

static void patrols_go_back_and_forth() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.step();
    assert(!w.patrol({},600,0) && !w.patrol({9},600,0));
    assert(w.patrol({1},600,0));
    assert((w.waypoints(1) == Points{{600,0},{0,0}}));
    assert(reach(w,1,{600,0},80));
    assert(reach(w,1,{0,0},80));
    assert(reach(w,1,{600,0},80));
    assert(w.move_group({1},0,600));
    assert(reach(w,1,{0,600},80));
    run(w,80);
    assert(at(w,1,{0,600}) && w.waypoints(1).empty());
}

// T120: Ctrl+D destroys own units and buildings, never the Hero or the enemy's.
static void own_units_and_buildings_are_destroyed() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    auto hero = human_stats(Role::Hero);
    w.schedule(1,{2,"unit",0,4,hero});
    w.schedule(1,{3,"barracks",8,0,{1}});
    w.schedule(1,{4,"unit",-8,0,{2}});
    w.step();
    assert(w.destroy({2}) == 0 && w.destroy({4}) == 0 && w.destroy({99}) == 0);
    assert(w.destroy({1,2,3}) == 2);
    assert(!unit(w,1) && unit(w,2) && !unit(w,3) && unit(w,4) && !w.sites().contains(3));
}

int main() {
    patrols_go_back_and_forth();
    own_units_and_buildings_are_destroyed();
    recruits_walk_to_the_flag();
    peasants_gather_at_a_flagged_deposit();
    flags_anywhere_are_safe();
    points_stay_on_the_map();
    any_direct_order_replaces_the_route();
    part_of_a_group_can_extend_its_own_route();
    groups_survive_casualties();
    a_stuck_unit_does_not_hold_the_group();
    unreachable_points_are_skipped();
    units_visit_queued_points_in_order();
}
