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
        world.schedule(3, {9, "building", 0, 0});
        world.schedule(5, {1, "unit", 2, 0});
        for (int i = 0; i < 100; ++i) world.step();
        assert(world.tick() == 100);
        return world.snapshot();
    };
    auto first = replay();
    assert(first.size() == 3 && first[0].id == 9 && first[1].id == 8);
    assert(first == replay());
}
