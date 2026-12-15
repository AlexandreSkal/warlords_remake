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
}
