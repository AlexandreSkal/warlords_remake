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
}
