#include "world.hpp"
#include <cassert>

int main() {
    World world;
    world.schedule(0, {3, "unit", 0, 0});
    world.schedule(2, {7, "unit", -1, 4});
    world.step();
    assert(world.snapshot().empty());
    world.step();
    assert((world.snapshot() == std::vector<Entity>{{7, "unit", -1, 4}}));

    auto replay = [&] {
        world.reset();
        assert(world.tick() == 0 && world.snapshot().empty());
        world.schedule(5, {8, "unit", 1, 0});
        world.schedule(3, {9, "building", -6, 0});
        world.schedule(5, {1, "unit", 6, 0});
        for (int i = 0; i < 100; ++i) world.step();
        assert(world.tick() == 100);
        return world.snapshot();
    };
    auto first = replay();
    assert(first.size() == 3 && first[0].id == 9 && first[1].id == 8);
    assert(first == replay());

    assert(!world.move_to(9, 100, 100));
    assert(!world.move_to(77, 100, 100));
    assert(world.move_to(8, 250, 0));
    world.step();
    assert(world.snapshot()[1].x100 == 115);
    assert(world.move_to(8, 115, -32));
    for (int i = 0; i < 10; ++i) world.step();
    assert(world.snapshot()[1].x100 == 115 && world.snapshot()[1].z100 == -32);
    assert(world.snapshot()[0] == first[0]);
    world.move_to(8, 300, 0);
    assert(replay() == first);
}
