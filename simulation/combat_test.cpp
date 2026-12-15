#include "world.hpp"
#include <cassert>

int main() {
    World world;
    world.schedule(1, {1,"unit",0,0});
    world.schedule(1, {2,"unit",2,0,{2,55,15,20,210}});
    world.schedule(1, {3,"unit",-2,0});
    world.schedule(1, {4,"building",-6,0});
    world.step();
    assert(!world.attack(1,1) && !world.attack(1,3));
    assert(!world.attack(1,4) && !world.attack(4,2) && !world.attack(1,99));
    assert(world.attack(1,2));
    world.step();
    assert(world.snapshot()[1].hp == 35);
    assert(world.attack(1,2));
    for (int i=0; i<19; ++i) world.step();
    assert(world.snapshot()[1].hp == 35);
    world.step();
    assert(world.snapshot()[1].hp == 15);
    assert(world.snapshot()[0].hp == 70);
    for (int i=0; i<20; ++i) world.step();
    assert(world.snapshot().size() == 3 && world.snapshot()[1].id == 3);
    assert(!world.attack(1,2) && !world.move_to(2,200,0));
    assert(world.move_to(1,300,0));
    for (int i=0; i<30; ++i) world.step();
    assert(world.snapshot()[0].x100 == 300);

    world.reset();
    world.schedule(1, {1,"unit",0,0,{1,20,20,20,210}});
    world.schedule(1, {2,"unit",2,0,{2,20,20,20,210}});
    world.step();
    assert(world.attack(1,2));
    world.step();
    assert(world.snapshot().empty());

    world.reset();
    world.schedule(1, {1,"unit",-5,0});
    world.schedule(1, {2,"unit",5,0,{2,100,10,20,210}});
    world.schedule(1, {3,"building",0,0});
    world.step();
    assert(world.attack(1,2));
    world.step();
    assert(world.snapshot()[1].hp == 100);
    assert(world.snapshot()[0].x100 > -500);
    assert(world.move_group({1},-500,200));
    for (int i=0; i<120; ++i) world.step();
    assert(world.snapshot()[1].hp == 100 && world.snapshot()[0].z100 == 200);
    assert(world.attack(1,2));
    for (int i=0; i<200; ++i) world.step();
    assert(world.snapshot().size() == 2 && world.snapshot()[0].hp == 50);
}
