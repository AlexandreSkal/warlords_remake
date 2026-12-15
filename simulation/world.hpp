#pragma once
#include "navigation.hpp"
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

    std::map<int, nav::Path> orders;
    nav::Obstacles trees;

    static nav::Point position(const Entity& e) {
        return {int(e.x100), int(e.z100)};
    }

    nav::Obstacles obstacles(int mover = 0) const {
        auto result = trees;
        for (const auto& e : active) {
            if (e.type == "building") result.push_back({position(e), 257});
            else if (mover && e.id != mover) result.push_back({position(e), 110});
        }
        return result;
    }

    void advance_units() {
        constexpr int speed = 15; // hundredths per tick
        for (auto& unit : active) {
            auto order = orders.find(unit.id);
            if (order == orders.end()) continue;
            auto dx = order->second.front().x - unit.x100;
            auto dz = order->second.front().z - unit.z100;
            // Integer octagonal approximation keeps diagonal speed close to axial.
            auto distance = std::max(std::abs(dx), std::abs(dz))
                          + 3 * std::min(std::abs(dx), std::abs(dz)) / 8;
            auto from = position(unit);
            auto next = order->second.front();
            if (distance > speed) {
                next.x = from.x + speed * dx / distance;
                next.z = from.z + speed * dz / distance;
            }
            auto occupied = obstacles(unit.id);
            if (!nav::clear(from,next,occupied)) {
                auto goal = order->second.back();
                if (nav::clear(goal,goal,occupied)) {
                    auto detour = nav::route(from,goal,occupied);
                    if (!detour.empty()) order->second = std::move(detour);
                }
                continue;
            }
            unit.x100 = next.x;
            unit.z100 = next.z;
            if (distance <= speed) {
                order->second.pop_front();
                if (order->second.empty()) orders.erase(order);
            }
        }
    }

public:
    void add_tree(nav::Point tree) { trees.push_back({tree, 147}); }

    bool move_to(int id, int x100, int z100) {
        for (const auto& entity : active) {
            if (entity.id == id && entity.type == "unit") {
                auto path = nav::route(position(entity), {x100,z100}, obstacles());
                if (path.empty()) return false;
                orders[id] = std::move(path);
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
