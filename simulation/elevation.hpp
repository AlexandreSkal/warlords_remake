#pragma once
#include "navigation.hpp"
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace nav {
// Terrain height (T107). Every cell of the map grid is low, middle or high
// ground (levels 0, 1 and 2). A ramp is a rectangle of cells that rises by one
// level along its length. Two cells join where their ground meets at the same
// height along their shared edge; anywhere else the edge is a cliff, which
// only fliers cross.

// A rectangle of whole cells, in hundredths: edges on multiples of cell.
struct Box { int x0, z0, x1, z1; };

struct Ramp {
    enum Up { plus_x, minus_x, plus_z, minus_z }; // The way it rises
    Box area;
    int level; // At the low end; the high end is one level up
    Up up;
};

class Elevation {
public:
    static constexpr int side = (east-west)/cell;
    static constexpr int rise = 1000; // One level, in the units of height()
    static constexpr int levels = 3;

    // Ground everywhere is low until raised.
    bool flat() const { return level_.empty(); }

    void raise(Box area, int level) {
        if (level < 0 || level >= levels) throw std::invalid_argument("Expected a ground level from 0 to 2");
        for (int index : cells(area)) {
            level_[index] = uint8_t(level);
            ramp_[index] = -1;
        }
        survey();
    }

    void add_ramp(Ramp ramp) {
        if (ramp.level < 0 || ramp.level+1 >= levels) throw std::invalid_argument("Expected a ramp from level 0 or 1");
        if (ramp.up < Ramp::plus_x || ramp.up > Ramp::minus_z) throw std::invalid_argument("Unknown ramp direction");
        const auto covered = cells(ramp.area);
        ramps_.push_back(ramp);
        for (int index : covered) {
            level_[index] = uint8_t(ramp.level);
            ramp_[index] = int16_t(ramps_.size()-1);
        }
        survey();
    }

    // Height of the ground at p, in thousandths of a level. Across a ramp it
    // rises evenly from the low end to the high end.
    int height(Point p) const { return flat() ? 0 : height_in(index(p),p); }

    // The ground of the cell that holds p in half levels: twice its level,
    // and one more on a ramp, which lies between two levels.
    int ground(Point p) const {
        if (flat()) return 0;
        const int i = index(p);
        return 2*level_[i] + (ramp_[i] >= 0);
    }

    // Cliffs as obstacles for unit centers: each run of cliff edges along a
    // cell line, grown by the unit radius with rounded ends.
    const Obstacles& cliffs() const { return cliffs_; }

    // The ground of every cell, as ground() gives it, row by row from the
    // corner of lowest x and z: x first, then z.
    std::vector<uint8_t> grounds() const {
        std::vector<uint8_t> result(size_t(side)*side,0);
        if (!flat())
            for (size_t i=0; i<result.size(); ++i) result[i] = uint8_t(2*level_[i] + (ramp_[i] >= 0));
        return result;
    }

private:
    std::vector<uint8_t> level_;
    std::vector<int16_t> ramp_;
    std::vector<Ramp> ramps_;
    Obstacles cliffs_;

    static int index(Point p) {
        const int i = std::clamp(floor_div(p.x-west,cell),0,side-1);
        const int j = std::clamp(floor_div(p.z+limit,cell),0,side-1);
        return j*side+i;
    }

    // The cells of a box, after checking that it lies on the grid inside the map.
    std::vector<int> cells(Box b) {
        const auto edge = [](int v, int origin) { return ((v-origin)%cell+cell)%cell == 0; };
        if (b.x0 >= b.x1 || b.z0 >= b.z1 || !edge(b.x0,west) || !edge(b.x1,west) ||
            !edge(b.z0,-limit) || !edge(b.z1,-limit) || b.x0 < west || b.x1 > east || b.z0 < -limit || b.z1 > limit)
            throw std::invalid_argument("Expected an area on the map with edges on the grid");
        if (flat()) {
            level_.assign(size_t(side)*side,0);
            ramp_.assign(size_t(side)*side,-1);
        }
        std::vector<int> result;
        for (int j=(b.z0+limit)/cell; j<(b.z1+limit)/cell; ++j)
            for (int i=(b.x0-west)/cell; i<(b.x1-west)/cell; ++i) result.push_back(j*side+i);
        return result;
    }

    // Height at p by the rule of the given cell, for p in or on that cell.
    int height_in(int index, Point p) const {
        const int base = level_[index]*rise;
        if (ramp_[index] < 0) return base;
        const auto& r = ramps_[size_t(ramp_[index])];
        const auto& b = r.area;
        const auto along = [](int v, int from, int to) {
            return int(int64_t(std::clamp(v,std::min(from,to),std::max(from,to))-from)*rise/(to-from));
        };
        switch (r.up) {
        case Ramp::plus_x: return base + along(p.x,b.x0,b.x1);
        case Ramp::minus_x: return base + along(p.x,b.x1,b.x0);
        case Ramp::plus_z: return base + along(p.z,b.z0,b.z1);
        default: return base + along(p.z,b.z1,b.z0);
        }
    }

    // An edge is a cliff where the two cells' ground differs at either end.
    void survey() {
        cliffs_.clear();
        const auto cliff = [&](int a, int b, Point p, Point q) {
            return height_in(a,p) != height_in(b,p) || height_in(a,q) != height_in(b,q);
        };
        // Lines x = west + i*cell, between cells i-1 and i, then lines of z.
        for (int vertical : {1,0}) {
            for (int line=1; line<side; ++line) {
                int start = -1;
                for (int k=0; k<=side; ++k) {
                    bool blocked = false;
                    if (k < side) {
                        const int a = vertical ? k*side+line-1 : (line-1)*side+k;
                        const int b = vertical ? k*side+line : line*side+k;
                        const Point p = vertical ? Point{west+line*cell,-limit+k*cell} : Point{west+k*cell,-limit+line*cell};
                        const Point q = vertical ? Point{p.x,p.z+cell} : Point{p.x+cell,p.z};
                        blocked = cliff(a,b,p,q);
                    }
                    if (blocked && start < 0) start = k;
                    if (blocked || start < 0) continue;
                    // The run of cells start..k-1 along this line.
                    const int from = start*cell, to = k*cell, half = (to-from)/2;
                    const int across = vertical ? west+line*cell : -limit+line*cell;
                    Disc edge{};
                    edge.radius = unit_radius;
                    edge.center = vertical ? Point{across,-limit+from+half} : Point{west+from+half,across};
                    edge.reach = vertical ? Point{0,half} : Point{half,0};
                    cliffs_.push_back(edge);
                    start = -1;
                }
            }
        }
    }
};
}
