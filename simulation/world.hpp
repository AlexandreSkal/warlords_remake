#pragma once
#include <algorithm>
#include <cstdlib>
#include <cstdint>
#include <map>
#include <string>
#include <vector>

struct Entity {
    int id;
    std::string type;
    int64_t x100, z100;
    Entity(int id, const std::string& type, int x, int z)
        : id(id), type(type), x100(100LL*x), z100(100LL*z) {}
    bool operator==(const Entity&) const = default;
};

class World {
    uint64_t tick_ = 0;
    std::multimap<uint64_t, Entity> pending;
    std::vector<Entity> active;

    struct Destination { int x100, z100; };
    std::map<int, Destination> orders;

    void advance_units() {
        constexpr int speed = 15; // hundredths per tick
        for (auto& unit : active) {
            auto order = orders.find(unit.id);
            if (order == orders.end()) continue;
            auto dx = order->second.x100 - unit.x100;
            auto dz = order->second.z100 - unit.z100;
            // Integer octagonal approximation keeps diagonal speed close to axial.
            auto distance = std::max(std::abs(dx), std::abs(dz))
                          + 3 * std::min(std::abs(dx), std::abs(dz)) / 8;
            if (distance <= speed) {
                unit.x100 += dx;
                unit.z100 += dz;
                orders.erase(order);
            } else {
                unit.x100 += speed * dx / distance;
                unit.z100 += speed * dz / distance;
            }
        }
    }

public:
    bool move_to(int id, int x100, int z100) {
        for (const auto& entity : active) {
            if (entity.id == id && entity.type == "unit") {
                orders[id] = {x100, z100};
                return true;
            }
        }
        return false;
    }

    void reset() { *this = World{}; }
    uint64_t tick() const { return tick_; }

    void schedule(uint64_t tick, Entity entity) {
        if (tick <= tick_) return;
        pending.emplace(tick, entity);
    }

    void step() {
        ++tick_;
        advance_units();
        while (!pending.empty() && pending.begin()->first == tick_) {
            active.push_back(pending.begin()->second);
            pending.erase(pending.begin());
        }
    }

    const std::vector<Entity>& snapshot() const { return active; }
};
