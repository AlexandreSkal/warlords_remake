#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

static Stats red(Stats stats) {
    stats.team = 2;
    return stats;
}

static World base() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    w.schedule(1,{2,"unit",0,5,human_stats(Role::Peasant)});
    w.step();
    for (auto kind : {"gold","metal","crystal","stone"}) w.credit(kind,100000);
    return w;
}

static void grow(World& w, int level) {
    while (w.level(1) < level) {
        if (!w.sites().at(1).upgrading) assert(w.upgrade(1));
        w.step();
    }
}

static void levels() {
    auto w = base();
    grow(w,2);
    assert(!w.can_build(2,"eyrie",700,0));
    grow(w,3);
    auto gold = w.balance("gold"), stone = w.balance("stone");
    assert(w.build(2,"eyrie",700,0));
    assert(gold-w.balance("gold")==100 && stone-w.balance("stone")==200);
    assert(look(w,3)->hp==300 && w.sites().at(3).construction==120);
    run(w,200);
    assert(w.missing(Role::Eagle).empty() && w.missing(Role::Pegasus)=="Eyrie Lv 2");
    gold = w.balance("gold");
    assert(w.recruit(3,Role::Eagle) && gold-w.balance("gold")==45);
    run(w,80);
    assert(look(w,4)->stats.role==Role::Eagle && look(w,4)->hp==60);

    // Its own levels wait for the Palace.
    assert(!w.upgrade(3));
    grow(w,4);
    gold = w.balance("gold"), stone = w.balance("stone");
    assert(w.upgrade(3) && !w.recruit(3,Role::Eagle));
    assert(gold-w.balance("gold")==300 && stone-w.balance("stone")==300);
    run(w,160);
    assert(w.sites().at(3).level==2 && look(w,3)->hp==400 && w.level(1)==4);
    assert(w.recruit(3,Role::Pegasus) && !w.recruit(3,Role::Dragon));
    run(w,160);
    assert(look(w,5)->stats.role==Role::Pegasus);
    assert(look(w,4)->x100 != look(w,5)->x100 || look(w,4)->z100 != look(w,5)->z100);
    assert(!w.upgrade(3));
    grow(w,5);
    assert(w.missing(Role::Dragon)=="Eyrie Lv 3" && w.upgrade(3));
    run(w,240);
    assert(look(w,3)->hp==500 && !w.upgrade(3));
    gold = w.balance("gold");
    auto crystal = w.balance("crystal");
    assert(w.recruit(3,Role::Dragon));
    assert(gold-w.balance("gold")==1000 && crystal-w.balance("crystal")==1000);
    run(w,960);
    assert(look(w,6)->stats.role==Role::Dragon && look(w,6)->hp==400);
    assert(w.build(2,"eyrie",700,600));
    run(w,240);
    assert(w.missing(Role::Dragon,1,7)=="Eyrie Lv 3");
    assert(w.missing(Role::Dragon,1,3).empty());
}

// A solid wall of trees and a building do not stop a flier.
static void flight() {
    World w;
    for (int z=-nav::limit; z<=nav::limit; z+=200) w.add_tree({0,z});
    w.schedule(1,{1,"unit",-5,0,human_stats(Role::Eagle)});
    w.schedule(1,{2,"unit",-5,3,human_stats(Role::Knight)});
    w.schedule(1,{3,"palace",5,0});
    w.schedule(1,{4,"unit",-5,6,human_stats(Role::Eagle)});
    w.step();
    assert(!w.move_to(2,900,0) && w.move_to(1,900,0));
    run(w,120);
    assert(look(w,1)->x100==900 && look(w,1)->z100==0);
    // In a group of fliers too, and they do not land on each other.
    assert(w.move_group({1,4},0,0));
    run(w,200);
    auto a = look(w,1), b = look(w,4);
    assert(std::abs(a->x100)<=200 && std::abs(b->x100)<=200);
    assert(nav::square(a->x100-b->x100)+nav::square(a->z100-b->z100)>=110*110);
    // Nobody on the ground is blocked by a shadow.
    World open;
    open.schedule(1,{1,"unit",2,0,human_stats(Role::Eagle)});
    open.schedule(1,{2,"unit",0,0,human_stats(Role::Knight)});
    open.step();
    assert(open.move_to(2,400,0));
    run(open,28);
    assert(look(open,2)->x100==400 && look(open,2)->z100==0);
}

static void who_reaches_the_sky() {
    World w;
    w.schedule(1,{1,"unit",0,0,human_stats(Role::Knight)});
    w.schedule(1,{2,"unit",0,2,human_stats(Role::Squire)});
    w.schedule(1,{3,"unit",0,-2,human_stats(Role::Catapult)});
    w.schedule(1,{4,"unit",-2,0,human_stats(Role::Pegasus)});
    auto hawk = red(human_stats(Role::Eagle));
    hawk.max_hp = 5000;
    w.schedule(1,{9,"unit",2,0,hawk});
    w.step();
    assert(!w.attack(1,9) && !w.attack(3,9) && w.attack(2,9) && w.attack(4,9));
    auto moving = w;
    assert(moving.move_group({1,3},900,0));
    assert(!moving.queue_attack({1,3},9));
    // A mixed group sends only those who can.
    assert(w.attack_group({1,2},9));
    run(w,100);
    assert(look(w,9)->hp<5000 && look(w,1)->x100==0);
    // The Knight cannot strike back at what dives on it.
    World dive;
    dive.schedule(1,{1,"unit",0,0,human_stats(Role::Knight)});
    dive.schedule(1,{9,"unit",2,0,hawk});
    dive.step();
    assert(dive.attack(9,1));
    run(dive,100);
    assert(look(dive,1)->hp<150 && look(dive,9)->hp==5000);
    // Aggressive melee troops do not chase it either.
    assert(dive.stance(1,true));
    run(dive,30);
    assert(look(dive,9)->hp==5000);
}

static void towers_shoot_fliers_but_do_not_hold_them() {
    World w;
    w.schedule(1,{1,"unit",-3,0,human_stats(Role::Peasant)});
    w.schedule(1,{2,"unit",-3,3,human_stats(Role::Eagle)});
    w.credit("gold",350);
    w.credit("stone",250);
    w.step();
    assert(w.build(1,"tower",0,0));
    run(w,260);
    assert(!w.garrison({2},3));
    w.schedule(w.tick()+1,{9,"unit",6,0,red(human_stats(Role::Dragon))});
    run(w,200);
    assert(look(w,9)->hp<400);
}

// Red never freezes in front of a target its troops cannot reach.
static void red_ignores_what_it_cannot_hit() {
    World w;
    w.start_match(2);
    w.schedule(1,{1,"unit",0,0,human_stats(Role::Eagle)});
    w.schedule(1,{2,"unit",0,15,human_stats(Role::Peasant)});
    w.schedule(1,{9,"unit",4,0,red(human_stats(Role::Knight))});
    run(w,300);
    assert(look(w,1) && !look(w,2));
}

// An Eagle that hovers over a grove nobody on the ground can enter.
static World grove(int team) {
    World w;
    for (int x=-200; x<=200; x+=200)
        for (int z=-200; z<=200; z+=200) w.add_tree({x,z});
    auto hawk = human_stats(Role::Eagle);
    hawk.team = team;
    hawk.max_hp = 5000;
    w.schedule(1,{9,"unit",0,0,hawk});
    return w;
}

static void shooters_find_a_spot_to_fire_from() {
    auto w = grove(2);
    w.schedule(1,{1,"unit",-12,0,human_stats(Role::Squire)});
    w.step();
    assert(w.attack(1,9));
    run(w,200);
    assert(look(w,9)->hp<5000);
}

static void red_shooters_find_one_too() {
    auto w = grove(1);
    w.start_match(2);
    w.schedule(1,{1,"unit",-12,0,red(human_stats(Role::Squire))});
    run(w,200);
    assert(look(w,9)->hp<5000);
}

// The first to arrive do not keep the others out of range.
static void a_group_shares_the_edge_of_the_grove() {
    auto w = grove(2);
    std::vector<int> squires;
    for (int i=0; i<12; ++i) {
        squires.push_back(20+i);
        w.schedule(1,{20+i,"unit",-12-2*(i/4),-3+2*(i%4),human_stats(Role::Squire)});
    }
    w.step();
    assert(w.attack_group(squires,9));
    run(w,600);
    for (int id : squires)
        assert(nav::square(look(w,id)->x100)+nav::square(look(w,id)->z100)<=450*450);
}

// Out of reach for now. The attack resumes by itself when the flier comes closer.
static void an_unreachable_flier_is_not_forgotten() {
    World w;
    for (int z=-nav::limit; z<=nav::limit; z+=200) w.add_tree({0,z});
    auto hawk = red(human_stats(Role::Eagle));
    hawk.max_hp = 5000;
    w.schedule(1,{1,"unit",-12,0,human_stats(Role::Squire)});
    w.schedule(1,{9,"unit",12,0,hawk});
    w.step();
    assert(w.attack(1,9));
    run(w,30);
    assert(look(w,1)->x100==-1200);
    assert(w.move_to(9,100,0));
    run(w,200);
    assert(look(w,9)->hp<5000);
}

static void walls() {
    auto w = base();
    auto gold = w.balance("gold"), stone = w.balance("stone");
    // From -5 to +5 on the cells of row z 10 to 12: six sections of one cell.
    const int count = w.build_wall({2},-500,1000,500,1000);
    assert(count==6 && w.sites().size()==7);
    assert(gold-w.balance("gold")==120 && stone-w.balance("stone")==240);
    assert(look(w,3)->type=="wall" && look(w,3)->hp==600 && look(w,3)->x100==-500);
    run(w,1200);
    for (const auto& [id,site] : w.sites()) assert(!site.construction);
    assert(w.idle_peasants(1).size()==1);

    // The line has no gaps, so a Knight goes around.
    w.schedule(w.tick()+1,{50,"unit",0,8,human_stats(Role::Knight)});
    w.step();
    assert(w.move_to(50,0,1300));
    bool around = false;
    for (int i=0; i<200; ++i) {
        w.step();
        around |= std::abs(look(w,50)->x100)>600;
        // Never on a section: rows z 10 to 12, x -6 to 6.
        const auto* knight = look(w,50);
        const int64_t dx = std::max<int64_t>(0,std::abs(knight->x100)-600), dz = std::max<int64_t>(0,std::abs(knight->z100-1100)-100);
        assert(dx*dx+dz*dz >= 55*55);
    }
    assert(around && look(w,50)->z100==1300);
    assert(!w.recruit(3,Role::Pikeman) && !w.rally(3,0,0));
}

static void wall_limits() {
    auto w = base();
    // A click is a single section. Blocked ones are skipped.
    assert(w.build_wall({2},900,0,900,0)==1);
    assert(w.build_wall({2},900,0,900,0)==0);
    assert(w.build_wall({2},0,-600,0,600)<11);
    World poor;
    poor.schedule(1,{1,"unit",0,0,human_stats(Role::Peasant)});
    poor.schedule(1,{2,"unit",5,5});
    poor.step();
    poor.credit("gold",60);
    poor.credit("stone",1000);
    assert(poor.build_wall({2},-500,-500,500,-500)==0);
    assert(poor.build_wall({1},-500,-500,500,-500)==3 && poor.balance("gold")==0);
    // It joins the orders already given when queued.
    World queued;
    queued.schedule(1,{1,"unit",0,0,human_stats(Role::Peasant)});
    queued.step();
    queued.credit("gold",100);
    queued.credit("stone",100);
    assert(queued.move_group({1},0,600));
    assert(queued.build_wall({1},500,0,610,0,true)==2);
    assert(queued.waypoints(1).size()==3);
    run(queued,55); // 600 hundredths at the Peasant pace of 11.
    assert(look(queued,1)->z100>500);
    run(queued,300);
    for (const auto& [id,site] : queued.sites()) assert(!site.construction);
}

static void fliers_leave_ground_free() {
    auto w = base();
    w.schedule(w.tick()+1,{9,"unit",9,0,human_stats(Role::Eagle)});
    w.step();
    assert(w.can_build(2,"wall",900,0));
    assert(w.build_wall({2},900,0,900,0)==1);
    assert(!w.can_build(2,"wall",900,0));
}

// Sections fill the cells from the first click to the last, touching by a
// side or a corner (T106).
static void wall_spacing() {
    World w;
    auto line = w.wall_line({0,0},{330,-440});
    assert((line == std::vector<nav::Point>{{100,100},{100,-100},{300,-300},{300,-500}}));
    assert((w.wall_line({50,50},{850,50}) == std::vector<nav::Point>{{100,100},{300,100},{500,100},{700,100},{900,100}}));
    assert(w.wall_line({0,0},{-156,156}).size()==2);
    assert(w.wall_line({120,180},{120,180}).size()==1);
}

int main() {
    wall_spacing();
    fliers_leave_ground_free();
    levels();
    flight();
    who_reaches_the_sky();
    towers_shoot_fliers_but_do_not_hold_them();
    red_ignores_what_it_cannot_hit();
    shooters_find_a_spot_to_fire_from();
    red_shooters_find_one_too();
    a_group_shares_the_edge_of_the_grove();
    an_unreachable_flier_is_not_forgotten();
    walls();
    wall_limits();
}
