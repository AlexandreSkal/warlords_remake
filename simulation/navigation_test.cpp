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
}
