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
    for (auto kind : {"gold","metal","crystal","stone"}) w.credit(kind,3000,team);
}

static int count(const World& w, Role role, int team) {
    return int(std::count_if(w.snapshot().begin(),w.snapshot().end(),[&](const Entity& e) {
        return e.type == "unit" && e.stats.role == role && e.stats.team == team;
    }));
}

// Blue Hero 1 beside a neutral Dragon Temple 2, an Elemental Temple 3 far off.
static World field() {
    World w;
    w.schedule(1,{1,"unit",0,0,on(Role::Hero,1)});
    w.schedule(1,{2,"dragon temple",5,0,{0}});
    w.schedule(1,{3,"elemental temple",-40,0,{0}});
    w.schedule(1,{4,"palace",-60,30,{1}});
    w.step();
    fund(w,1);
    fund(w,2);
    return w;
}

// The four temples come from Building.cfg with 600 hits and armor 4. Nobody
// may build one.
static void temple_records() {
    for (auto kind : {"celestial temple","dragon temple","elemental temple","infernal temple"}) {
        const auto* type = building_type(kind);
        assert(type && type->hits == 600 && type->piercing == 4 && type->slashing == 4 && temple(kind));
    }
    assert(!temple("palace"));
    auto w = field();
    w.schedule(2,{9,"unit",-50,30,on(Role::Peasant,1)});
    w.step();
    assert(!w.can_build(9,"dragon temple",-50,20));
}

// A Hero converts a neutral temple like a mine, in the same time.
static void hero_converts() {
    auto w = field();
    const int hp = look(w,2)->hp;
    assert(look(w,2)->stats.team == 0 && w.convertible(1) == 1);
    assert(w.convert(1));
    run(w,conversion_ticks-1);
    assert(look(w,2)->stats.team == 0);
    run(w,2);
    assert(look(w,2)->stats.team == 1 && look(w,2)->hp == hp);
    assert(look(w,3)->stats.team == 0); // Out of reach
}

// A Palace converts a temple in its reach.
static void palace_converts() {
    World w;
    w.schedule(1,{1,"palace",0,0,{1}});
    w.schedule(1,{2,"infernal temple",9,0,{0}});
    w.step();
    assert(w.convert(1));
    run(w,2*conversion_ticks+1);
    assert(look(w,2)->stats.team == 1);
}

// The owner trains the temple's creatures at the reference prices, whatever
// its race; another temple's creatures are refused.
static void owner_trains() {
    auto w = field();
    w.races[1] = "Dwarf";
    assert(!w.recruit(2,Role::Dragon));
    w.convert(1);
    run(w,conversion_ticks+1);
    assert(w.usable(2) && w.missing(Role::Dragon,1,2).empty());
    const auto gold = w.balance("gold"), crystal = w.balance("crystal");
    assert(w.recruit(2,Role::Dragon));
    assert(w.balance("gold") == gold-1000 && w.balance("crystal") == crystal-1000);
    assert(!w.recruit(2,Role::Archon));
    run(w,compressed(360)+2);
    assert(count(w,Role::Dragon,1) == 1);

    const auto* fire = recruit_type(Role::FireElemental,"elemental temple");
    assert(fire && fire->price.metal == 100 && fire->price.crystal == 250);
    assert(recruit_type(Role::Archon,"celestial temple")->price.gold == 600);
    assert(recruit_type(Role::Daemon,"infernal temple")->price.metal == 550);
    assert(recruit_type(Role::EarthElemental,"elemental temple")->price.stone == 300);
    assert(recruit_type(Role::Dragon,"eyrie")->level == 3);
    assert(terrifies(Role::AirElemental) && !terrifies(Role::Archon));
    assert(human_stats(Role::Daemon).max_hp == 240 && human_stats(Role::FireElemental).missile);
}

// Converting a temple takes it from its owner and cancels its queue.
static void enemy_reconverts() {
    auto w = field();
    w.convert(1);
    run(w,conversion_ticks+1);
    assert(w.recruit(2,Role::Dragon));
    w.schedule(w.tick()+1,{8,"unit",10,0,on(Role::Hero,2)});
    run(w,1);
    assert(w.move_to(1,-3000,0));
    run(w,40);
    assert(w.convert(8,-1,2));
    run(w,conversion_ticks+1);
    assert(look(w,2)->stats.team == 2 && w.sites().at(2).queued() == 0);
    assert(w.recruit(2,Role::Dragon,2));
}

// A destroyed temple stays a ruin and comes back neutral after the mine time.
static void ruin_returns() {
    auto w = field();
    w.convert(1);
    run(w,conversion_ticks+1);
    w.schedule(w.tick()+1,{8,"unit",9,3,on(Role::Knight,2)});
    run(w,1);
    assert(w.attack(8,2));
    w.wound(2,600);
    for (int i=0; i<400 && look(w,2); ++i) w.step();
    assert(!look(w,2));
    assert(w.ruins().size() == 1 && w.ruins().front().kind == "dragon temple");
    run(w,Deposit::rebuild_ticks-2);
    assert(w.ruins().size() == 1);
    run(w,2);
    assert(w.ruins().empty());
    const Entity* back = nullptr;
    for (const auto& e : w.snapshot()) if (e.type == "dragon temple") back = &e;
    // Where it stood: on the grid, the 2x2 temple asked for at 5 is centered at 6.
    assert(back && back->stats.team == 0 && back->hp == 600 && back->x100 == 600 && back->z100 == 0);
    assert(w.sites().contains(back->id));
}

// Neutral temples are not attacked on their own.
static void left_alone() {
    World w;
    auto knight = on(Role::Knight,1);
    w.schedule(1,{1,"unit",0,0,knight});
    w.schedule(1,{2,"dragon temple",4,0,{0}});
    w.step();
    w.stance(1,true);
    run(w,100);
    assert(look(w,2)->hp == 600);
}

// Red's Hero walks to a temple it has explored, converts it and trains there.
static void red_uses_temples() {
    World w;
    w.enable_fog();
    w.schedule(1,{1,"palace",-80,0,{1}});
    w.schedule(1,{2,"unit",-78,4,on(Role::Peasant,1)});
    w.schedule(1,{3,"palace",80,0,{2}});
    w.schedule(1,{4,"unit",78,4,on(Role::Peasant,2)});
    w.schedule(1,{5,"unit",72,0,on(Role::Hero,2)});
    w.schedule(1,{6,"celestial temple",50,12,{0}});
    w.schedule(1,{7,"unit",52,4,on(Role::Pikeman,2)}); // Sees the temple
    w.step();
    fund(w,2);
    w.start_match(100000);
    int temple_team = 0;
    for (int i=0; i<3000 && !temple_team; ++i) {
        w.step();
        temple_team = look(w,6)->stats.team;
    }
    assert(temple_team == 2);
    fund(w,2);
    bool trained = false;
    for (int i=0; i<compressed(120)+400 && !trained; ++i) {
        w.step();
        trained = count(w,Role::Archon,2) > 0 || w.sites().at(6).queued();
    }
    assert(trained);
}

int main() {
    temple_records();
    hero_converts();
    palace_converts();
    owner_trains();
    enemy_reconverts();
    ruin_returns();
    left_alone();
    red_uses_temples();
}
