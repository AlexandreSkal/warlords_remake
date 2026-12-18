#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <functional>
#include <map>
#include <queue>
#include <tuple>
#include <vector>

namespace nav {
// The map is 216x216 world units. z runs from -limit to limit; x is shifted
// east so that blue keeps its base near the origin and red mirrors it through
// (center_x, 0).
constexpr int limit = 10800;
constexpr int center_x = 5400;
constexpr int west = center_x-limit, east = center_x+limit;
struct Point {
    int x, z;
    auto operator<=>(const Point&) const = default;
};
using Path = std::deque<Point>;
// A disc, or with square set an axis-aligned square of half side radius.
// With a reach, a stadium: the segment from center-reach to center+reach,
// along x or z, grown by radius (a cliff edge, T107).
struct Disc { Point center; int radius; bool square = false; Point reach{}; };
using Obstacles = std::vector<Disc>;

// The map grid (T106). Buildings, mines, temples and trees fill whole cells;
// units move freely between free cells. Cell edges lie on multiples of cell,
// which also hold the map borders (108 cells a side). With units of radius
// unit_radius, a free cell leaves a lane of cell-2*unit_radius = 90 for unit
// centers: one unit passes, two side by side (110 apart) do not.
constexpr int cell = 200;
constexpr int unit_radius = 55;
static_assert(cell > 2*unit_radius && cell < 4*unit_radius, "one cell must pass exactly one unit");
inline int floor_div(int value, int by) { return value/by - (value%by != 0 && (value < 0) != (by < 0)); }
// Center of an n-cell footprint nearest to the coordinate: on a cell center for
// odd n, on a cell edge for even n.
inline int snap(int value, int cells) {
    const int half = cells*cell/2;
    int low = floor_div(value-half,cell)*cell + half;
    return value-low >= cell/2 ? low+cell : low;
}
// An n-cell footprint as an obstacle for unit centers.
inline Disc block(Point center, int cells) { return {center, cells*cell/2 + unit_radius, true}; }

inline int64_t square(int64_t n) { return n*n; }
inline int64_t distance2(Point a, Point b) {
    return square(a.x-b.x) + square(a.z-b.z);
}
inline bool inside(Point p) {
    return p.x >= west && p.x <= east && p.z >= -limit && p.z <= limit;
}

// Whether the segment enters the open rectangle of half sides rx and rz around c.
inline bool crosses(Point a, Point b, Point c, int rx, int rz) {
    // Clip the parameter t in [0,1] by both slabs, as fractions num/den, den > 0.
    int64_t lo_n = 0, lo_d = 1, hi_n = 1, hi_d = 1;
    for (auto [from,to,middle,r] : {std::tuple{a.x,b.x,c.x,rx},std::tuple{a.z,b.z,c.z,rz}}) {
        int64_t d = int64_t(to)-from, low = int64_t(middle)-r-from, high = int64_t(middle)+r-from;
        if (d == 0) {
            if (low >= 0 || high <= 0) return false;
            continue;
        }
        if (d < 0) { d = -d; low = -low; high = -high; std::swap(low,high); }
        if (low*lo_d > lo_n*d) { lo_n = low; lo_d = d; }
        if (high*hi_d < hi_n*d) { hi_n = high; hi_d = d; }
    }
    return lo_n*hi_d < hi_n*lo_d;
}

// Whether the segment comes closer than r to c.
inline bool touches(Point a, Point b, Point c, int r) {
    int64_t dx = b.x-a.x, dz = b.z-a.z;
    int64_t dot = dx*(c.x-a.x) + dz*(c.z-a.z), length = distance2(a,b);
    if (dot <= 0 || dot >= length) return distance2(dot <= 0 ? a : b,c) < square(r);
    return square(dx*(c.z-a.z)-dz*(c.x-a.x)) < square(r)*length;
}

// Test the whole segment against expanded obstacle footprints. A square
// obstacle is a footprint of half side radius-unit_radius grown by a unit's
// radius: its corners are rounded.
inline bool clear(Point a, Point b, const Obstacles& obstacles) {
    for (const auto& [c,r,box,reach] : obstacles) {
        if (c.x < std::min(a.x,b.x)-r-reach.x || c.x > std::max(a.x,b.x)+r+reach.x ||
            c.z < std::min(a.z,b.z)-r-reach.z || c.z > std::max(a.z,b.z)+r+reach.z) continue;
        if (reach.x || reach.z) {
            if (crosses(a,b,c,reach.x ? reach.x : r,reach.z ? reach.z : r) ||
                touches(a,b,{c.x-reach.x,c.z-reach.z},r) || touches(a,b,{c.x+reach.x,c.z+reach.z},r)) return false;
            continue;
        }
        if (!box) {
            if (touches(a,b,c,r)) return false;
            continue;
        }
        const int h = r-unit_radius;
        if (crosses(a,b,c,r,h) || crosses(a,b,c,h,r)) return false;
        for (int sx : {-1,1}) for (int sz : {-1,1})
            if (touches(a,b,{c.x+sx*h,c.z+sz*h},unit_radius)) return false;
    }
    return true;
}

// Search a half-unit lattice anchored at the current position. Take a
// straight shortcut to the exact destination as soon as it becomes visible.
// With a range, stop at the first point that close to the goal instead.
inline Path search(Point start, Point goal, const Obstacles& obstacles, int step, int budget=100000, int range=0) {
    if (!inside(start) || !inside(goal)) return {};
    auto arrived = [&](Point p) {
        return range ? distance2(p,goal) <= square(range) : clear(p,goal,obstacles);
    };
    if (arrived(start)) return {range ? start : goal};
    std::map<Point,Point> parent{{start,start}};
    using Entry = std::pair<int64_t,Point>;
    std::priority_queue<Entry,std::vector<Entry>,std::greater<Entry>> open;
    open.emplace(0,start);
    while (!open.empty() && budget-- > 0) {
        auto current = open.top().second;
        open.pop();
        if (arrived(current)) {
            Path path;
            if (!range) path.push_back(goal);
            while (current != start) {
                path.push_front(current);
                auto next = parent.at(current);
                while (next != start && clear(parent.at(next),current,obstacles))
                    next = parent.at(next);
                current = next;
            }
            return path;
        }
        for (int dx : {-step,0,step}) for (int dz : {-step,0,step}) {
            Point next{current.x+dx,current.z+dz};
            if (!inside(next) || parent.contains(next) || !clear(current,next,obstacles)) continue;
            parent.emplace(next,current);
            // Break symmetric detours relative to travel direction so opposing units pass.
            int cross = (goal.x-start.x)*(next.z-start.z) - (goal.z-start.z)*(next.x-start.x);
            open.emplace(2*distance2(next,goal) + (cross < 0),next);
        }
    }
    return {};
}

// Connected areas of free cells, from the obstacles that fill whole cells
// and the cliffs between cells.
// Units only ever add to what blocks, so cells in different areas cannot be
// joined: a route between them is refused without a search.
struct Regions {
    static constexpr int side = (east-west)/cell;
    std::vector<int> key;   // The grid obstacles and cliff edges
    std::vector<int> label; // 0 for a filled cell
    // The area of the cell that holds p, or 0 when filled or off the map.
    int at(Point p) const {
        if (!inside(p)) return 0;
        int i = std::min(side-1,(p.x-west)/cell), j = std::min(side-1,(p.z+limit)/cell);
        return label[size_t(j)*side+i];
    }
};

// Whether an obstacle fills whole cells of the grid.
inline bool on_grid(const Disc& d) {
    const int h = d.radius-unit_radius;
    return d.square && h > 0 && h%(cell/2) == 0 &&
        ((d.center.x-west-h)%cell+cell)%cell == 0 && ((d.center.z+limit-h)%cell+cell)%cell == 0;
}

// Whether an obstacle is a run of cell edges (a cliff): a stadium of the
// unit radius along a cell line, from one cell corner to another.
inline bool on_edge(const Disc& d) {
    if (d.square || d.radius != unit_radius || (d.reach.x != 0) == (d.reach.z != 0)) return false;
    const auto line = [](int v, int origin) { return ((v-origin)%cell+cell)%cell == 0; };
    const int along = d.reach.x+d.reach.z;
    if (along%(cell/2)) return false;
    return d.reach.z ? line(d.center.x,west) && line(d.center.z-along,-limit)
                     : line(d.center.z,-limit) && line(d.center.x-along,west);
}

// The areas for these obstacles. The last few results are kept, as most calls
// in a tick see the same buildings, mines and trees; a side's open gates
// (T114) make its set differ from the other side's.
inline const Regions& regions(const Obstacles& obstacles) {
    thread_local std::array<Regions,4> kept;
    thread_local size_t oldest = 0;
    thread_local std::vector<int> key;
    key.clear();
    for (const auto& d : obstacles) {
        if (on_grid(d)) key.insert(key.end(),{d.center.x,d.center.z,d.radius,-1});
        else if (on_edge(d)) key.insert(key.end(),{d.center.x,d.center.z,d.reach.x,d.reach.z});
    }
    for (const auto& entry : kept)
        if (key == entry.key && !entry.label.empty()) return entry;
    auto& cache = kept[oldest];
    oldest = (oldest+1)%kept.size();
    const int n = Regions::side;
    cache.key = key;
    cache.label.assign(size_t(n)*n,-1);
    // Cliff edges: across[j*(n+1)+i] closes the line x = west+i*cell in row j,
    // along[j*n+i] the line z = -limit+j*cell in column i.
    std::vector<char> across(size_t(n)*(n+1),0), along(size_t(n)*(n+1),0);
    for (const auto& d : obstacles) {
        if (!on_edge(d)) continue;
        if (d.reach.z) {
            const int i = (d.center.x-west)/cell;
            for (int j=(d.center.z-d.reach.z+limit)/cell; j<(d.center.z+d.reach.z+limit)/cell; ++j)
                if (i >= 0 && i <= n && j >= 0 && j < n) across[size_t(j)*(n+1)+i] = 1;
        } else {
            const int j = (d.center.z+limit)/cell;
            for (int i=(d.center.x-d.reach.x-west)/cell; i<(d.center.x+d.reach.x-west)/cell; ++i)
                if (j >= 0 && j <= n && i >= 0 && i < n) along[size_t(j)*n+i] = 1;
        }
    }
    for (const auto& d : obstacles) {
        if (!on_grid(d)) continue;
        const int h = d.radius-unit_radius;
        const int i0 = (d.center.x-h-west)/cell, j0 = (d.center.z-h+limit)/cell, k = 2*h/cell;
        for (int j=std::max(0,j0); j<std::min(n,j0+k); ++j)
            for (int i=std::max(0,i0); i<std::min(n,i0+k); ++i) cache.label[size_t(j)*n+i] = 0;
    }
    int next = 0;
    std::vector<int> stack;
    for (int first=0; first<n*n; ++first) {
        if (cache.label[first] != -1) continue;
        cache.label[first] = ++next;
        stack.push_back(first);
        while (!stack.empty()) {
            int c = stack.back();
            stack.pop_back();
            int i = c%n, j = c/n;
            for (auto [di,dj] : {std::pair{1,0},{-1,0},{0,1},{0,-1}}) {
                int a = i+di, b = j+dj;
                if (a < 0 || b < 0 || a >= n || b >= n || cache.label[size_t(b)*n+a] != -1) continue;
                if (di ? across[size_t(j)*(n+1)+std::max(i,a)] : along[size_t(std::max(j,b))*n+i]) continue;
                cache.label[size_t(b)*n+a] = next;
                stack.push_back(b*n+a);
            }
        }
    }
    return cache;
}

inline Path route(Point start, Point goal, const Obstacles& obstacles, int range=0) {
    if (!range) {
        // Nobody stands on a goal that touches what blocks.
        if (!clear(goal,goal,obstacles)) return {};
        const auto& areas = regions(obstacles);
        const int from = areas.at(start), to = areas.at(goal);
        if (from && to != from) return {};
    }
    auto path = search(start,goal,obstacles,50,100000,range);
    if (path.empty()) path = search(start,goal,obstacles,25,100000,range);
    return path;
}

// Find a two-way opening between aligned obstacle footprints.
inline Path passing_lane(Point start, Point goal, Point opposing, const Obstacles& terrain, bool& single_file) {
    int dx=goal.x-start.x, dz=goal.z-start.z;
    bool diagonal=std::abs(std::abs(dx)-std::abs(dz))*4<std::max(std::abs(dx),std::abs(dz));
    bool vertical=std::abs(dz)>std::abs(dx);
    int slope=(dx>0)==(dz>0) ? 1 : -1;
    auto project=[](int value){return int(std::lround(value/std::sqrt(2.0)));};
    auto axes=[&](Point p){
        if(diagonal) return Point{project(p.x+slope*p.z),project(p.z-slope*p.x)};
        return vertical ? Point{p.z,p.x} : p;
    };
    auto world=[&](Point p){
        if(diagonal) return Point{project(p.x-slope*p.z),project(p.z+slope*p.x)};
        return vertical ? Point{p.z,p.x} : p;
    };
    start=axes(start);
    goal=axes(goal);
    int dir=goal.x>start.x ? 1 : -1;
    int right=vertical && !diagonal ? -dir : dir;
    for(auto a:terrain) for(auto b:terrain) {
        if(a.reach!=Point{} || b.reach!=Point{}) continue; // Cliffs make no gate
        auto p=axes(a.center), q=axes(b.center);
        if(std::abs(p.x-q.x)>2 || (p.x-start.x)*dir<900 || (goal.x-p.x)*dir<900) continue;
        // Across a 45-degree route a square reaches out to its corner.
        auto extent=[&](const Disc& d){ return diagonal && d.square ? (d.radius-unit_radius)*1414/1000+unit_radius : d.radius; };
        int lo=p.z+extent(a), hi=q.z-extent(b);
        if(hi-lo<60 || hi-lo>400) continue;
        int mid=(lo+hi)/2;
        if(std::abs(mid-start.z)>500 || std::abs(mid-goal.z)>500) continue;
        // Cells two apart with a third between them leave no opening.
        if(!clear(world({p.x,mid}),world({p.x,mid}),terrain)) continue;
        if((axes(opposing).x-p.x)*dir<900) continue;
        single_file = hi-lo < 220;
        Path lane;
        for(auto [forward,side]:{Point{-350,100},Point{200,100},Point{550,1250},Point{1900,1250}}) {
            auto point=world({p.x+dir*forward,mid+right*(single_file && side==100 ? 0 : side)});
            if(!inside(point) || !clear(lane.empty()?point:lane.back(),point,terrain)) return {};
            lane.push_back(point);
        }
        return lane;
    }
    return {};
}

struct Line {
    bool along_z;
    std::vector<Point> slots;
};

// Try both orientations at the click, then search concentric square rings.
// Slots must also be allowed, when a test is given (the level of the click).
inline Line formation(Point goal, int half, bool preferred, const Obstacles& blocked,
                      const std::function<bool(Point)>& allowed = {}) {
    Line line{};
    auto fits = [&](Point center, bool along_z) {
        line.along_z = along_z;
        line.slots.clear();
        for (int offset=-half; offset<=half; offset+=150) {
            Point p{center.x+(along_z ? 0 : offset),center.z+(along_z ? offset : 0)};
            if (!inside(p) || !clear(p,p,blocked) || (allowed && !allowed(p))) return false;
            line.slots.push_back(p);
        }
        return true;
    };
    auto place = [&](Point p) {
        return inside(p) && (fits(p,preferred) || (half && fits(p,!preferred)));
    };
    if (place(goal)) return line;
    for (int r=25; r<=2*limit; r+=25) {
        for (int d=0; d<=r; d+=25) {
            for (int side : {-1,1}) for (int sign : {-1,1}) {
                if (place({goal.x+side*r,goal.z+sign*d}) ||
                    place({goal.x+sign*d,goal.z+side*r})) return line;
            }
        }
    }
    return {};
}
}
