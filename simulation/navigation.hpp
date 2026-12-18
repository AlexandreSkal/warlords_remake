#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <map>
#include <queue>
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
struct Disc { Point center; int radius; };
using Obstacles = std::vector<Disc>;

inline int64_t square(int64_t n) { return n*n; }
inline int64_t distance2(Point a, Point b) {
    return square(a.x-b.x) + square(a.z-b.z);
}
inline bool inside(Point p) {
    return p.x >= west && p.x <= east && p.z >= -limit && p.z <= limit;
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

inline Path route(Point start, Point goal, const Obstacles& obstacles, int range=0) {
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
        auto p=axes(a.center), q=axes(b.center);
        if(std::abs(p.x-q.x)>2 || (p.x-start.x)*dir<900 || (goal.x-p.x)*dir<900) continue;
        int lo=p.z+a.radius, hi=q.z-b.radius;
        if(hi-lo<60 || hi-lo>400) continue;
        int mid=(lo+hi)/2;
        if(std::abs(mid-start.z)>500 || std::abs(mid-goal.z)>500) continue;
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
inline Line formation(Point goal, int half, bool preferred, const Obstacles& blocked) {
    Line line{};
    auto fits = [&](Point center, bool along_z) {
        line.along_z = along_z;
        line.slots.clear();
        for (int offset=-half; offset<=half; offset+=150) {
            Point p{center.x+(along_z ? 0 : offset),center.z+(along_z ? offset : 0)};
            if (!inside(p) || !clear(p,p,blocked)) return false;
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
