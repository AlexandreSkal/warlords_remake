#pragma once
#include "navigation.hpp"

enum class Sight { Unseen, Explored, Visible };

// What one team has seen, as the last tick each one-unit cell was in sight.
class Vision {
public:
    static constexpr int side = 2*nav::limit/100;

    void reveal(nav::Point eye, int radius) {
        const int west = column(eye.x-radius), east = column(eye.x+radius);
        const int north = row(eye.z-radius), south = row(eye.z+radius);
        for (int r=north; r<=south; ++r)
            for (int col=west; col<=east; ++col)
                if (nav::distance2(eye,center(col,r)) <= nav::square(radius))
                    seen[r*side+col] = now;
    }

    void advance(uint64_t tick) { now = tick; }
    uint64_t last_seen(nav::Point p) const { return seen[row(p.z)*side+column(p.x)]; }
    Sight at(int cell) const {
        return !seen[cell] ? Sight::Unseen : seen[cell] == now ? Sight::Visible : Sight::Explored;
    }
    Sight at(nav::Point p) const { return at(row(p.z)*side+column(p.x)); }

private:
    std::vector<uint64_t> seen = std::vector<uint64_t>(side*side);
    uint64_t now = 0;

    static int column(int x) { return std::clamp((x-nav::west)/100,0,side-1); }
    static int row(int z) { return std::clamp((z+nav::limit)/100,0,side-1); }
    static nav::Point center(int col, int row) {
        return {100*col+50+nav::west,100*row+50-nav::limit};
    }
};
