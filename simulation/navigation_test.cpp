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
}
