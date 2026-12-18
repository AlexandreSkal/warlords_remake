#include "world.hpp"
#include <cassert>

// Expected numbers come from WBC2. See reverse-engineering/notes/gameplay.md.
static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static Entity person(int id, int x, int z, Role role, int team = 1) {
    auto stats = human_stats(role);
    stats.team = team;
    return {id,"unit",x,z,stats};
}

static void owned_mines_pay_by_level() {
    World w;
    w.add_deposit("stone",{-1000,0},1000,1,1);
    w.add_deposit("metal",{0,0},1000,2,1);
    w.add_deposit("gold",{1000,0},1000,3,1);
    w.add_deposit("crystal",{2000,0},1000,3);
    run(w,200); // Ten seconds
    assert(w.balance("stone") == 5 && w.balance("metal") == 10 && w.balance("gold") == 20);
    assert(w.balance("crystal") == 0); // Neutral
    assert(w.deposits()[2].left == 980 && w.deposits()[3].left == 1000);
}

static void peasants_inside_raise_the_income() {
    World w;
    w.add_deposit("gold",{0,0},1000,3,1);
    w.add_deposit("gold",{0,2000},1000,3);
    for (int i=0; i<9; ++i) w.schedule(1,person(i+1,-8+2*i,-5,Role::Peasant));
    w.schedule(1,person(20,-5,0,Role::Knight));
    w.step();
    assert(!w.gather(20,0) && !w.gather(1,1)); // Not a Peasant, not our mine
    int accepted = 0;
    for (int i=1; i<=9; ++i) accepted += w.gather(i,0);
    assert(accepted == 8 && !w.gather(9,0));
    run(w,300);
    assert(w.deposits()[0].inside.size() == 8);
    assert(w.snapshot().size() == 2); // The ninth Peasant and the Knight
    assert(!w.move_to(1,500,500) && w.idle_peasants(1) == std::vector<int>{9});
    const auto before = w.balance("gold");
    run(w,200);
    assert(w.balance("gold") - before == 40); // 20 from the mine, 2.5 from each
}

static void an_empty_mine_frees_its_peasants() {
    World w;
    w.add_deposit("gold",{0,0},13,3,1);
    w.schedule(1,person(1,-2,0,Role::Peasant));
    w.schedule(1,person(2,2,0,Role::Peasant));
    w.step();
    assert(w.gather(1,0) && w.gather(2,0));
    run(w,30);
    assert(w.snapshot().empty());
    run(w,200);
    assert(w.deposits()[0].left == 0);
    auto before = w.balance("gold");
    run(w,200);
    assert(w.balance("gold") == before+5);
    assert(w.snapshot().size() == 2 && w.idle_peasants(1).size() == 2);
    auto a = w.snapshot()[0], b = w.snapshot()[1];
    assert(nav::square(a.x100-b.x100)+nav::square(a.z100-b.z100) >= 110*110);
    assert(!w.gather(1,0) && w.move_to(1,0,500));
}

static void a_hero_converts_every_mine_in_reach() {
    World w;
    w.schedule(1,person(1,0,0,Role::Hero));
    w.schedule(1,person(2,0,-3,Role::Knight));
    w.add_deposit("gold",{500,0},1000,3);
    w.add_deposit("stone",{-500,500},1000,2);
    w.add_deposit("metal",{2000,0},1000,3);
    w.step();
    assert(!w.convert(2) && !w.convert(1,0,2) && !w.convert(1,9));
    assert(w.conversion(1) == 0 && w.convert(1));
    run(w,100);
    assert(w.conversion(1) == 50 && w.deposits()[0].team == 0);
    run(w,100);
    assert(w.deposits()[0].team == 1 && w.deposits()[1].team == 1 && w.deposits()[2].team == 0);
    assert(w.conversion(1) == 0 && !w.convert(1)); // Nothing left in reach
    // Naming a distant mine walks there first.
    assert(w.convert(1,2));
    run(w,60);
    assert(w.conversion(1) == 0 && w.deposits()[2].team == 0);
    run(w,400);
    assert(w.deposits()[2].team == 1);
}

static void a_new_order_stops_the_conversion() {
    World w;
    w.schedule(1,person(1,0,0,Role::Hero));
    w.schedule(1,person(2,0,9,Role::Knight,2));
    w.add_deposit("gold",{500,0},1000,3);
    w.step();
    for (int order=0; order<3; ++order) {
        assert(w.convert(1));
        run(w,150);
        assert(order == 0 ? w.move_to(1,0,100) : order == 1 ? w.move_group({1},0,0) : w.attack(1,2));
        run(w,60);
        assert(w.conversion(1) == 0 && w.deposits()[0].team == 0);
    }
}

static void mines_change_hands_and_lose_their_workers() {
    World w;
    w.schedule(1,person(1,-3,0,Role::Peasant));
    w.schedule(1,person(2,8,0,Role::Hero,2));
    w.schedule(1,person(3,-6,4,Role::Peasant));
    w.add_deposit("gold",{0,0},1000,3,1);
    w.step();
    assert(w.gather(1,0));
    run(w,60);
    assert(w.deposits()[0].inside.size() == 1 && w.convert(2,-1,2));
    run(w,190);
    assert(w.gather(3,0)); // Still on the way when the mine falls
    run(w,10);
    assert(w.deposits()[0].team == 2 && w.deposits()[0].inside.empty());
    run(w,100);
    assert(w.snapshot().size() == 2 && w.idle_peasants(1) == std::vector<int>{3});
}

static void the_palace_converts_more_slowly() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    w.add_deposit("gold",{700,0},1000,2);
    w.credit("gold",100);
    w.credit("stone",100);
    w.step();
    assert(w.recruit(1,Role::Peasant) && !w.convert(1)); // Busy
    run(w,70);
    assert(w.convert(1) && !w.recruit(1,Role::Peasant) && !w.upgrade(1));
    run(w,399);
    assert(w.deposits()[0].team == 0);
    w.step();
    assert(w.deposits()[0].team == 1 && w.recruit(1,Role::Peasant));
}

static void conversions_can_be_chained() {
    World w;
    w.schedule(1,person(1,0,0,Role::Hero));
    w.add_deposit("gold",{500,0},1000,3);
    w.add_deposit("stone",{2500,0},1000,3);
    w.step();
    assert(w.convert(1,0) && w.queue_convert({1},1) && w.queue_move({1},2000,1000));
    assert(w.waypoints(1).size() == 3);
    run(w,900);
    assert(w.deposits()[0].team == 1 && w.deposits()[1].team == 1);
    assert(w.snapshot()[0].x100 == 2000 && w.snapshot()[0].z100 == 1000);
}

static void entering_a_mine_ends_every_pursuit() {
    World w;
    w.schedule(1,person(1,-4,0,Role::Peasant));
    w.schedule(1,person(2,-12,0,Role::Knight,2));
    w.add_deposit("gold",{0,0},1000,3,1);
    w.step();
    assert(w.gather(1,0) && w.attack(2,1));
    run(w,200);
    assert(w.deposits()[0].inside.size() == 1 && w.snapshot().size() == 1);
}

static void hidden_mines_must_be_explored_first() {
    World w;
    w.enable_fog();
    w.schedule(1,person(1,0,0,Role::Hero));
    w.add_deposit("gold",{2500,0},1000,3);
    w.step();
    assert(!w.convert(1,0) && !w.queue_convert({1},0));
    assert(w.move_to(1,1800,0));
    run(w,150);
    assert(w.convert(1,0));
    run(w,250);
    assert(w.deposits()[0].team == 1 && w.move_to(1,-1800,0));
    run(w,300);
    assert(w.sight(1,{2500,0}) == Sight::Visible); // An owned mine keeps watch
}

static void a_tower_and_a_mine_cannot_share_a_unit() {
    World w;
    w.schedule(1,person(1,-3,0,Role::Peasant));
    w.schedule(1,person(2,0,4,Role::Hero));
    w.schedule(1,person(3,3,4,Role::Peasant));
    w.add_deposit("gold",{650,0},1000,3); // Within the Hero's 8 units
    w.credit("gold",350);
    w.credit("stone",250);
    w.step();
    assert(w.build(1,"tower",0,0));
    const int tower = w.snapshot().back().id;
    run(w,260);
    assert(!w.sites().at(tower).construction);
    // Going into the tower gives up the conversion.
    assert(w.convert(2) && w.garrison({2},tower) && !w.converting(2));
    run(w,300);
    assert(w.deposits()[0].team == 0 && w.sites().at(tower).crew.size() == 1);
    assert(w.unload(tower));
    // Converting gives up the walk to the tower.
    assert(w.garrison({2},tower) && w.convert(2));
    run(w,300);
    assert(w.deposits()[0].team == 1 && w.sites().at(tower).crew.empty());
    // The last order also wins for a Peasant.
    assert(w.garrison({3},tower) && w.gather(3,0));
    run(w,200);
    assert(w.deposits()[0].inside.size() == 1 && w.sites().at(tower).crew.empty());
}

static void red_remembers_neutral_mines_until_scouted_again() {
    World w;
    w.enable_fog();
    w.schedule(1,person(1,29,0,Role::Hero));
    w.schedule(1,person(2,0,0,Role::Hero,2));
    w.schedule(1,person(3,18,0,Role::Knight,2));
    w.add_deposit("stone",{2500,0},1000);
    w.step();
    assert(w.sight(2,{2500,0}) == Sight::Visible);
    assert(w.move_to(3,0,300));
    run(w,20);
    assert(w.sight(2,{2500,0}) == Sight::Explored);
    assert(w.convert(1));
    run(w,210);
    assert(w.deposits()[0].team == 1);
    w.start_match(9000);
    run(w,10);
    assert(w.converting(2));
}

// Blue empties a mine that red saw full. Red finds out by going there.
static void red_learns_of_an_empty_mine_on_sight() {
    World w;
    w.enable_fog();
    // The stone mine fills x 24 to 28 (T106), so the Hero stands at 29.
    w.schedule(1,person(1,29,0,Role::Hero));
    w.schedule(1,person(2,0,0,Role::Hero,2));
    w.add_deposit("gold",{2200,0},1000,3,2);
    w.add_deposit("stone",{2500,0},10,3);
    w.step();
    assert(w.sight(2,{2500,0}) == Sight::Visible);
    // Take the watching mine as well, so that red loses sight of both.
    assert(w.convert(1));
    run(w,400);
    assert(w.deposits()[1].left == 0 && w.sight(2,{2500,0}) == Sight::Explored);
    auto camp = w;
    camp.start_match(9000);
    run(camp,10);
    assert(camp.converting(2));
    assert(w.convert(2,1,2) && w.converting(2));
    assert(w.queue_convert({2},1,2));
    run(w,250);
    assert(w.sight(2,{2500,0}) == Sight::Visible);
    assert(w.convert(2,1,2));
}

// A dry mine still has value.
static void a_dry_mine_can_change_hands() {
    World w;
    w.enable_fog();
    w.schedule(1,person(1,29,0,Role::Hero));
    w.schedule(1,person(2,17,0,Role::Hero,2));
    w.add_deposit("stone",{2500,0},10,3);
    w.step();
    assert(w.move_to(2,-500,0) && w.convert(1));
    run(w,400);
    assert(w.deposits()[0].left == 0 && w.sight(2,{2500,0}) == Sight::Explored);
    assert(w.convert(2,0,2));
    int ticks = 0;
    while (w.converting(2) && ++ticks < 600) w.step();
    assert(w.deposits()[0].team == 2 && w.deposits()[0].left == 0);
}

static void a_full_wallet_preserves_stock() {
    World w;
    w.add_deposit("gold",{0,0},8000,2,1);
    w.credit("gold",999);
    run(w,80);
    assert(w.balance("gold")==1000 && w.deposits()[0].left==7999);
    w.schedule(81,{1,"palace",5,0});
    w.credit("stone",100);
    w.step();
    assert(w.upgrade(1));
    run(w,20000);
    assert(w.level(1)==2 && w.balance("gold")==1500 && w.deposits()[0].left==7199);
}

static void razing_rewards_the_destroyer() {
    for (int level : {1,2,3}) {
        World w;
        w.add_deposit("gold",{0,0},2000,level,1);
        auto attacker = person(1,-2,0,Role::Knight,2);
        attacker.stats.damage=100;
        attacker.stats.period=1;
        w.schedule(1,attacker);
        w.schedule(1,person(2,2,0,Role::Peasant));
        w.step();
        assert(w.gather(2,0));
        w.step();
        assert(w.deposits()[0].inside.size()==1);
        assert(w.attack_mine(1,0,2));
        run(w,level+2);
        assert(w.deposits()[0].hp==100);
        w.step();
        int reward = level==1 ? 75 : level==2 ? 150 : 300;
        assert(w.balance("gold",2)==reward && w.deposits()[0].left==2000-2*reward);
        assert(w.deposits()[0].inside.empty() && w.snapshot().size()==1);
        assert(!w.attack_mine(1,0,2));
    }
}

static void ruins_return_only_with_stock() {
    for (int amount : {0,20,150,151}) {
        World w;
        auto hero = person(1,-2,0,Role::Hero);
        hero.stats.damage = 500;
        w.schedule(1,hero);
        w.add_deposit("stone",{0,0},amount,1,1);
        w.step();
        assert(w.attack_mine(1,0));
        w.step();
        const auto& mine = w.deposits()[0];
        assert(mine.team==0 && !mine.hp && w.balance("stone")==std::min(75,amount));
        assert(!w.attack_mine(1,0) && !w.convert(1) && !w.vacancies(0));
        assert(w.move_to(1,0,0)==(amount<=150));
        run(w,4799);
        assert(!mine.hp && !w.convert(1));
        w.step();
        assert(mine.hp==(amount>150 ? 400 : 0));
        assert(mine.left==std::max(0,amount-150) && w.convert(1)==(amount>150));
    }
}

static void an_unseen_rebuild_stays_unknown() {
    World w;
    w.enable_fog();
    auto red = person(1,-2,0,Role::Hero,2);
    red.stats.damage=600;
    w.schedule(1,red);
    w.add_deposit("gold",{0,0},1000);
    w.step();
    assert(w.attack_mine(1,0,2));
    w.step();
    assert(w.move_to(1,-2000,0));
    run(w,4800);
    assert(w.deposits()[0].hp==400 && !w.convert(1,0,2));
    assert(w.move_to(1,-300,0));
    run(w,200);
    assert(w.convert(1,0,2));
}

static void multiple_attackers_share_the_approach() {
    World w;
    w.add_deposit("gold",{0,0},1000);
    for(int i=1;i<=3;++i) w.schedule(1,person(i,-6-i,2*i-4,Role::Knight));
    w.step();
    for(int i=1;i<=3;++i) assert(w.attack_mine(i,0));
    run(w,180);
    assert(!w.deposits()[0].hp);
}

static void hidden_ruins_do_not_change_the_preview() {
    World w;
    w.enable_fog();
    w.credit("gold",100);
    w.credit("stone",100);
    w.schedule(1,person(1,-5,0,Role::Peasant));
    auto enemy = person(2,5,0,Role::Squire,2);
    enemy.stats.damage=500;
    w.schedule(1,enemy);
    w.add_deposit("gold",{0,0},10);
    w.step();
    assert(w.move_to(1,-1800,0));
    run(w,150);
    assert(w.sight(1,{0,0})==Sight::Explored && !w.can_build(1,"barracks",0,0));
    assert(w.attack_mine(2,0,2));
    run(w,40);
    assert(!w.deposits()[0].present() && !w.can_build(1,"barracks",0,0));
    assert(!w.build(1,"barracks",0,0));
    assert(w.move_to(1,-500,0));
    run(w,150);
    assert(w.can_build(1,"barracks",0,0) && w.build(1,"barracks",0,0));
}

static void a_hidden_loss_does_not_stop_the_march() {
    for (int team : {1,2}) {
        World w;
        w.enable_fog();
        w.add_deposit("gold",{0,0},50);
        w.schedule(1,person(1,-28,0,Role::Knight,team));
        w.schedule(1,person(2,0,8,Role::Knight,team));
        auto enemy = person(3,2,0,Role::Knight,3-team);
        enemy.stats.damage = 600;
        w.schedule(1,enemy);
        w.step();
        assert(w.attack_mine(1,0,team) && w.move_to(2,0,2000));
        run(w,20);
        assert(w.sight(team,{0,0})==Sight::Explored);
        auto intact = w;
        assert(w.attack_mine(3,0,3-team));
        run(w,70);
        run(intact,70);
        assert(!w.deposits()[0].present() && w.sight(team,{0,0})==Sight::Explored);
        assert(w.snapshot()[0].x100 == intact.snapshot()[0].x100);
        run(w,120);
        assert(w.sight(team,{0,0})==Sight::Visible && w.snapshot()[0].x100 < -600);
    }
}

// A right-click on an enemy mine sends the whole group, or adds it after their orders.
static void a_group_attacks_an_enemy_mine() {
    World w;
    w.add_deposit("gold",{0,0},1000,1,2);
    w.add_deposit("gold",{0,3000},1000,1,2);
    for(int i=1;i<=2;++i) w.schedule(1,person(i,-8,2*i-3,Role::Knight));
    w.schedule(1,person(3,-6,-6,Role::Knight,2));
    w.step();
    assert(!w.attack_mine_group({3},0) && !w.attack_mine_group({1,2},5));
    assert(w.attack_mine_group({1,2},0));
    run(w,200);
    assert(!w.deposits()[0].hp && w.deposits()[1].hp==400);
    // Shift: walk past the second mine first, then raze it.
    assert(w.move_group({1,2},1000,2000));
    assert(w.queue_attack_mine({1,2},1));
    run(w,30);
    assert(w.deposits()[1].hp==400);
    run(w,600);
    assert(!w.deposits()[1].hp);
}

int main() {
    a_group_attacks_an_enemy_mine();
    a_hidden_loss_does_not_stop_the_march();
    hidden_ruins_do_not_change_the_preview();
    an_unseen_rebuild_stays_unknown();
    multiple_attackers_share_the_approach();
    ruins_return_only_with_stock();
    razing_rewards_the_destroyer();
    a_full_wallet_preserves_stock();
    red_learns_of_an_empty_mine_on_sight();
    a_dry_mine_can_change_hands();
    red_remembers_neutral_mines_until_scouted_again();
    a_tower_and_a_mine_cannot_share_a_unit();
    owned_mines_pay_by_level();
    peasants_inside_raise_the_income();
    an_empty_mine_frees_its_peasants();
    a_hero_converts_every_mine_in_reach();
    a_new_order_stops_the_conversion();
    mines_change_hands_and_lose_their_workers();
    the_palace_converts_more_slowly();
    conversions_can_be_chained();
    entering_a_mine_ends_every_pursuit();
    hidden_mines_must_be_explored_first();
}
