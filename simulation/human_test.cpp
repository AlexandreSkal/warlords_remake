#include "world.hpp"
#include <cassert>

int main() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",0,3,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{3,"unit",0,-3,{1,75,15,20,450,Role::BlackMage}});
    w.add_deposit("gold",{400,0},100);
    w.step();
    assert(!w.gather(1,0) && !w.gather(3,0));
    assert(w.gather(2,0));
    w.credit("gold",50);
    w.credit("stone",30);
    assert(!w.build(1,"barracks",600,500));
    assert(!w.build(3,"barracks",600,500));
    assert(w.build(2,"barracks",600,500));
    w.step();
    assert(w.sites().at(4).construction == 80);
    for (int i=0;i<60;++i) w.step();
    assert(w.sites().at(4).construction < 80);
    assert(w.move_to(2,0,300));
    int remaining = w.sites().at(4).construction;
    for (int i=0;i<30;++i) w.step();
    assert(w.sites().at(4).construction == remaining);
    assert(!w.resume(1,4) && w.resume(2,4));
    for (int i=0;i<150;++i) w.step();
    assert(!w.sites().at(4).construction);

    w.reset();
    w.schedule(1,{1,"unit",-5,0,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{2,"unit",3,0,{2,100,20,20,210,Role::Peasant}});
    w.add_deposit("gold",{600,0},100);
    w.step();
    assert(!w.gather(2,0));
    assert(w.gather(2,0,2));
    for (int i=0;i<140;++i) w.step();
    assert(w.balance("gold") == 0 && w.balance("gold",2) == 60);
    w.credit("stone",30,2);
    w.credit("metal",10,2);
    assert(!w.build(2,"barracks",0,0));
    assert(w.build(2,"barracks",0,0,2));
    for (int i=0;i<120;++i) w.step();
    assert(!w.train(3) && !w.train(3,2));
    w.credit("gold",10,2);
    assert(w.train(3,2));
    for (int i=0;i<60;++i) w.step();
    assert(w.snapshot().back().stats.team == 2 && w.snapshot().back().stats.role == Role::Knight);
    assert(w.balance("gold",2) == 0 && w.balance("metal",2) == 0);

    w.reset();
    w.start_match(1800);
    w.schedule(1,{1,"unit",-7,0});
    w.schedule(1,{2,"unit",12,0,{2,100,20,20,210,Role::Peasant}});
    w.add_deposit("gold",{800,-500},500);
    w.add_deposit("stone",{1600,-500},500);
    w.add_deposit("metal",{1600,500},500);
    w.add_deposit("crystal",{800,500},500);
    w.credit("gold",80);
    for (int i=0;i<100;++i) w.step();
    assert(w.balance("gold",2)>0 && w.balance("gold")==80);
    for (int i=0;i<1650;++i) w.step();
    int knights=0, mages=0;
    for (auto& e : w.snapshot()) {
        if (e.type != "unit" || e.stats.team != 2) continue;
        knights += e.stats.role == Role::Knight;
        mages += e.stats.role == Role::BlackMage;
    }
    assert(w.sites().size()==2 && knights>=1 && mages>=1);
    int paid = knights + mages;
    for (auto& [id,site] : w.sites()) paid += site.queued();
    assert(500-w.deposits()[0].left == 100 + paid*20 + w.balance("gold",2));
    assert(500-w.deposits()[1].left == 60 + w.balance("stone",2));
    assert(w.balance("gold")==80);
    for (int i=0;i<500;++i) w.step();
    assert(w.outcome()=="defeat");

    // Only the Palace trains Peasants, independently of the military queue.
    w.reset();
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.step();
    w.credit("gold",80);
    w.credit("stone",30);
    w.credit("metal",10);
    w.add_deposit("gold",{700,0},100);
    assert(w.build(1,"barracks",300,0));
    for (int i=0;i<80;++i) w.step();
    w.schedule(w.tick()+1,{3,"palace",-5,0});
    w.step();
    assert(!w.train_peasant(2) && w.train(2));
    assert(!w.train(3) && !w.train_peasant(3,2) && w.train_peasant(3));
    assert(!w.train_peasant(2) && w.balance("gold")==0);
    for (int i=0;i<120;++i) w.step();
    assert(w.snapshot()[3].stats.role == Role::Knight);
    assert(w.snapshot()[4].stats.role == Role::Peasant);
    const auto& knight = w.snapshot()[3];
    const auto& peasant = w.snapshot()[4];
    assert(peasant.hp < knight.hp && peasant.stats.damage < knight.stats.damage);
    assert(!w.gather(4,0) && w.gather(5,0));

    // Losing the worker while a shrine is underway must not strand the site.
    w.reset();
    w.start_match(3000);
    w.schedule(1,{1,"unit",-10,0,{1,100,100,20,3000}});
    w.schedule(1,{2,"unit",12,0,{2,75,10,20,210,Role::Peasant}});
    w.schedule(1,{3,"palace",16,0,{2}});
    w.add_deposit("gold",{800,-500},500);
    w.add_deposit("stone",{1600,-500},500);
    w.add_deposit("metal",{1600,500},500);
    w.add_deposit("crystal",{800,500},500);
    for (int i=0;i<1500 && w.sites().size()<3;++i) w.step();
    assert(w.sites().size()==3 && w.attack(1,2));
    w.step();
    assert(w.balance("gold",2)>=10);
    int before = w.balance("gold",2);
    for (int i=0;i<20;++i) w.step();
    assert(w.balance("gold",2)==before-10 && w.sites().at(3).queued()==1);
    for (int i=0;i<600;++i) w.step();
    int workers=0;
    for (auto& unit : w.snapshot())
        if (unit.stats.role==Role::Peasant && unit.id!=2) ++workers;
    assert(workers==1 && !w.sites().rbegin()->second.construction);
    assert(w.deposits()[3].left<500);

    // A Peasant is idle unless it walks, gathers or builds.
    w.reset();
    w.credit("gold",50);
    w.credit("stone",30);
    w.add_deposit("gold",{400,0},10);
    w.schedule(1,{1,"unit",0,0,{1,100,20,20,210,Role::Peasant}});
    w.schedule(1,{2,"unit",0,5,{2,100,20,20,210,Role::Peasant}});
    w.schedule(1,{3,"unit",0,-5});
    w.step();
    const std::vector<int> none, worker{1};
    assert(w.idle_peasants(1)==worker && w.idle_peasants(2)==std::vector<int>{2});
    assert(w.move_to(1,100,0) && w.idle_peasants(1)==none);
    for (int i=0;i<20;++i) w.step();
    assert(w.idle_peasants(1)==worker && w.gather(1,0));
    for (int i=0;i<25;++i) w.step();
    assert(w.idle_peasants(1)==none);
    for (int i=0;i<60;++i) w.step();
    assert(w.deposits()[0].left==0 && w.idle_peasants(1)==worker);
    assert(w.build(1,"barracks",-500,0));
    for (int i=0;i<70;++i) w.step();
    assert(w.sites().begin()->second.construction>0 && w.idle_peasants(1)==none);
    for (int i=0;i<100;++i) w.step();
    assert(w.sites().begin()->second.construction==0 && w.idle_peasants(1)==worker);
}
