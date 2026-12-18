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


static int e_hp(const World& w, int id) { return unit(w,id)->hp; }
static int e_max(const World& w, int id) { return unit(w,id)->stats.max_hp; }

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
    // The mine fills x -10 to -6 (T106); a Peasant goes in from x -4.4.
    assert(w.queue_move({1},-100,0) && w.queue_gather({1},0) && !w.queue_gather({2},0));
    run(w,20);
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


static Stats as(Role role, int team = 1) {
    auto stats = human_stats(role);
    stats.team = team;
    return stats;
}

// T104: Shift + right-click a point, a spell key, another point. The mage
// walks, casts where the first walk ends, then walks on.
static void move_cast_move() {
    World w;
    w.schedule(1,{1,"unit",0,0,as(Role::RedMage)});
    w.schedule(1,{2,"unit",-30,0,as(Role::Knight,2)}); // Stands near the first stop
    w.step();
    assert(w.queue_move({1},-2600,0) && w.queue_cast({1},"RING",0,0) && w.queue_move({1},-2600,1200));
    run(w,30);
    assert(w.mana(1) == mana_max && unit(w,2)->hp == unit(w,2)->stats.max_hp);
    for (int i=0; i<400 && w.mana(1) == mana_max; ++i) w.step();
    assert(near(w,1,{-2600,0},200) && w.mana(1) < mana_max);
    run(w,2);
    assert(unit(w,2)->hp < unit(w,2)->stats.max_hp);
    run(w,200);
    assert(near(w,1,{-2600,1200}) && w.waypoints(1).empty());
}

// Without mana the queued spell is skipped and the walk goes on.
static void a_spell_without_mana_is_skipped() {
    World w;
    w.schedule(1,{1,"unit",0,0,as(Role::RedMage)});
    w.schedule(1,{2,"unit",3,3,as(Role::Knight,2)});
    w.step();
    assert(w.cast(1,"RING")); // 10 mana left
    assert(w.queue_move({1},0,600) && w.queue_cast({1},"RING",0,0) && w.queue_move({1},0,1200));
    assert(!w.queue_cast({1},"HEAL",0,0)); // No White Mage among them
    run(w,200);
    assert(near(w,1,{0,1200}) && w.mana(1) > 10);
}

// In a mixed group only one mage of the spell's type casts: the closest to the
// target that has the mana.
static void one_caster_of_the_type() {
    World w;
    w.schedule(1,{1,"unit",0,0,as(Role::RedMage)});
    w.schedule(1,{2,"unit",5,0,as(Role::RedMage)});
    w.schedule(1,{3,"unit",0,5,as(Role::WhiteMage)});
    w.schedule(1,{4,"unit",3,0,as(Role::Knight,2)});
    w.step();
    assert(w.cast_one({1,2,3},"RING",{800,0}) == 2);
    assert(w.mana(2) == mana_max-30 && w.mana(1) == mana_max && w.mana(3) == mana_max);
    run(w,2);
    // Mage 2 is short of mana now: mage 1 casts, though farther away.
    assert(w.cast_one({1,2,3},"RING",{800,0}) == 1);
    assert(w.cast_one({1,2,3},"RING",{800,0}) == 0);
    assert(w.cast_one({3},"RING",{800,0}) == 0);
}

// Shift + a point, the convert key, another point: the Hero converts where
// the first walk ends, then walks on.
static void move_convert_move() {
    World w;
    w.schedule(1,{1,"unit",0,0,as(Role::Hero)});
    w.add_deposit("gold",{-3000,0},500);
    w.step();
    assert(w.queue_move({1},-2700,0) && w.queue_convert_here({1}) && w.queue_move({1},-2700,1500));
    assert(!w.queue_convert_here({}));
    for (int i=0; i<300 && !w.converting(1); ++i) w.step();
    assert(w.converting(1) && near(w,1,{-2700,0},100));
    for (int i=0; i<400 && w.converting(1); ++i) w.step();
    assert(w.deposits()[0].team == 1);
    run(w,200);
    assert(near(w,1,{-2700,1500}));
}

// Peasants and the Hero repair a damaged building of their own, for free.
// Nothing to repair at full health; the work ends when it is full.
static void repair_a_building() {
    auto w = camp();
    w.schedule(w.tick()+1,{20,"barracks",6,0,Stats{1}});
    w.schedule(w.tick()+1,{21,"unit",0,3,as(Role::Hero)});
    w.step();
    assert(!w.repair_group({1},20));
    w.wound(20,100);
    const int hurt = e_hp(w,20);
    assert(!w.repair_group({2},20) && !w.repair_group({1},3));
    const auto stone = w.balance("stone");
    assert(w.repair_group({1,21},20) && w.repairing(1) && w.repairing(21));
    run(w,60);
    assert(e_hp(w,20) > hurt && e_hp(w,20) < hurt+100);
    run(w,200);
    assert(e_hp(w,20) == e_max(w,20) && !w.repairing(1) && !w.repairing(21));
    assert(w.balance("stone") == stone && w.idle_peasants(1).size() == 1);
}

// Repair queues like any order: walk, repair, walk on.
static void move_repair_move() {
    auto w = camp();
    w.schedule(w.tick()+1,{20,"barracks",6,0,Stats{1}});
    w.step();
    w.wound(20,40);
    assert(w.queue_move({1},0,800) && w.queue_repair({1},20) && w.queue_move({1},0,-900));
    run(w,40);
    assert(!w.repairing(1));
    for (int i=0; i<200 && !w.repairing(1); ++i) w.step();
    assert(w.repairing(1));
    run(w,300);
    assert(near(w,1,{0,-900}) && e_hp(w,20) == e_max(w,20));
}

int main() {
    move_cast_move();
    a_spell_without_mana_is_skipped();
    one_caster_of_the_type();
    move_convert_move();
    repair_a_building();
    move_repair_move();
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
