#pragma once
#include <cstdint>
#include <map>
#include <string>
#include <vector>

struct Entity {
    int id;
    std::string type;
    int x, z;
    bool operator==(const Entity&) const = default;
};

class World {
    uint64_t tick_ = 0;
    std::multimap<uint64_t, Entity> pending;
    std::vector<Entity> active;

public:
    void reset() { *this = World{}; }
    uint64_t tick() const { return tick_; }

    void schedule(uint64_t tick, Entity entity) {
        if (tick <= tick_) return;
        pending.emplace(tick, entity);
    }

    void step() {
        ++tick_;
        while (!pending.empty() && pending.begin()->first == tick_) {
            active.push_back(pending.begin()->second);
            pending.erase(pending.begin());
        }
    }

    const std::vector<Entity>& snapshot() const { return active; }
};
