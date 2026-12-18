#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) { for (int i=0;i<ticks;++i) w.step(); }

// Ground is unseen, then visible in sight of a unit, then explored once it leaves.
static void scouting_reveals_then_remembers_ground() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0});
    assert(w.sight(1,{0,0}) == Sight::Unseen);
    w.step();
    assert(w.sight(1,{0,0}) == Sight::Visible);
    assert(w.sight(1,{900,0}) == Sight::Visible);
    assert(w.sight(1,{1200,0}) == Sight::Unseen);
    assert(w.sight(2,{0,0}) == Sight::Unseen);
    assert(w.move_to(1,2000,0));
    run(w,200);
    assert(w.sight(1,{2000,0}) == Sight::Visible);
    assert(w.sight(1,{0,0}) == Sight::Explored);
    assert(w.sight(1,{-1200,0}) == Sight::Unseen);
    assert(w.sight(1,{3600,3600}) == Sight::Unseen);
    w.reset();
    w.enable_fog();
    assert(w.sight(1,{0,0}) == Sight::Unseen);
}

static void sandbox_worlds_have_no_fog() {
    World w;
    w.step();
    assert(w.sight(1,{3600,-3600}) == Sight::Visible);
}

static const Sighting* spot(const std::vector<Sighting>& view, int id) {
    for (const auto& s : view) if (s.entity.id == id) return &s;
    return nullptr;
}

// Live enemies vanish in the fog. Buildings stay as they were last seen.
static void fog_hides_units_and_remembers_buildings() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",20,5,{2}});
    w.schedule(1,{3,"palace",20,0,{2}});
    w.credit("gold",300,2);
    w.credit("stone",100,2);
    w.step();
    auto view = w.view(1);
    assert(spot(view,1) && spot(view,1)->visible);
    assert(!spot(view,2) && !spot(view,3));
    assert(!spot(w.view(2),1) && spot(w.view(2),3));

    assert(w.move_to(1,1300,0));
    run(w,100);
    view = w.view(1);
    assert(spot(view,2) && spot(view,2)->visible);
    assert(spot(view,3) && spot(view,3)->visible && spot(view,3)->entity.hp == 500);

    assert(w.move_to(1,-1000,0));
    run(w,200);
    assert(w.upgrade(3,2));
    run(w,160);
    view = w.view(1);
    assert(!spot(view,2));
    assert(spot(view,3) && !spot(view,3)->visible);
    assert(spot(view,3)->entity.hp == 500);

    assert(w.move_to(1,1300,0));
    run(w,200);
    view = w.view(1);
    assert(spot(view,3)->visible && spot(view,3)->entity.hp == 600);
}

static void destroyed_buildings_are_forgotten() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0,{1,150,600,20,210}});
    w.schedule(1,{2,"palace",6,0,{2}});
    w.step();
    assert(spot(w.view(1),2) && w.attack(1,2));
    run(w,100);
    assert(w.sites().empty() && !spot(w.view(1),2));
}

static const Entity& unit(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return e;
    assert(false);
    return w.snapshot().front();
}

static void hidden_enemies_cannot_be_targeted() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",20,0,{2}});
    w.schedule(1,{3,"palace",20,5,{2}});
    w.step();
    assert(!w.attack(1,2) && !w.attack(1,3));
    assert(w.move_to(1,1300,0));
    run(w,100);
    assert(w.attack(1,2));
    assert(w.move_to(1,-1000,0));
    run(w,200);
    assert(!w.attack(1,2) && w.attack(1,3));
}

// A pursuer walks to where its team last saw the target, then gives up.
static void pursuit_ends_where_the_target_was_lost() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",18,0,{2}});
    w.schedule(1,{3,"unit",9,2}); // Spotter
    w.step();
    assert(w.attack(1,2));
    assert(w.move_to(3,0,1500));
    run(w,25);
    assert(!spot(w.view(1),2));
    assert(w.move_to(2,1800,-3500));
    run(w,400);
    assert(unit(w,2).z100 == -3500);
    assert(unit(w,1).x100 == 1800 && unit(w,1).z100 == 0);
}

// The hidden enemy is nearer, but only the spotted one can be engaged.
static void aggressive_units_ignore_unseen_enemies() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",0,11,{2}});
    w.step();
    assert(w.stance(1,true));
    run(w,50);
    assert(unit(w,1).x100 == 0 && unit(w,1).z100 == 0);
    w.schedule(w.tick()+1,{3,"unit",15,-2}); // Spotter
    w.schedule(w.tick()+1,{4,"unit",11,-3,{2}});
    run(w,20);
    assert(unit(w,1).x100 > 100);
}

// Red knows where blue started, not where blue went. It has to search.
static void red_searches_for_hidden_enemies() {
    World w;
    w.enable_fog();
    w.start_match(300);
    w.schedule(1,{1,"unit",-20,0,{1,10,1,20,210}});
    w.schedule(1,{2,"unit",20,0,{2}});
    w.step();
    assert(w.move_to(1,-2000,3000));
    run(w,400);
    assert(unit(w,2).x100 < 1000 && unit(w,2).z100 == 0);
    for (int i=0; i<40000 && w.outcome() == "playing"; ++i) w.step(); // A 216-unit map to search
    assert(w.outcome() == "defeat");
}

static void sites_need_explored_ground() {
    World w;
    w.enable_fog();
    w.credit("gold",100);
    w.credit("stone",100);
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.step();
    assert(!w.can_build(1,"barracks",2000,0));
    assert(w.can_build(1,"barracks",500,0));
    assert(w.move_to(1,2000,0));
    run(w,200);
    assert(w.can_build(1,"barracks",500,0));
}

static void every_team_has_its_own_sight() {
    World w;
    w.enable_fog();
    assert(w.sight(3,{0,0}) == Sight::Unseen);
    w.schedule(1,{1,"unit",0,0,{3}});
    w.schedule(1,{2,"unit",5,0});
    w.schedule(1,{4,"unit",30,0});
    w.step();
    assert(w.sight(3,{0,0}) == Sight::Visible);
    assert(w.attack(1,2) && !w.attack(1,4));
}

static void mixed_march_keeps_individual_pace() {
    World w;
    w.schedule(1,{1,"unit",0,-2,human_stats(Role::Catapult)});
    w.schedule(1,{2,"unit",0,2,human_stats(Role::Mercenary)});
    w.step();
    assert(w.move_group({1,2},2400,0));
    run(w,30);
    assert(w.snapshot()[0].x100 < 350 && w.snapshot()[1].x100 > 480);
}

static void scouts_reveal_different_distances() {
    for (auto [role,radius] : {std::pair{Role::Knight,9}, {Role::Peasant,10},
            {Role::Catapult,12}, {Role::Dragon,14}, {Role::Eagle,16}}) {
        World w;
        w.enable_fog();
        w.schedule(1,{1,"unit",0,0,human_stats(role)});
        w.step();
        assert(w.sight(1,{radius*100-50,0}) == Sight::Visible);
        assert(w.sight(1,{radius*100+50,0}) == Sight::Unseen);
    }
}

int main() {
    scouts_reveal_different_distances();
    mixed_march_keeps_individual_pace();
    every_team_has_its_own_sight();
    sites_need_explored_ground();
    aggressive_units_ignore_unseen_enemies();
    red_searches_for_hidden_enemies();
    hidden_enemies_cannot_be_targeted();
    pursuit_ends_where_the_target_was_lost();
    fog_hides_units_and_remembers_buildings();
    destroyed_buildings_are_forgotten();
    scouting_reveals_then_remembers_ground();
    sandbox_worlds_have_no_fog();
}
