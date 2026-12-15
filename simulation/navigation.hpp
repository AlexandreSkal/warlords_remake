#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <map>
#include <queue>
#include <vector>

namespace nav {
constexpr int limit = 1800;
struct Point {
    int x, z;
    auto operator<=>(const Point&) const = default;
};
using Path = std::deque<Point>;
struct Disc { Point center; int radius; };
using Obstacles = std::vector<Disc>;

inline int64_t square(int64_t n) { return n*n; }
inline int64_t distance2(Point a, Point b) {
    return square(a.x-b.x) + square(a.z-b.z);
}
inline bool inside(Point p) {
    return p.x >= -limit && p.x <= limit && p.z >= -limit && p.z <= limit;
}

// Test the whole segment against expanded obstacle footprints.
inline bool clear(Point a, Point b, const Obstacles& obstacles) {
    auto length = distance2(a,b);
    for (auto [c,r] : obstacles) {
        if (c.x < std::min(a.x,b.x)-r || c.x > std::max(a.x,b.x)+r ||
            c.z < std::min(a.z,b.z)-r || c.z > std::max(a.z,b.z)+r) continue;
        int dx = b.x-a.x, dz = b.z-a.z;
        int dot = dx*(c.x-a.x) + dz*(c.z-a.z);
        if (dot <= 0 || dot >= length) {
            if (distance2(dot <= 0 ? a : b,c) < square(r)) return false;
        } else if (square(dx*(c.z-a.z)-dz*(c.x-a.x)) < square(r)*length) return false;
    }
    return true;
}

// Search a half-unit lattice anchored at the current position. Take a
// straight shortcut to the exact destination as soon as it becomes visible.
inline Path route(Point start, Point goal, const Obstacles& obstacles) {
    if (!inside(start) || !inside(goal)) return {};
    if (clear(start,goal,obstacles)) return {goal};
    std::map<Point,Point> parent{{start,start}};
    using Entry = std::pair<int64_t,Point>;
    std::priority_queue<Entry,std::vector<Entry>,std::greater<Entry>> open;
    open.emplace(0,start);
    while (!open.empty()) {
        auto current = open.top().second;
        open.pop();
        if (clear(current,goal,obstacles)) {
            Path path{goal};
            while (current != start) {
                path.push_front(current);
                auto next = parent.at(current);
                while (next != start && clear(parent.at(next),current,obstacles))
                    next = parent.at(next);
                current = next;
            }
            return path;
        }
        for (int dx : {-50,0,50}) for (int dz : {-50,0,50}) {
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
}
