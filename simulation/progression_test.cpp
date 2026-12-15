#include "world.hpp"
#include <cassert>

int main() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    w.schedule(1,{2,"palace",14,0,{2}});
    w.step();
    w.credit("gold",280);
    assert(!w.upgrade(1) && w.balance("gold")==280);
    w.credit("stone",140);
    assert(!w.upgrade(2));
    for(int level=1;level<=4;++level) {
        assert(w.upgrade(1) && !w.upgrade(1) && !w.train_peasant(1));
        for(int i=0;i<99;++i) w.step();
        assert(w.level(1)==level);
        w.step();
        assert(w.level(1)==level+1 && w.level(2)==1);
        assert(w.snapshot()[0].hp==500+level*100);
    }
    assert(w.balance("gold")==0 && w.balance("stone")==0);
    w.credit("gold",500);
    w.credit("stone",500);
    assert(!w.upgrade(1));

    w.reset();
    w.schedule(1,{1,"palace",-5,0});
    w.schedule(1,{2,"unit",0,0,human_stats(Role::Peasant)});
    for(auto k : {"gold","stone","metal","crystal"}) w.credit(k,500);
    w.step();
    assert(w.build(2,"barracks",300,0));
    for(int i=0;i<80;++i) w.step();
    assert(w.build(2,"shrine",0,300));
    for(int i=0;i<80;++i) w.step();
    for(int tier=2;tier<=5;++tier) {
        int site = tier==2 || tier==5 ? 3 : 4;
        assert(!w.train_advanced(site,tier));
        assert(w.upgrade(1));
        for(int i=0;i<100;++i) w.step();
        assert(!w.train_advanced(7-site,tier));
        auto gold = w.balance("gold");
        assert(w.train_advanced(site,tier));
        const int prices[] = {15,25,25,40};
        assert(gold-w.balance("gold")==prices[tier-2]);
        for(int i=0;i<60;++i) w.step();
        const int hp[] = {120,100,120,220};
        assert(w.snapshot().back().hp==hp[tier-2]);
    }
}
