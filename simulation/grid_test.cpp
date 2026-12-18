#include "world.hpp"
#include <cassert>
#include <iostream>

// Owner, T106: what fills a cell blocks it, and a one-cell gap lets exactly
// one unit through. Cells are nav::cell (200) hundredths a side, with edges on
// multiples of 200.

static const Entity* look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return &e;
    return nullptr;
}

// A unit's body (radius 55) overlaps the cells of a footprint.
static bool overlaps(const Entity& u, nav::Point center, int half) {
    int64_t dx = std::max<int64_t>(0,std::abs(u.x100-center.x)-half);
    int64_t dz = std::max<int64_t>(0,std::abs(u.z100-center.z)-half);
    return dx*dx + dz*dz < 55*55;
}

// Trees in every cell of the row z in [0,200], except the listed cells.
static std::vector<nav::Point> tree_row(World& w, std::vector<int> skip) {
    std::vector<nav::Point> trees;
    for (int x=nav::west+100; x<nav::east; x+=nav::cell) {
        if (std::find(skip.begin(),skip.end(),x) != skip.end()) continue;
        w.add_tree({x,100});
        trees.push_back({x,100});
    }
    return trees;
}

// A Palace (2x2, cells x and z in [-200,200]) with a tree in the next cell on
// each side: the row is closed, nobody crosses between them.
static void palace_next_to_tree() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    w.schedule(1,{2,"unit",0,-10});
    tree_row(w,{-100,100});
    w.step();
    assert(!w.move_to(2,0,1000));
}

// One free cell between the Palace and a tree: units go through it in single
// file and never touch a cell that is taken.
static void one_cell_gap() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    std::vector<int> ids;
    for (int i=0; i<6; ++i) {
        ids.push_back(10+i);
        w.schedule(1,{10+i,"unit",-4+2*(i%3),-12-2*(i/3)});
    }
    auto trees = tree_row(w,{-100,100,300});
    w.step();
    assert(w.move_group(ids,300,1200));
    bool through = false;
    for (int tick=0; tick<1500 && !through; ++tick) {
        w.step();
        through = true;
        for (int id : ids) {
            const auto& u = *look(w,id);
            assert(!overlaps(u,{0,0},200));
            for (auto tree : trees) assert(!overlaps(u,tree,100));
            // In the row, only the free cell x in [200,400] holds a unit.
            if (u.z100 >= 0 && u.z100 <= 200) assert(u.x100 >= 255 && u.x100 <= 345);
            for (int other : ids) {
                const auto& v = *look(w,other);
                if (other != id) assert(nav::square(u.x100-v.x100)+nav::square(u.z100-v.z100) >= 110*110);
            }
            through &= u.z100 > 600;
        }
    }
    assert(through);
}

// A site lands on the cells nearest to the click: a tower (1x1) on the
// center of a cell, a Palace (2x2) on a cell corner. Sites may touch trees,
// mines and each other, never share a cell.
static void placement_snaps() {
    World w;
    w.schedule(1,{1,"unit",-10,-10,human_stats(Role::Peasant)});
    w.add_tree({130,-170});      // Fills x 0 to 2, z -2 to 0
    w.add_deposit("gold",{-650,630},100); // Fills x -8 to -4, z 4 to 8
    w.credit("gold",5000);
    w.credit("stone",5000);
    w.step();
    assert(!w.can_build(1,"tower",60,-60) && w.can_build(1,"tower",260,-60));
    assert(!w.can_build(1,"palace",-500,500) && w.can_build(1,"palace",-250,250));
    assert(w.build(1,"tower",230,-130));
    assert(look(w,2)->x100 == 300 && look(w,2)->z100 == -100);
    assert(!w.can_build(1,"tower",390,-10) && w.can_build(1,"tower",500,-100));
    assert(w.build(1,"palace",-250,250));
    assert(look(w,3)->x100 == -200 && look(w,3)->z100 == 200);
    assert(!w.can_build(1,"barracks",-50,50) && w.can_build(1,"barracks",200,200));
}

// A wall line fills the cells between the two clicks; with walls of two cells
// it steps by two.
static void wall_cells() {
    World w;
    assert((w.wall_line({0,0},{0,700}) == std::vector<nav::Point>{{100,100},{100,300},{100,500},{100,700}}));
    auto catalog = Catalog::builtin();
    catalog.rules.footprints["wall"] = 2;
    w.use(catalog);
    assert((w.wall_line({0,0},{0,700}) == std::vector<nav::Point>{{0,0},{0,400},{0,800}}));
}

int main() {
    placement_snaps();
    wall_cells();
    palace_next_to_tree();
    one_cell_gap();
    std::cerr << "Grid passed\n";
}
