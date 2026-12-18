#include "world.hpp"
#include <cassert>

static int64_t squared(int64_t x, int64_t z) { return x*x + z*z; }

int main() {
    World world;
    world.schedule(1, {1,"unit",-5,0});
    world.schedule(1, {2,"building",0,0});
    world.step();
    assert(world.move_to(1, 500, 0));
    for (int i = 0; i < 140; ++i) {
        world.step();
        auto& unit = world.snapshot()[0];
        assert(squared(unit.x100, unit.z100) >= 255*255);
    }
    assert(world.snapshot()[0].x100 == 500 && world.snapshot()[0].z100 == 0);

    world.reset();
    world.schedule(1, {1,"unit",-4,0});
    world.schedule(1, {2,"unit",4,0});
    world.step();
    assert(world.move_to(1, 400, 0));
    assert(world.move_to(2, -400, 0));
    for (int i=0; i<150; ++i) {
        world.step();
        auto& a = world.snapshot()[0];
        auto& b = world.snapshot()[1];
        assert(squared(a.x100-b.x100,a.z100-b.z100) >= 110*110);
    }
    assert(world.snapshot()[0].x100 == 400 && world.snapshot()[1].x100 == -400);

    world.reset();
    world.schedule(1, {1,"unit",-5,-1});
    world.schedule(1, {2,"unit",-5,1});
    world.step();
    assert(world.move_group({2,1}, 500,0));
    for (int i=0; i<100; ++i) {
        world.step();
        auto& a = world.snapshot()[0];
        auto& b = world.snapshot()[1];
        assert(a.x100 == b.x100 && b.z100-a.z100 >= 150);
    }
    assert(world.snapshot()[0].x100 == 500 && world.snapshot()[0].z100 == -75);
    assert(world.snapshot()[1].z100 == 75);

    world.reset();
    world.schedule(1, {1,"unit",-5,-1});
    world.schedule(1, {2,"unit",-5,1});
    world.schedule(1, {3,"building",0,0});
    world.step();
    auto travel = [&] {
        for (int i=0; i<180; ++i) {
            world.step();
            auto& a = world.snapshot()[0];
            auto& b = world.snapshot()[1];
            assert(squared(a.x100,a.z100) >= 255*255);
            assert(squared(b.x100,b.z100) >= 255*255);
            assert(squared(a.x100-b.x100,a.z100-b.z100) >= 110*110);
        }
    };
    assert(world.move_group({1,2},500,0));
    travel();
    assert(world.snapshot()[0].x100 == 500 && world.snapshot()[1].x100 == 500);
    assert(world.snapshot()[1].z100-world.snapshot()[0].z100 == 150);
    assert(world.move_group({1,2},0,0));
    travel();
    for (int i : {0,1}) {
        auto& e = world.snapshot()[i];
        assert(squared(e.x100,e.z100) < 400*400);
    }

    // Once aligned, the line should detour as a single formation where it fits.
    world.reset();
    world.schedule(1, {1,"unit",-5,-1});
    world.schedule(1, {2,"unit",-5,1});
    world.schedule(1, {3,"building",0,0});
    world.step();
    assert(world.move_group({1,2},-400,0));
    travel();
    assert(world.move_group({1,2},500,0));
    for (int tick=0; tick<180; ++tick) {
        world.step();
        auto& a = world.snapshot()[0];
        auto& b = world.snapshot()[1];
        assert(a.x100 == b.x100 && b.z100-a.z100 == 150);
        assert(squared(a.x100,a.z100) >= 255*255 && squared(b.x100,b.z100) >= 255*255);
    }
    assert(world.snapshot()[0].x100 == 500);
    world.reset();
    world.schedule(1,{1,"unit",-4,0});
    world.schedule(1,{2,"unit",-2,0});
    world.step();
    assert(world.move_group({1,2},600,0,true));
    for (int i=0;i<120;++i) world.step();
    assert(world.snapshot()[0].x100==525 && world.snapshot()[1].x100==675);

    // Two units that meet face to face must not mirror each other forever.
    // Mines and buildings stand on the grid (T106): the barracks fills x 26 to
    // 30, z -4 to 0, the Palace x 30 to 34, z -2 to 2.
    World dance;
    auto at = [](Entity e, int x, int z) { e.x100 = x; e.z100 = z; return e; };
    dance.add_deposit("gold",{2400,-800},1000);
    dance.add_deposit("stone",{3400,-800},1000);
    dance.add_deposit("metal",{3400,800},1000);
    dance.add_deposit("crystal",{2400,800},1000);
    dance.schedule(1,at(Entity{4,"unit",0,0},2530,-72));
    dance.schedule(1,at(Entity{5,"unit",0,0},2606,70));
    dance.schedule(1,at(Entity{7,"palace",0,0},3200,0));
    dance.schedule(1,at(Entity{8,"barracks",0,0},2800,-200));
    dance.step();
    assert(dance.move_to(4,3100,500) && dance.move_to(5,2355,-500));
    for (int i=0; i<400; ++i) dance.step();
    assert(dance.snapshot()[0].x100 == 3100 && dance.snapshot()[1].x100 == 2355);
}
