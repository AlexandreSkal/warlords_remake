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

    // Human combat. A normal Knight slash vs Palace armor 4 deals 30 * 60%.
    auto knight = human_stats(Role::Knight);
    auto worker = human_stats(Role::Peasant);
    auto mage = human_stats(Role::BlackMage);
    Entity palace{9,"palace",0,0};
    assert(knight.max_hp==150 && worker.max_hp==10 && mage.max_hp==120);
    assert(strike_damage(knight,palace.stats,20)==18);
    assert(strike_damage(knight,palace.stats,1)==72);
    assert(strike_damage(knight,palace.stats,4)==36);
    assert(strike_damage(knight,palace.stats,46)==9);
    assert(strike_damage(knight,palace.stats,47)==1);
    assert(strike_damage(knight,worker,20)==36);
    assert(strike_damage(worker,knight,15)==4);
    assert(strike_damage(mage,palace.stats,60)==32);
    assert(strike_damage(mage,palace.stats,61)==0);

    world.reset();
    world.schedule(1,{1,"unit",0,0});
    world.schedule(1,{2,"unit",6,0,{2}});
    world.step();
    assert(!world.stance(2,true) && world.stance(1,true));
    for(int i=0;i<10;++i) world.step();
    auto held = world.snapshot()[0].x100;
    assert(held>0 && world.stance(1,false));
    for(int i=0;i<40;++i) world.step();
    assert(world.snapshot()[0].x100==held && world.snapshot()[1].hp==100);
    assert(world.stance(1,true));
    for(int i=0;i<40;++i) world.step();
    assert(world.snapshot()[1].hp<100);

    // Auto-pursuit must switch to a closer threat without stealing explicit orders.
    for(bool manual : {false,true}) {
        world.reset();
        world.schedule(1,{1,"unit",0,0});
        world.schedule(1,{2,"unit",6,0,{2}});
        world.schedule(3,{3,"unit",0,2,{2}});
        world.step();
        assert(world.stance(1,true));
        if(manual) assert(world.attack(1,2));
        for(int i=0;i<10;++i) world.step();
        assert((world.snapshot()[2].hp<100)==!manual);
    }
    world.reset();
    world.schedule(1,{1,"unit",0,0});
    world.schedule(1,{2,"unit",12,0,{2}});
    world.step();
    assert(world.stance(1,true));
    world.step();
    assert(world.snapshot()[0].x100>0);
}
