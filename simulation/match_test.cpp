#include "world.hpp"
#include <cassert>

int main() {
    World w;
    w.start_match(21);
    w.schedule(1,{1,"unit",-6,0});
    w.schedule(1,{2,"unit",3,0});
    w.schedule(1,{3,"building",0,-5});
    w.schedule(1,{4,"unit",0,0,{2,100,100,10,260}});
    for (int i=0;i<20;++i) w.step();
    assert(w.snapshot().back().x100 == 0);
    w.step();
    assert(w.snapshot().back().x100 > 0);
    for (int i=0;i<6;++i) w.step();
    assert(w.snapshot().size() == 3 && w.snapshot()[0].id == 1);
    for (int i=0;i<80;++i) w.step();
    assert(w.snapshot().size() == 2 && w.snapshot()[0].type == "building");
    assert(w.outcome() == "defeat");
    auto end_tick = w.tick();
    w.step();
    assert(w.tick() == end_tick && !w.move_to(4,0,0));
    w.reset();
    w.start_match(60);
    w.credit("gold",100);
    w.credit("stone",100);
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{4,"unit",2,0,{2,20,10,10,210}});
    w.step();
    assert(w.outcome() == "playing");
    assert(w.attack(1,4));
    w.step();
    assert(w.outcome() == "victory");
    assert(!w.move_group({1},0,100) && !w.build(1,"shrine",-500,0));
    w.reset();
    w.start_match(2);
    w.schedule(1,{1,"unit",0,0,{1,20,20,20,210}});
    w.schedule(1,{2,"unit",2,0,{2,20,20,20,210}});
    w.step();
    w.step();
    assert(w.outcome() == "draw");
}
