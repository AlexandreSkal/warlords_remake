#include "world.hpp"
#include <cassert>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

int main() {
    World w;
    w.schedule(1,{1,"unit",0,0});
    w.schedule(1,{2,"unit",5,5,{2}});
    w.add_deposit("gold",{300,0},13);
    w.step();
    assert(!w.gather(2,0) && !w.gather(1,9));
    assert(w.gather(1,0));
    run(w,20);
    assert(w.balance("gold") == 0);
    run(w,20);
    assert(w.balance("gold") == 10);
    assert(w.move_group({1},0,0));
    run(w,50);
    assert(w.balance("gold") == 10);
    assert(w.gather(1,0));
    run(w,100);
    assert(w.balance("gold") == 13 && w.deposits()[0].left == 0);
    assert(!w.gather(1,0));
    w.reset();
    assert(w.balance("gold") == 0 && w.deposits().empty());
}
