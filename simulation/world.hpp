#pragma once
#include "elevation.hpp"
#include "navigation.hpp"
#include "vision.hpp"
#include <algorithm>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <deque>
#include <optional>
#include <string>
#include <tuple>
#include <vector>

#include "catalog.hpp"
#include "human_buildings.hpp"
#include "human_combat.hpp"
#include "human_spells.hpp"
#include <random>

struct Entity {
    int id;
    std::string type;
    int64_t x100, z100;
    Stats stats;
    int hp;
    uint64_t ready = 0;
    bool aggressive = false, auto_target = false;
    uint64_t terror_until = 0, fireproof_until = 0;
    int mana8 = 0; // In eighths of a point; mages start full
    bool turned = false; // A long footprint (a gate) runs along z, not x (T118)
    Entity(int id, const std::string& type, int x, int z, Stats stats = {})
        : id(id), type(type), x100(100LL*x), z100(100LL*z), stats(stats), hp(stats.max_hp) {
        if (type == "unit" && caster(stats.role)) mana8 = mana_max*mana_scale;
        // Untyped sandbox actors take the built-in traits of their role.
        if (type == "unit" && !stats.combat) {
            this->stats.flier = flies(stats.role);
            this->stats.cavalry = cavalry(stats.role);
        }
        if (const auto* made = building_type(type)) {
            auto& s = this->stats;
            hp = s.max_hp = made->hits;
            s.damage = made->damage;
            s.range100 = made->range100;
            s.combat = made->combat;
            s.piercing = made->piercing;
            s.crushing = made->crushing;
            s.slashing = made->slashing;
            s.fire = made->fire;
            s.magic = made->magic;
        }
    }
    bool operator==(const Entity&) const = default;
};

// A mine. Its owner is paid over time, and more with Peasants inside.
struct Deposit {
    static constexpr size_t room = 8;
    std::string kind;
    nav::Point location;
    int left;
    int level = 1;                // 1 to 3
    int team = 0;                 // 0 is neutral
    std::vector<Entity> inside{}; // Off the map while they work
    int earned = 0;               // Fractions of a resource, in 1/400
    int max_hp() const { return 300 + 100*level; }
    static constexpr int rebuild_ticks = 240*20;
    int rebuilding = 0;
    int hp = max_hp();
    bool present() const { return hp || rebuilding; }
    bool available() const { return hp > 0; }
    struct Observation { int left, team, workers, hp, rebuilding; };
    std::map<int,Observation> seen{};
    Observation state() const { return {left,team,int(inside.size()),hp,rebuilding}; }
    Observation remembered(int viewer) const {
        if (!seen.contains(viewer)) return {};
        auto last = seen.at(viewer);
        // Loss of control is known without disclosing the new owner.
        if (last.team == viewer && team != viewer) last.team = last.workers = 0;
        return last;
    }
    // Each Peasant adds 0.25 per second.
    int rate() const { return !left ? 10 : (level == 1 ? 10 : level == 2 ? 20 : 40) + 5*int(inside.size()); }
};

struct Site {
    int builder = 0;
    int construction = 0;
    int level = 1, upgrading = 0;
    std::deque<Role> queue;
    int remaining = 0;
    std::optional<nav::Point> rally; // Where recruits go
    std::vector<Entity> crew; // Units inside a tower
    int target = 0;           // Enemy a tower was told to prefer
    std::string race = "Human"; // Only its own race can use it
    std::string studying;     // Research under way, by code
    int study_left = 0;
    std::vector<Role> cycle;  // Types on repeat, in the order marked (T113)
    size_t cycle_next = 0;    // Place after the last trained, taken modulo the cycle size
    bool locked = false;      // A gate its owner closed to everyone (T114)
    bool shut = false;        // Locked and empty: nobody passes
    int queued() const { return int(queue.size()); }
};

// An entity as one team knows it. Out of sight, it is a memory of a building.
struct Sighting {
    Entity entity;
    bool visible;
};

// How a tower fights with the crew it holds.
struct Tower {
    int combat, damage, range100, speed;
    DamageType type;
    bool operator==(const Tower&) const = default;
};

struct Shot {
    int from, to;
    DamageType type;
};

class World {
    int64_t next_id = 1;
    Catalog catalog_ = Catalog::builtin();
    const RecruitType* recruit_type(Role role, const std::string& site = "") const { return catalog_.recruit(role,site); }
    std::map<int,Site> buildings;

    // Leave any site, tower or mine this unit was busy with.
    void stop_building(int id) {
        for (auto& [site,work] : buildings)
            if (work.builder == id) work.builder = 0;
        boarding.erase(id);
        mine_attacks.erase(id);
        conversions.erase(id);
        repairs.erase(id);
    }

    std::map<int,int> repairs; // Peasant or Hero, then the building it mends

    // Repairers next to their building add a hit point every repair_ticks.
    void mend() {
        std::erase_if(repairs,[&](const auto& pair) {
            const auto* site = find(pair.second);
            if (site && site->hp < site->stats.max_hp && buildings.contains(pair.second)) return false;
            orders.erase(pair.first);
            return true;
        });
        if (tick_ % catalog_.rules.repair_ticks) return;
        for (auto [id,site] : repairs) {
            auto* building = find(site);
            if (orders.contains(id) || !beside(position(*find(id)),box(*building))) continue;
            building->hp = std::min(building->stats.max_hp,building->hp+1);
        }
    }

    static constexpr size_t tower_places = 4;
    std::map<int,int> boarding; // Units walking to a tower they will enter

    // A footprint: its center and half sides along x and z, in hundredths
    // (T106). Footprints are squares, except long ones such as the gate, which
    // run along x, or along z when turned (T118).
    struct Box { nav::Point center; int hx, hz; };
    Box box(const std::string& kind, nav::Point p, bool turned = false) const {
        const int depth = cells(kind), length = catalog_.rules.length(kind);
        return {p,(turned ? depth : length)*nav::cell/2,(turned ? length : depth)*nav::cell/2};
    }
    Box box(const Entity& e) const { return box(e.type,position(e),e.turned); }
    Box mine_box(nav::Point p) const { return {p,mine_body(),mine_body()}; }
    // The squares a box is made of: itself, or squares as deep as a long box
    // along its length. Reach and range are measured to the nearest of them.
    static std::vector<Box> squares(const Box& b) {
        if (b.hx == b.hz) return {b};
        const int h = std::min(b.hx,b.hz);
        const bool along_x = b.hx > b.hz;
        const int end = (along_x ? b.hx : b.hz) - h;
        std::vector<Box> parts;
        for (int d=-end; ; d+=2*h) {
            d = std::min(d,end);
            parts.push_back({{b.center.x+(along_x ? d : 0),b.center.z+(along_x ? 0 : d)},h,h});
            if (d == end) break;
        }
        return parts;
    }
    // A footprint as obstacles for unit centers.
    static void block(nav::Obstacles& result, const Box& b) {
        for (const auto& part : squares(b)) result.push_back({part.center,part.hx+nav::unit_radius,true});
    }
    // Whether p lies within reach of a footprint: of the center of one of its
    // squares, plus half that square's side.
    static bool within(nav::Point p, const Box& b, int64_t reach) {
        const auto parts = squares(b);
        return std::any_of(parts.begin(),parts.end(),[&](const Box& part) {
            return nav::distance2(p,part.center) <= nav::square(reach+part.hx);
        });
    }
    int cells(const std::string& kind) const { return catalog_.rules.footprint(kind); }
    int mine_body() const { return cells("mine")*nav::cell/2; }
    // A Peasant this close to a mine's edge goes in: room for two side by side
    // in front of the same spot.
    static constexpr int mine_door = 160;
    // How close a melee or missile unit must come to a mine's center.
    int mine_reach(const Entity& unit) const { return unit.stats.range100 + mine_body() - nav::unit_radius; }
    // Next to a footprint: within margin of its edge along each axis.
    static bool beside(nav::Point p, const Box& b, int margin = 108) {
        return std::abs(p.x-b.center.x) <= b.hx+margin && std::abs(p.z-b.center.z) <= b.hz+margin;
    }
    // A unit's body at p reaches into the footprint.
    static bool touches(nav::Point p, const Box& b) {
        const int64_t dx = std::max<int64_t>(0,std::abs(p.x-b.center.x)-b.hx), dz = std::max<int64_t>(0,std::abs(p.z-b.center.z)-b.hz);
        return dx*dx + dz*dz < nav::square(nav::unit_radius);
    }
    // Two footprints share some area.
    static bool overlap(const Box& a, const Box& b) {
        return std::abs(a.center.x-b.center.x) < a.hx+b.hx && std::abs(a.center.z-b.center.z) < a.hz+b.hz;
    }
    // Where an n-cell footprint asked for at p lands.
    static nav::Point snapped(nav::Point p, int n) { return {nav::snap(p.x,n),nav::snap(p.z,n)}; }

    bool has_room(int id) const {
        auto site = buildings.find(id);
        return site != buildings.end() && !site->second.construction && site->second.crew.size() < tower_places;
    }

    void board() {
        const auto walking = boarding;
        for (auto [id,tower] : walking) {
            if (!has_room(tower)) {
                orders.erase(id);
                boarding.erase(id);
                continue;
            }
            auto unit = std::find_if(active.begin(),active.end(),[id](const Entity& e) { return e.id == id; });
            const auto& door = *find(tower);
            // Two units from the wall, so that nobody can stand in the doorway.
            // Towers are square.
            if (nav::distance2(position(*unit),position(door)) > nav::square(box(door).hx+200)) {
                if (!orders.contains(id)) boarding.erase(id);
                continue;
            }
            buildings.at(tower).crew.push_back(*unit);
            orders.erase(id);
            boarding.erase(id);
            std::erase_if(targets,[&](const auto& pair) { return pair.first == id || pair.second == id; });
            active.erase(unit);
        }
    }

    // Put a unit back on the map around a building, if there is space.
    bool step_out(Entity unit, nav::Point door, int reach) {
        const auto blocked = obstacles(-1);
        const int slant = reach*5/7;
        for (auto d : {nav::Point{0,reach},{reach,0},{-reach,0},{0,-reach},
                       {slant,slant},{-slant,slant},{slant,-slant},{-slant,-slant}}) {
            nav::Point p{door.x+d.x,door.z+d.z};
            if (!nav::inside(p) || !nav::clear(p,p,blocked)) continue;
            unit.x100 = p.x;
            unit.z100 = p.z;
            active.push_back(unit);
            return true;
        }
        return false;
    }

    std::vector<Shot> fired;

    // Towers pick the enemy they were told to, or else the closest in range.
    void man_towers(std::map<int,int64_t>& damage) {
        for (auto& [id,site] : buildings) {
            const auto* base = find(id);
            const auto* type = building_type(base->type);
            if (!type->range100 || site.construction) continue;
            const auto arms = tower(id);
            auto stats = base->stats;
            stats.combat = arms.combat;
            stats.damage = arms.damage;
            stats.range100 = arms.range100;
            stats.type = arms.type;
            stats.missile = true;
            auto armed = *base;
            armed.stats = stats;
            if (site.target && !find(site.target)) site.target = 0;
            const Entity* victim = nullptr;
            for (const auto& e : active) {
                const bool fights = e.type == "unit" || (e.id == site.target && buildings.contains(e.id));
                if (!fights || e.stats.team == base->stats.team || !e.hp ||
                    !sees(base->stats.team,e) || !in_range(armed,e)) continue;
                if (e.id == site.target) { victim = &e; break; }
                if (!victim || nav::distance2(position(*base),position(e)) <
                               nav::distance2(position(*base),position(*victim))) victim = &e;
            }
            if (!victim || tick_ < base->ready) continue;
            const bool adjacent = nav::distance2(position(*base),position(*victim)) < 200*200;
            damage[victim->id] += from_above(armed,*victim,strike_damage(stats,victim->stats,1+combat_roll()%100,adjacent));
            find(id)->ready = tick_ + 160/(7+arms.speed);
            fired.push_back({id,victim->id,arms.type});
        }
    }

    bool spawn_recruit(const Entity& site, Role role) {
        if (next_id > INT32_MAX) return false;
        auto blocked = layer_obstacles(-1, catalog_.stats(role).flier);
        auto origin = position(site);
        // Beside each side of the footprint, then by its corners.
        const auto shape = box(site);
        const int sx = shape.hx+100, sz = shape.hz+100, cx = shape.hx+60, cz = shape.hz+60;
        for (auto delta : {nav::Point{0,sz},{sx,0},{-sx,0},{0,-sz},
                           {cx,cz},{-cx,cz},{cx,-cz},{-cx,-cz}}) {
            nav::Point p{origin.x+delta.x,origin.z+delta.z};
            if (!nav::inside(p) || !nav::clear(p,p,blocked)) continue;
            auto stats = catalog_.stats(role);
            stats.team = site.stats.team;
            for (const auto& code : learned(stats.team)) improve(stats,code);
            Entity unit{int(next_id++),"unit",0,0,stats};
            unit.x100 = p.x;
            unit.z100 = p.z;
            auto rally = buildings.at(site.id).rally;
            active.push_back(unit); // Invalidates site
            if (rally) send_to_flag(unit,*rally);
            return true;
        }
        return false;
    }

    // Peasants flagged to a known deposit start gathering there.
    void send_to_flag(const Entity& unit, nav::Point flag) {
        if (unit.stats.role == Role::Peasant)
            for (size_t i=0; i<nodes.size(); ++i)
                if (nav::distance2(nodes[i].location,flag) <= 100*100 &&
                    sight(unit.stats.team,nodes[i].location) != Sight::Unseen &&
                    gather(unit.id,i,unit.stats.team)) return;
        move_group({unit.id},flag.x,flag.z);
    }

    void produce() {
        for (auto& [id,site] : buildings) {
            if (site.upgrading) {
                if (!--site.upgrading) {
                    ++site.level;
                    auto* palace = find(id);
                    palace->hp += 100;
                    palace->stats.max_hp += 100;
                }
                continue;
            }
            if (site.construction) {
                if (site.builder && !orders.contains(site.builder) &&
                    beside(position(*find(site.builder)),box(*find(id)))) {
                    if (!--site.construction) site.builder = 0;
                }
                continue;
            }
            if (!site.studying.empty()) {
                if (!--site.study_left) {
                    learn(team_of(id),site.studying);
                    site.studying.clear();
                }
                continue;
            }
            if (!site.queued()) {
                feed(id);
                continue;
            }
            if (site.remaining) --site.remaining;
            if (!site.remaining && spawn_recruit(*find(id),site.queue.front())) {
                site.queue.pop_front();
                if (site.queued()) site.remaining = recruit_type(site.queue.front(),find(id)->type)->ticks;
                else feed(id);
            }
        }
    }

    struct Job { size_t node; nav::Point spot; }; // A Peasant on its way to a mine
    std::vector<Deposit> nodes;
    std::map<int,Job> jobs;
    std::map<int,size_t> mine_attacks;

    void strike_mines() {
        for (auto [id,index] : mine_attacks) {
            auto& node = nodes[index];
            auto* unit = find(id);
            if (!unit || !node.available() || tick_ < unit->ready ||
                nav::distance2(position(*unit),node.location) > nav::square(mine_reach(*unit))) continue;
            unit->ready = tick_ + unit->stats.period;
            node.hp = std::max(0,node.hp-unit->stats.damage);
            if (node.hp) continue;
            int team = unit->stats.team;
            int reward = std::min(node.left,75 << (node.level-1));
            auto& wallet = stock[team][node.kind];
            wallet += std::min<int64_t>(reward,std::max<int64_t>(0,capacity(team)-wallet));
            node.left = std::max(0,node.left-2*reward);
            if (node.left) node.rebuilding = Deposit::rebuild_ticks;
            node.inside.clear();
            const int owner = node.team;
            node.team = node.earned = 0;
            node.seen[team] = node.state();
            if (owner) node.seen[owner] = node.state();
        }
        std::erase_if(mine_attacks,[&](const auto& pair) {
            const auto& mine = nodes[pair.second];
            if (mine.available()) return false;
            // A distant attacker keeps marching until its team learns of the loss.
            int team = team_of(pair.first);
            if (sight(team,mine.location)!=Sight::Visible && mine.remembered(team).hp) return false;
            orders.erase(pair.first);
            return true;
        });
    }
    std::map<int,std::map<std::string,int64_t>> stock;

    int capacity(int team) const { return 500 + 500*std::max(1,level(team)); }

    void harvest() {
        for (auto it=jobs.begin(); it!=jobs.end();) {
            auto [id,job] = *it++;
            const auto& node = nodes[job.node];
            if (!node.left || node.team != find(id)->stats.team) {
                jobs.erase(id);
                orders.erase(id);
            } else if (beside(position(*find(id)),mine_box(node.location),mine_door)) work_in(id,job.node);
            else if (!orders.contains(id)) jobs.erase(id);
        }
        for (auto& node : nodes) {
            if (!node.team || balance(node.kind,node.team) >= capacity(node.team)) continue;
            node.earned += node.rate() + income_bonus(knows(node.team,"PIB0"),knows(node.team,"PIB1"),knows(node.team,"PIB2"));
            const int paid = node.earned/400;
            if (!paid) continue;
            node.earned %= 400;
            stock[node.team][node.kind] += paid;
            if (!node.left) continue;
            node.left -= paid;
            if (node.left) continue;
            // A dry mine remains in place, but no longer needs workers.
            for (auto& worker : node.inside) {
                auto free = nav::formation(node.location,0,false,obstacles(-1));
                if (free.slots.empty()) break;
                worker.x100 = free.slots.front().x;
                worker.z100 = free.slots.front().z;
                active.push_back(worker);
            }
            node.inside.clear();
        }
    }

    void work_in(int id, size_t index) {
        nodes[index].inside.push_back(*find(id));
        std::erase_if(targets,[&](const auto& pair) {
            if (pair.second != id) return false;
            orders.erase(pair.first);
            return true;
        });
        orders.erase(id);
        jobs.erase(id);
        leave_tour(id);
        std::erase_if(active,[&](const Entity& e) { return e.id == id; });
    }

    std::map<int,int> conversions;     // Ticks left for a Hero or Palace

    // How far one conversion works, in hundredths; 0 for those who cannot convert.
    int reach(const Entity& e) const {
        const auto& rules = catalog_.rules;
        if (e.type == "palace") return rules.palace_radius;
        if (e.type == "unit" && e.stats.role == Role::Hero)
            return std::max(0,rules.hero_radius + rules.radius_per_command*(e.stats.command-rules.base_command));
        return 0;
    }

    // Holy Relic makes conversions a quarter faster.
    int conversion_time(const Entity& e) const {
        const int ticks = e.type == "palace" ? catalog_.rules.palace_convert_ticks : catalog_.rules.convert_ticks;
        return knows(e.stats.team,"PHOC") ? ticks*3/4 : ticks;
    }

    bool claimable(const Deposit& node, int team) const {
        return (fog ? node.remembered(team).hp > 0 : node.available()) && node.team != team && sight(team,node.location) != Sight::Unseen;
    }

    // Enemy buildings a converter knows of and stands close enough to.
    std::vector<int> buildings_in_reach(const Entity& e) const {
        std::vector<int> ids;
        const int team = e.stats.team;
        for (const auto& b : active)
            if (buildings.contains(b.id) && b.stats.team != team && (b.stats.team != 0 || temple(b.type)) && knows(team,b) &&
                within(position(e),box(b),reach(e)))
                ids.push_back(b.id);
        return ids;
    }

    bool anything_in_reach(const Entity& e) const {
        return !buildings_in_reach(e).empty() ||
            std::any_of(nodes.begin(),nodes.end(),[&](const auto& node) { return in_reach(e,node); });
    }

    // A converted building keeps its hit points and level. Its work is lost
    // without refund and its garrison is put out.
    void take_over(int id, int team) {
        auto& site = buildings.at(id);
        const int old = find(id)->stats.team;
        unload(id,0,old);
        for (auto& unit : site.crew) {
            unit.x100 = find(id)->x100;
            unit.z100 = find(id)->z100 + box(*find(id)).hz + 60;
            active.push_back(unit); // Invalidates pointers
        }
        site.crew.clear();
        site.queue.clear();
        site.cycle.clear();
        site.cycle_next = 0;
        site.remaining = site.upgrading = site.study_left = site.target = 0;
        site.studying.clear();
        site.rally.reset();
        site.builder = 0;
        site.locked = site.shut = false;
        conversions.erase(id);
        targets.erase(id);
        std::erase_if(targets,[&](const auto& pair) { return pair.second == id && team_of(pair.first) == team; });
        find(id)->stats.team = team;
    }

    bool in_reach(const Entity& e, const Deposit& node) const {
        return claimable(node,e.stats.team) && nav::distance2(position(e),node.location) <= nav::square(reach(e));
    }

    void convert_mines() {
        // Someone on the spot with nothing left to take stops at once.
        std::erase_if(conversions,[&](const auto& entry) {
            return !orders.contains(entry.first) && !anything_in_reach(*find(entry.first));
        });
        std::vector<int> finished;
        for (auto& [id,left] : conversions)
            if (!orders.contains(id) && --left <= 0) finished.push_back(id);
        for (int id : finished) {
            conversions.erase(id);
            const auto& owner = *find(id);
            const int team = owner.stats.team;
            for (auto& node : nodes) {
                if (!node.available() || !in_reach(owner,node)) continue;
                node.team = team;
                node.earned = 0;
                node.inside.clear(); // The old owner's Peasants die
            }
            for (int building : buildings_in_reach(owner)) take_over(building,team);
        }
    }

    uint64_t tick_ = 0;
    std::multimap<uint64_t, Entity> pending;
    std::vector<Entity> active;

    struct Order {
        nav::Path path, remaining;
        uint64_t depart = 0, crossing = 0, wait_for = 0;
        Order() = default;
        Order(nav::Path route):path(std::move(route)) {}
    };
    std::map<int,Order> orders;
    uint64_t crossing_sequence = 0;
    nav::Obstacles trees;
    nav::Elevation land; // Heights, ramps and cliffs (T107)
    std::map<int,int> targets;
    std::map<int,uint64_t> no_way; // When to look again for a path to the target

    Entity* find(int id) {
        for (auto& e : active) if (e.id == id) return &e;
        return nullptr;
    }
    const Entity* find(int id) const {
        for (const auto& e : active) if (e.id == id) return &e;
        return nullptr;
    }

    bool in_range(const Entity& a, const Entity& b) const {
        if (b.type == "unit") return nav::distance2(position(a),position(b)) <= nav::square(int64_t(a.stats.range100));
        return within(position(a),box(b),int64_t(a.stats.range100)-55);
    }

    bool fog = false;
    std::map<int,Vision> visions;
    std::map<int,std::map<int,Entity>> memories;

    bool sees(int team, const Entity& e) const {
        return e.stats.team == team || sight(team,position(e)) == Sight::Visible;
    }

    bool knows(int team, const Entity& e) const {
        if (sees(team,e)) return true;
        auto known = memories.find(team);
        return known != memories.end() && known->second.contains(e.id);
    }

    void observe() {
        if (!fog) return;
        for (const auto& e : active) if (e.stats.team) visions.try_emplace(e.stats.team);
        for (auto& [team,vision] : visions) {
            vision.advance(tick_);
            for (const auto& e : active)
                if (e.stats.team == team && (e.type == "unit" || buildings.contains(e.id)))
                    vision.reveal(position(e),e.type == "unit" ? e.stats.sight100 : 1200);
            for (const auto& node : nodes)
                if (node.team == team && node.available()) vision.reveal(node.location,1200);
            for (auto& node : nodes) {
                if (vision.at(node.location) != Sight::Visible) continue;
                node.seen[team] = node.state();
            }
            auto& known = memories[team];
            std::erase_if(known,[&](const auto& entry) {
                return vision.at(position(entry.second)) == Sight::Visible;
            });
            // Own buildings are remembered too, for when they are lost out of sight.
            for (const auto& e : active)
                if (buildings.contains(e.id) && sees(team,e))
                    known.insert_or_assign(e.id,e);
        }
    }

    uint64_t attack_tick = 0;
    std::string result = "playing";

    void resolve_match() {
        if (!attack_tick) return;
        bool blue = false, red = false;
        auto count = [&](const Entity& e) {
            if (e.type != "unit" && e.type != "palace") return;
            blue |= e.stats.team == 1;
            red |= e.stats.team == 2;
        };
        for (const auto& e : active) count(e);
        for (const auto& [id,site] : buildings)
            for (const auto& e : site.crew) count(e);
        if (!blue && !red) result = "draw";
        else if (!red) result = "victory";
        else if (!blue) result = "defeat";
    }

    // The opposing camp is anchored to its first Peasant's starting position,
    // or its first unit's when it starts without a Peasant.
    nav::Point camp{};
    bool camp_found = false;
    std::optional<nav::Point> blue_start;
    int recruits_ordered = 0;
    std::map<Role,int> ordered;

    bool supply(const std::string& kind, int needed) const { return balance(kind,2) >= needed; }

    // Red takes explored mines that are free or close to its camp, then staffs them.
    void manage_mines() {
        if (!attack_tick || tick_%10 != 0) return;
        int claimer = 0, palace = 0;
        std::vector<int> peasants;
        for (const auto& e : active) {
            if (e.stats.team != 2) continue;
            if (e.type == "palace") palace = e.id;
            else if (e.type != "unit") continue;
            else if (e.stats.role == Role::Hero) claimer = e.id;
            else if (e.stats.role == Role::Peasant) peasants.push_back(e.id);
        }
        // A Hero raising the Palace finishes it first.
        if (claimer && std::any_of(buildings.begin(),buildings.end(),
            [&](const auto& entry) { return entry.second.builder == claimer; })) claimer = 0;
        // Red's Hero takes the player's buildings it knows of when it stands by them.
        if (claimer && !conversions.contains(claimer) && !orders.contains(claimer) &&
            !buildings_in_reach(*find(claimer)).empty()) convert(claimer,-1,2);
        if (claimer && !conversions.contains(claimer) && !orders.contains(claimer)) {
            std::vector<std::pair<int64_t,size_t>> choices;
            for (size_t i=0; i<nodes.size(); ++i)
                if (claimable(nodes[i],2) &&
                    ((!fog ? nodes[i].team : nodes[i].remembered(2).team) == 0 ||
                     nav::distance2(nodes[i].location,camp) <= 1500*1500))
                    choices.emplace_back(nav::distance2(nodes[i].location,camp),i);
            // Temples red has explored and does not hold, as far as it knows, count as mines.
            const size_t temple_mark = nodes.size();
            std::vector<int> shrines;
            for (const auto& e : active)
                if (temple(e.type) && knows(2,e) &&
                    (sees(2,e) ? e.stats.team : memories.at(2).at(e.id).stats.team) != 2) {
                    choices.emplace_back(nav::distance2(position(e),camp),temple_mark+shrines.size());
                    shrines.push_back(e.id);
                }
            std::sort(choices.begin(),choices.end());
            // With nothing known to take, red's Hero explores around its camp.
            if (choices.empty()) explore(*find(claimer));
            for (auto [distance,index] : choices) {
                if (index < temple_mark) {
                    if (convert(claimer,int(index),2)) break;
                    continue;
                }
                const auto& shrine = *find(shrines[index-temple_mark]);
                auto path = approach(claimer,box(shrine));
                if (path.empty()) continue;
                targets.erase(claimer);
                stop_building(claimer);
                leave_tour(claimer);
                orders[claimer] = std::move(path);
                break;
            }
        }
        // Without a Hero the Palace still recovers the mines around it.
        if (!claimer && palace && !conversions.contains(palace)) convert(palace,-1,2);
        // One Peasant stays out to build. The rest go where red is poorest.
        size_t workers = 0;
        for (const auto& node : nodes)
            if (node.team == 2) workers += node.inside.size();
        // Reserve stone for the Eyrie while assigning miners to the new base.
        auto available = [&](const std::string& kind) {
            return balance(kind,2) - (workers >= Deposit::room && kind == "stone" && !owns("eyrie",2) ? building_type("eyrie")->price.stone : 0);
        };
        for (int id : peasants) {
            if (id == peasants.back() || jobs.contains(id)) continue;
            if (std::any_of(buildings.begin(),buildings.end(),
                [&](const auto& entry) { return entry.second.builder == id; })) continue;
            size_t best = nodes.size();
            for (size_t i=0; i<nodes.size(); ++i)
                if (vacancies(i,2) > 0 && (best == nodes.size() || available(nodes[i].kind) < available(nodes[best].kind))) best = i;
            if (best < nodes.size()) gather(id,best,2);
        }
        if (palace && recruits_ordered >= 2 && peasants.size() == 1 && workers < 2*Deposit::room &&
            !buildings.at(palace).queued() && supply("gold",recruit_type(Role::Peasant)->price.gold)) recruit(palace,Role::Peasant,2);
    }

    void manage_camp() {
        if (!attack_tick || tick_%10 != 0) return;
        int palace = 0, builder = 0, troops = 0, leader = 0;
        bool founding = false;
        for (const auto& e : active) {
            if (e.stats.team != 2) continue;
            if (e.type == "palace") {
                if (buildings.at(e.id).construction) founding = true;
                else palace = e.id;
            }
            if (e.type != "unit") continue;
            if (e.stats.role == Role::Peasant) builder = e.id;
            else if (e.stats.role == Role::Hero) leader = e.id;
            else ++troops;
        }
        // Red starts without a Palace (T102). Its Hero founds one when no Peasant can.
        if (!builder && !palace) builder = leader;
        if (!builder) {
            if (palace && !buildings.at(palace).queued()) recruit(palace,Role::Peasant,2);
            return;
        }
        if (!palace && !founding) {
            take_step("palace",builder,0);
            return;
        }
        for (auto& [id,site] : buildings) {
            if (team_of(id) != 2) continue;
            if (site.construction) {
                if (!site.builder) resume(builder,id,2);
                return;
            }
            if (id != palace) troops += site.queued();
            troops += int(site.crew.size());
        }
        muster();
        // Two recruits join before every step, until the army is at full size.
        const int done = steps_taken();
        const bool full = troops >= 6+2*std::max(1,level(2));
        // With the base complete, red also studies what it can afford.
        if (done == int(std::size(red_steps)) && study_next()) return;
        if (!full && recruits_ordered < 2*done) reinforce();
        else if (done < int(std::size(red_steps)) && possible(red_steps[done],palace))
            take_step(red_steps[done],builder,palace);
        else if (!full) reinforce();
    }

    // Idle red troops by the camp gather in front of it, toward the player,
    // so that they do not block the doors of the buildings that train them.
    void muster() {
        if (!blue_start) return;
        const double dx = double(blue_start->x-camp.x), dz = double(blue_start->z-camp.z);
        const double length = std::max(1.0,std::hypot(dx,dz));
        const int x = camp.x + int(dx/length*1500), z = camp.z + int(dz/length*1500);
        std::vector<int> idle;
        for (const auto& e : active)
            if (e.type == "unit" && e.stats.team == 2 && e.stats.role != Role::Peasant && e.stats.role != Role::Hero &&
                !orders.contains(e.id) && !targets.contains(e.id) && !conversions.contains(e.id) &&
                nav::distance2(position(e),camp) < 1000*1000 && nav::distance2(position(e),{x,z}) > 500*500)
                idle.push_back(e.id);
        if (!idle.empty()) move_group(idle,x,z);
    }

    // How red grows. An empty step raises the Palace.
    static constexpr const char* red_steps[] = {
        "barracks","","archery range","stables","tower","","cathedral","eyrie","smithy","","library",""};

    int steps_taken() const {
        int level_needed = 1, done = 0;
        for (std::string kind : red_steps) {
            if (kind.empty() ? level(2) < ++level_needed : !owns(kind,2)) break;
            ++done;
        }
        return done;
    }

    // Without its Palace, red can only go on with what it already has.
    bool possible(const std::string& kind, int palace) const {
        return kind.empty() ? palace != 0 : building_type(kind)->palace <= std::max(1,level(2));
    }

    // Keep a Peasant's worth of gold in reserve. True once everything is there.
    bool save_up(const Price& price) {
        return supply("gold",price.gold+recruit_type(Role::Peasant)->price.gold) &&
            supply("metal",price.metal) && supply("crystal",price.crystal) &&
            supply("stone",price.stone);
    }

    void take_step(const std::string& kind, int builder, int palace) {
        if (kind.empty()) {
            if (palace && !buildings.at(palace).upgrading &&
                save_up(next_upgrade("palace",buildings.at(palace).level)->price)) upgrade(palace,2);
            return;
        }
        if (!save_up(catalog_.rules.price(kind))) return;
        for (int distance : {270,450,600,800,1000,1200,1400,1600}) {
            // Keep the central lane open for the builder after the first wave.
            if (kind == "tower" && distance < 600) continue;
            for (int offset : {0,100,-100,200,-200,300,-300,400,-400,600,-600,800,-800})
                for (int side : {-1,1})
                    if (build(builder,kind,camp.x+offset,camp.z+side*distance,2)) return;
        }
    }

    // Red studies in table order, keeping a Peasant's worth of gold aside.
    bool study_next() {
        for (const auto& type : human_research) {
            if (!save_up(type.price)) continue;
            for (const auto& e : active)
                if (e.type == type.site && e.stats.team == 2 && study(e.id,type.code,2)) return true;
        }
        return false;
    }

    // Train the unit red has ordered least among those it can train now.
    void reinforce() {
        const RecruitType* choice = nullptr;
        for (const auto& type : catalog_.recruits) {
            if (type.role == Role::Peasant || type.unique || !owns(type.site,2) || !missing(type,2,0).empty()) continue;
            if (!choice || ordered[type.role] < ordered[choice->role]) choice = &type;
        }
        if (!choice || !save_up(choice->price)) return;
        for (const auto& e : active)
            if (e.type == choice->site && e.stats.team == 2 && recruit(e.id,choice->role,2)) {
                ++ordered[choice->role];
                ++recruits_ordered;
                return;
            }
    }

    void acquire_nearby() {
        for (const auto& unit : active) {
            int id = unit.id;
            if (!unit.aggressive || mine_attacks.contains(id) || jobs.contains(id) || conversions.contains(id) || repairs.contains(id)) continue;
            if (targets.contains(id)) {
                if (!unit.auto_target || tick_%5 || in_range(unit,*find(targets.at(id)))) continue;
            } else if (orders.contains(id)) continue;
            if (std::any_of(buildings.begin(),buildings.end(),
                [id](const auto& entry){ return entry.second.builder==id; })) continue;
            int closest = 0;
            int64_t best = 1200*1200+1;
            for (const auto& other : active) {
                if (other.type!="unit" || other.stats.team!=2 || !sees(1,other) || !reaches(unit.stats,other.stats)) continue;
                auto distance = nav::distance2(position(unit),position(other));
                if (distance < best) { best=distance; closest=other.id; }
            }
            if (closest && (!targets.contains(id) || targets.at(id)!=closest)) attack(id,closest,true);
        }
    }

    void decide() {
        if (!attack_tick || tick_ < attack_tick || (tick_-attack_tick)%10) return;
        for (const auto& enemy : active) {
            if (enemy.type != "unit" || enemy.stats.team != 2 ||
                enemy.stats.role == Role::Peasant || enemy.stats.role == Role::Hero) continue;
            if (!engage(enemy) && !targets.contains(enemy.id) && !orders.contains(enemy.id))
                scout(enemy);
        }
    }

    // Attack the nearest reachable enemy that red knows about.
    bool engage(const Entity& enemy) {
        std::vector<std::pair<int64_t,int>> candidates;
        for (const auto& ally : active) {
            if ((ally.type == "unit" || buildings.contains(ally.id)) && ally.stats.team == 1 && knows(2,ally) &&
                reaches(enemy.stats,ally.stats))
                candidates.emplace_back(nav::distance2(position(enemy),position(ally)),ally.id);
        }
        std::sort(candidates.begin(),candidates.end());
        for (auto [distance,id] : candidates) {
            if (distance > nav::square(enemy.stats.range100)) {
                if (chase(enemy,*find(id)).empty()) continue;
            }
            if (!targets.contains(enemy.id) || targets.at(enemy.id) != id)
                attack(enemy.id,id);
            return true;
        }
        return false;
    }

    // Walk to the nearest ground never seen within 30 units of the camp.
    void explore(const Entity& unit) {
        if (!fog) return;
        const auto& vision = visions.at(unit.stats.team);
        std::vector<std::pair<int64_t,nav::Point>> stops;
        for (int x=nav::west+600; x<=nav::east-600; x+=1200)
            for (int z=600-nav::limit; z<=nav::limit-600; z+=1200)
                if (!vision.last_seen({x,z}) && nav::distance2(camp,{x,z}) <= 3000*3000)
                    stops.emplace_back(nav::distance2(position(unit),{x,z}),nav::Point{x,z});
        std::sort(stops.begin(),stops.end(),[](const auto& a, const auto& b) { return a.first < b.first; });
        for (const auto& [distance,goal] : stops) {
            auto blocked = terrain_for(unit);
            std::erase_if(blocked,[&](const auto& d) { return d.center == goal; });
            auto path = nav::route(position(unit),goal,blocked);
            if (path.empty()) continue;
            orders[unit.id] = std::move(path);
            return;
        }
    }

    // Starting positions are public. Beyond them, revisit the stalest ground.
    void scout(const Entity& unit) {
        if (!fog) return;
        const auto& vision = visions.at(unit.stats.team);
        std::vector<std::tuple<uint64_t,int64_t,nav::Point>> stops;
        auto consider = [&](nav::Point p) {
            stops.emplace_back(vision.last_seen(p),nav::distance2(position(unit),p),p);
        };
        if (blue_start && !vision.last_seen(*blue_start)) consider(*blue_start);
        else
            // Stops 12 units apart overlap within a unit's sight.
            for (int x=nav::west+600; x<=nav::east-600; x+=1200)
                for (int z=600-nav::limit; z<=nav::limit-600; z+=1200) consider({x,z});
        std::sort(stops.begin(),stops.end());
        for (const auto& [seen,distance,goal] : stops) {
            auto blocked = terrain_for(unit);
            std::erase_if(blocked,[&](const auto& d) { return d.center == goal; });
            auto path = nav::route(position(unit),goal,blocked);
            if (path.empty()) continue;
            orders[unit.id] = std::move(path);
            return;
        }
    }

    // Ground troops cannot stand below every flier, so they walk until it is in range.
    static bool shoots_up(const Entity& a, const Entity& b) {
        return b.stats.flier && !a.stats.flier;
    }

    // Leave a victim out of what blocks a walk to goal, its center: a
    // building with every square of its footprint (T118).
    void leave_out(nav::Obstacles& blocked, const Entity& victim, nav::Point goal) const {
        const auto shape = victim.type == "unit" ? Box{goal,0,0} : box(victim);
        std::erase_if(blocked,[&](const auto& disc) {
            return disc.center == goal || (std::abs(disc.center.x-shape.center.x) < shape.hx &&
                                           std::abs(disc.center.z-shape.center.z) < shape.hz);
        });
    }

    nav::Path chase(const Entity& a, const Entity& b) const {
        const auto goal = position(b);
        auto blocked = terrain_for(a);
        if (shoots_up(a,b)) return nav::route(position(a),goal,blocked,a.stats.range100);
        leave_out(blocked,b,goal);
        return nav::route(position(a),goal,blocked);
    }

    void pursue() {
        // Out of sight, finish the walk to the last known position and give up.
        std::erase_if(targets,[&](const auto& pair) {
            const int team = find(pair.first)->stats.team;
            return !knows(team,*find(pair.second)) && !orders.contains(pair.first);
        });
        for (auto [id,victim] : targets) {
            auto& a = *find(id);
            auto& b = *find(victim);
            if (!knows(a.stats.team,b)) continue;
            if (in_range(a,b)) {
                orders.erase(id);
                continue;
            }
            const int64_t reach = shoots_up(a,b) ? a.stats.range100 : 0;
            auto path = orders.find(id);
            if (path != orders.end() && nav::distance2(path->second.path.back(),position(b)) <= reach*reach) continue;
            // A failed search covers the whole map, so wait before the next one.
            if (auto wait = no_way.find(id); wait != no_way.end() && tick_ < wait->second) continue;
            no_way.erase(id);
            auto route = chase(a,b);
            if (route.empty()) {
                orders.erase(id);
                no_way[id] = tick_+20;
            } else orders[id] = std::move(route);
        }
    }

    std::minstd_rand combat_roll{42};

    // Spells cast since the last tick land with this tick's blows.
    std::map<int,int64_t> spell_damage;
    std::vector<Shot> spell_shots;
    std::map<int,int> last_hit; // Who struck each victim this tick

    void combat() {
        fired = std::move(spell_shots);
        spell_shots.clear();
        auto damage = std::move(spell_damage);
        spell_damage.clear();
        if (!targets.empty()) strike(damage);
        strike_mines();
        man_towers(damage);
        if (!damage.empty()) bury(damage);
        last_hit.clear();
    }

    // Resist Fire turns fire blows aside. Both sides fight with the Combat of
    // the time of day.
    int64_t hit(const Entity& a, const Entity& b, int roll, bool adjacent) {
        if (a.stats.type == DamageType::Fire && b.fireproof_until > tick_) return 0;
        auto striker = a.stats, target = b.stats;
        striker.combat = combat_now(a);
        target.combat = combat_now(b);
        return from_above(a,b,strike_damage(striker,target,roll,adjacent));
    }

    // High ground (T107): a ranged attack from a higher cell than its target's
    // deals more. A ramp lies between the levels it joins. Fliers are on no cell.
    int64_t from_above(const Entity& a, const Entity& b, int64_t damage) const {
        const auto& rules = catalog_.rules;
        if (!damage || land.flat() || (rules.high_ground_ranged_only && !a.stats.missile) ||
            a.stats.flier || b.stats.flier || land.ground(position(a)) <= land.ground(position(b))) return damage;
        return (damage*rules.high_ground + 500)/1000;
    }

    // A unit's Combat with its race's day or night and fine-weather modifier.
    // There is no rain yet. Like WBC2 (0x512a20) it never drops below 1.
    // Buildings and untyped sandbox actors keep theirs.
    int combat_now(const Entity& e) const {
        if (e.type != "unit" || !e.stats.combat) return e.stats.combat;
        const auto& weather = catalog_.weather_combat(e.stats.role);
        return std::max(1,e.stats.combat + (night() ? weather.night : weather.day) + weather.fine);
    }

    void strike(std::map<int,int64_t>& damage) {
        // Idle defenders retaliate against one opponent, breaking ties by ID.
        auto strikes = targets;
        for (auto [id,victim] : targets) {
            auto* defender = find(victim);
            if (defender->type == "unit" && !orders.contains(victim) && in_range(*defender,*find(id)) &&
                reaches(defender->stats,find(id)->stats))
                strikes.try_emplace(victim,id);
        }
        std::vector<std::pair<int,int>> frightened; // Victim, then the one it flees
        for (auto [id,victim] : strikes) {
            auto* a = find(id);
            if (a->terror_until > tick_) continue;
            if (tick_ >= a->ready && in_range(*a,*find(victim))) {
                auto* b = find(victim);
                bool adjacent = nav::distance2(position(*a),position(*b)) < 200*200;
                const int roll = 1+combat_roll()%100;
                damage[victim] += hit(*a,*b,roll,adjacent);
                last_hit[victim] = id;
                if (a->stats.splash)
                    for (const auto& near : active)
                        if (near.id != victim && near.stats.team != a->stats.team &&
                            (near.type == "unit" || buildings.contains(near.id)) && reaches(a->stats,near.stats) &&
                            nav::distance2(position(near),position(*b)) <= nav::square(catalog_.rules.splash_radius))
                            damage[near.id] += hit(*a,near,roll,adjacent);
                a->ready = tick_ + a->stats.period;
                if (a->stats.missile) fired.push_back({id,victim,a->stats.type});
                if (a->stats.terror && b->type == "unit" && !b->stats.terror && b->stats.role != Role::Hero)
                    frightened.emplace_back(victim,id);
            }
        }
        for (auto [victim,source] : frightened) frighten(victim,source);
    }

    // The victim drops its fight and runs straight away from the source.
    void frighten(int victim, int source) {
        auto* b = find(victim);
        const auto from = position(*find(source)), at = position(*b);
        b->terror_until = tick_ + catalog_.rules.terror_ticks;
        targets.erase(victim);
        mine_attacks.erase(victim);
        const double dx = double(at.x-from.x), dz = double(at.z-from.z);
        const double length = std::max(1.0,std::hypot(dx,dz));
        move_group({victim},int(at.x+dx/length*terror_flight),int(at.z+dz/length*terror_flight));
        b = find(victim);
        b->terror_until = tick_ + catalog_.rules.terror_ticks;
    }

    // Idle White Mages heal hurt allies around them. Red's other mages cast
    // on crowds of two or more and drain enemy casters.
    int enemies_near(const Entity& c, int radius, bool casters_only = false) const {
        return int(std::count_if(active.begin(),active.end(),[&](const Entity& e) {
            return e.type == "unit" && e.stats.team != c.stats.team && e.stats.team != 0 &&
                (!casters_only || e.mana8 >= 10*mana_scale) &&
                nav::distance2(position(e),position(c)) <= nav::square(radius);
        }));
    }
    void cast_on_their_own() {
        for (size_t i=0; i<active.size(); ++i) {
            const Entity c = active[i];
            if (c.type != "unit" || !caster(c.stats.role)) continue;
            const int team = c.stats.team;
            if (c.stats.role == Role::WhiteMage && !orders.contains(c.id) && !targets.contains(c.id))
                cast(c.id,"HEAL",team);
            if (team != 2) continue;
            if (c.stats.role == Role::RedMage && enemies_near(c,spell_type("RING")->radius) >= 2) cast(c.id,"RING",team);
            if (c.stats.role == Role::BlackMage) {
                if (enemies_near(c,spell_type("DRAIN")->radius,true)) cast(c.id,"DRAIN",team);
                else if (enemies_near(c,spell_type("ICE")->radius) >= 2) cast(c.id,"ICE",team);
            }
        }
    }

    // Resolve every strike before removing casualties, including mutual kills.
    void bury(std::map<int,int64_t> damage) {
      // A dying Sirian's blast may kill again, so repeat until no one falls.
      while (!damage.empty()) {
        for (auto [id,amount] : damage)
            if (auto* unit = find(id)) unit->hp = std::max<int64_t>(0,unit->hp-amount);
        damage.clear();
        for (const auto& e : active) {
            if (e.hp > 0 || e.type != "unit") continue;
            if (auto killer = last_hit.find(e.id); killer != last_hit.end())
                if (auto* mage = find(killer->second); mage && mage->hp && mage->stats.role == Role::BlackMage &&
                                                       mage->stats.team != e.stats.team)
                    mage->mana8 = std::min(mana_max*mana_scale,mage->mana8+kill_mana*mana_scale);
            if (e.stats.role != Role::Sirian) continue;
            for (const auto& near : active)
                if (near.id != e.id && near.type == "unit" && near.hp > 0 &&
                    nav::distance2(position(near),position(e)) <= nav::square(sirian_blast_radius)) {
                    damage[near.id] += sirian_blast_damage;
                    fired.push_back({e.id,near.id,DamageType::Fire});
                }
        }
        std::erase_if(targets,[&](const auto& pair) {
            if (find(pair.first)->hp && find(pair.second)->hp) return false;
            orders.erase(pair.first);
            return true;
        });
        std::vector<std::pair<nav::Point,std::vector<Entity>>> ruins;
        std::erase_if(active,[&](const Entity& e) {
            if (e.hp > 0) return false;
            orders.erase(e.id);
            no_way.erase(e.id);
            jobs.erase(e.id);
            conversions.erase(e.id);
            stop_building(e.id);
            if (temple(e.type)) {
                // The ruin comes back neutral, untouched, after the mine time.
                add_temple(e.type,position(e),tick_+Deposit::rebuild_ticks);
            }
            if (auto site = buildings.find(e.id); site != buildings.end()) {
                if (!site->second.crew.empty()) ruins.emplace_back(position(e),std::move(site->second.crew));
                buildings.erase(site);
            }
            return true;
        });
        // The four corners of a fallen tower's own ground are free for its crew.
        for (auto& [place,crew] : ruins)
            for (size_t i=0; i<crew.size(); ++i) {
                crew[i].x100 = place.x + (i%2 ? 55 : -55);
                crew[i].z100 = place.z + (i/2 ? 55 : -55);
                active.push_back(crew[i]);
            }
      }
    }

    static nav::Point position(const Entity& e) {
        return {int(e.x100), int(e.z100)};
    }

    // What stops land units, or the given unit. Fliers only avoid each other.
    // Without a mover other units are left out, and -1 counts all units on the chosen layer.
    // A mover walks through its own side's gates; without one, passer names the side.
    nav::Obstacles obstacles(int mover = 0, int passer = 0) const {
        const auto self = std::find_if(active.begin(),active.end(),[&](const Entity& e) { return e.id == mover; });
        const bool flying = mover > 0 && self != active.end() && self->stats.flier;
        if (mover > 0 && self != active.end()) passer = self->stats.team;
        return layer_obstacles(mover,flying,passer);
    }

    nav::Obstacles layer_obstacles(int mover, bool flying, int passer = 0) const {
        nav::Obstacles result;
        if (!flying) {
            result = trees;
            for (const auto& node : nodes)
                if (node.present()) result.push_back(nav::block(node.location,cells("mine")));
            result.insert(result.end(),land.cliffs().begin(),land.cliffs().end());
        }
        for (const auto& e : active) {
            if (e.type != "unit") {
                if (!flying && !opens_for(e,passer)) block(result,box(e));
            } else if (mover && e.id != mover && e.stats.flier == flying)
                result.push_back({position(e), 110});
        }
        return result;
    }

    // A finished gate lets its own side through unless it is shut (T114).
    bool opens_for(const Entity& e, int team) const {
        if (!team || e.type != "gate" || e.stats.team != team) return false;
        auto site = buildings.find(e.id);
        return site != buildings.end() && !site->second.construction && !site->second.shut;
    }

    // A locked gate closes once no unit of its side stands in it, so that
    // nobody is shut inside.
    void close_gates() {
        for (auto& [id,site] : buildings) {
            if (!site.locked) {
                site.shut = false;
                continue;
            }
            const auto& gate = *find(id);
            site.shut = std::none_of(active.begin(),active.end(),[&](const Entity& u) {
                return u.type == "unit" && !u.stats.flier && u.stats.team == gate.stats.team &&
                       touches(position(u),box(gate));
            });
        }
    }

    nav::Obstacles terrain_for(const Entity& unit) const {
        return unit.stats.flier ? nav::Obstacles{} : obstacles(0,unit.stats.team);
    }

    // Speed on a slope (T107): slower where the next step climbs, faster where
    // it descends. The scaled speed keeps its fraction over the ticks, so a
    // walk averages exactly speed times the multiplier.
    int pace(nav::Point from, int64_t dx, int64_t dz, int64_t distance, int speed) const {
        nav::Point probe = {from.x+int(dx),from.z+int(dz)};
        if (distance > speed) probe = {from.x+int(speed*dx/distance),from.z+int(speed*dz/distance)};
        const int before = land.height(from), after = land.height(probe);
        if (before == after) return speed;
        const auto& rules = catalog_.rules;
        const int64_t scaled = int64_t(speed)*(after > before ? rules.uphill : rules.downhill);
        const int64_t t = int64_t(tick_);
        return std::max<int>(1,int(scaled*(t+1)/1000 - scaled*t/1000));
    }

    // Translate each footprint into the first slot's coordinate system.
    // A route through this union is safe for the whole aligned line.
    bool follow_line(const std::vector<const Entity*>& units, const nav::Line& line,
                     const nav::Obstacles& blocked) {
        if (units.size() < 2) return false;
        auto first = position(*units.front());
        auto target = line.slots.front();
        nav::Obstacles corridor;
        std::vector<nav::Point> offsets;
        for (size_t i=0; i<units.size(); ++i) {
            auto p = position(*units[i]);
            nav::Point offset{p.x-first.x,p.z-first.z};
            if (target.x+offset.x != line.slots[i].x || target.z+offset.z != line.slots[i].z)
                return false;
            offsets.push_back(offset);
            for (auto disc : blocked) {
                disc.center = {disc.center.x-offset.x,disc.center.z-offset.z};
                corridor.push_back(disc);
            }
        }
        auto route = nav::route(first,target,corridor);
        if (route.empty()) return false;
        std::vector<nav::Path> paths(units.size());
        for (size_t i=0; i<units.size(); ++i) {
            for (auto point : route) {
                nav::Point translated{point.x+offsets[i].x,point.z+offsets[i].z};
                if (!nav::inside(translated)) return false;
                paths[i].push_back(translated);
            }
        }
        for (size_t i=0; i<units.size(); ++i) orders[units[i]->id] = std::move(paths[i]);
        return true;
    }

    // The building a unit is walking to build or enter, or 0.
    int destination(int id) const {
        if (auto tower = boarding.find(id); tower != boarding.end()) return tower->second;
        for (const auto& [site,work] : buildings) if (work.builder == id) return site;
        return 0;
    }

    void advance_units() {
        for (auto& unit : active) {
            auto order = orders.find(unit.id);
            if (order == orders.end()) continue;
            int speed = unit.stats.speed - (unit.terror_until > tick_ ? 2 : 0);
            auto& movement=order->second;
            if (movement.wait_for) {
                if (std::any_of(orders.begin(),orders.end(),[&](const auto& entry) {
                    return entry.second.crossing==movement.wait_for;
                })) continue;
                movement.wait_for=0;
                movement.depart+=tick_;
            }
            if (tick_<movement.depart) continue;
            auto dx = order->second.path.front().x - unit.x100;
            auto dz = order->second.path.front().z - unit.z100;
            // Integer octagonal approximation keeps diagonal speed close to axial.
            auto distance = std::max(std::abs(dx), std::abs(dz))
                          + 3 * std::min(std::abs(dx), std::abs(dz)) / 8;
            auto from = position(unit);
            auto next = order->second.path.front();
            if (!unit.stats.flier && !land.flat()) speed = pace(from,dx,dz,distance,speed);
            if (distance > speed) {
                next.x = from.x + (speed * dx + (dx<0 ? -1 : 1)*distance/2) / distance;
                next.z = from.z + (speed * dz + (dz<0 ? -1 : 1)*distance/2) / distance;
            }
            auto occupied = obstacles(unit.id);
            // A rounded step can clip a tangent even when the segment is clear.
            auto waypoint = order->second.path.front();
            if (!nav::clear(from,next,occupied) && nav::clear(from,waypoint,occupied)) {
                for (auto delta : {nav::Point{1,0}, {-1,0}, {0,1}, {0,-1}}) {
                    nav::Point adjusted{next.x+delta.x,next.z+delta.z};
                    if (nav::inside(adjusted) && nav::clear(from,adjusted,occupied)
                            && nav::clear(adjusted,waypoint,occupied)) {
                        next = adjusted;
                        break;
                    }
                }
            }
            if (!nav::clear(from,next,occupied)) {
                // Rounded steps can press a unit against the corner of a cell it
                // was passing: walk around it to the next waypoint.
                if ((tick_+unit.id)%5==0 && !nav::clear(from,next,terrain_for(unit))) {
                    auto around = nav::search(from,waypoint,occupied,25,96);
                    if (!around.empty()) {
                        movement.path.pop_front();
                        movement.path.insert(movement.path.begin(),around.begin(),around.end());
                        continue;
                    }
                }
                const bool crowded = active.size()>25 || targets.contains(unit.id);
                if ((tick_ + (crowded ? unit.id : 0)) % 5 != 0) continue;
                // Face to face, both would dodge the same way forever. The newer one
                // stands still half of the time, so that the other walks around it.
                if (!crowded && tick_/50%2 && std::any_of(active.begin(),active.end(),[&](const Entity& e) {
                    return e.id < unit.id && orders.contains(e.id) && nav::distance2(position(e),from) < 160*160;
                })) continue;
                auto goal = order->second.path.back();
                const auto* victim = targets.contains(unit.id) ? find(targets.at(unit.id)) : nullptr;
                if (mine_attacks.contains(unit.id) || (victim && shoots_up(unit,*victim))) {
                    // Any free spot in range will do, as others may have taken the planned one.
                    auto center = victim ? position(*victim) : nodes[mine_attacks.at(unit.id)].location;
                    auto detour = nav::search(from,center,occupied,50,512,victim ? unit.stats.range100 : mine_reach(unit));
                    if (!detour.empty()) order->second.path = std::move(detour);
                    continue;
                }
                if (victim) leave_out(occupied,*victim,goal);
                if (nav::clear(goal,goal,occupied)) {
                    auto detour = crowded ? nav::search(from,goal,occupied,50,96)
                                          : nav::route(from,goal,occupied);
                    if (crowded && detour.empty() && (tick_+unit.id)%25==0)
                        detour = nav::search(from,goal,occupied,20,512);
                    if (!detour.empty()) order->second.path = std::move(detour);
                } else if (int site = destination(unit.id)) {
                    // Something was built or stopped where a worker meant to stand.
                    auto path = approach(unit.id,box(*find(site)));
                    if (!path.empty()) order->second.path = std::move(path);
                } else if (!nav::clear(goal,goal,terrain_for(unit))) {
                    // A building now stands where the unit was going: stop here.
                    orders.erase(order);
                }
                continue;
            }
            unit.x100 = next.x;
            unit.z100 = next.z;
            if (distance <= speed) {
                order->second.path.pop_front();
                auto& plan=order->second;
                if (plan.path.empty() && !plan.remaining.empty()) {
                    plan.path=nav::route(next,plan.remaining.front(),terrain_for(unit));
                    plan.remaining.pop_front();
                    // Release the lane once the unit reaches the exit flank.
                    if (plan.remaining.size()<=1) plan.crossing=0;
                }
                if (plan.path.empty()) orders.erase(order);
            }
        }
    }

public:
    const auto& sites() const { return buildings; }
    const auto& shots() const { return fired; } // Missiles of the last tick

    const std::vector<Entity>& crew(int id) const { return buildings.at(id).crew; }

    Tower tower(int id) const {
        const auto* type = building_type("tower");
        Tower arms{type->combat,type->damage,type->range100,type->speed,DamageType::Piercing};
        bool shooter = false;
        for (const auto& unit : crew(id)) {
            const auto bonus = tower_support(unit.stats.role);
            arms.speed += bonus.speed;
            arms.combat += bonus.combat;
            arms.damage += bonus.damage;
            arms.range100 += 75*bonus.range;
            // The first shooter inside decides the kind of missile.
            if (bonus.range && !shooter) arms.type = unit.stats.type;
            shooter |= bonus.range>0;
        }
        return arms;
    }

    bool garrison(const std::vector<int>& ids, int tower) {
        return shelter(ids,tower) && begin(ids,{Command::Garrison,position(*find(tower)),false,tower});
    }

    bool queue_garrison(const std::vector<int>& ids, int tower) {
        return shelter(ids,tower) && enqueue(ids,{Command::Garrison,position(*find(tower)),false,tower});
    }

    // Let one unit out of a tower, or everyone without a unit id.
    bool unload(int id, int unit = 0, int team = 1) {
        if (result != "playing" || !buildings.contains(id) || find(id)->stats.team != team) return false;
        auto& crew = buildings.at(id).crew;
        const auto door = position(*find(id));
        const int reach = box(*find(id)).hx+78; // Towers are square
        return std::erase_if(crew,[&](const Entity& e) {
            return (!unit || e.id == unit) && step_out(e,door,reach);
        });
    }
    void credit(const std::string& kind, int amount, int team = 1) { stock[team][kind] += amount; }

    bool affords(const Price& price, int team) const {
        return balance("gold",team) >= price.gold && balance("metal",team) >= price.metal &&
            balance("crystal",team) >= price.crystal && balance("stone",team) >= price.stone;
    }

    // The highest finished Palace a team holds: a converted one may be lower.
    int level(int team) const {
        int best = 0;
        for (const auto& e : active)
            if (e.type=="palace" && e.stats.team==team && !buildings.at(e.id).construction)
                best = std::max(best,buildings.at(e.id).level);
        return best;
    }

    bool upgrade(int id, int team=1) {
        auto* e = find(id);
        if (result!="playing" || !e || !buildings.contains(id) || e->stats.team!=team || !usable(id)) return false;
        auto& site = buildings.at(id);
        const auto* next = next_upgrade(e->type,site.level);
        if (!next || conversions.contains(id) || site.construction || site.upgrading || !site.studying.empty() || site.queued() || !affords(next->price,team) ||
            (next->palace > 1 && level(team) < next->palace)) return false;
        pay(next->price,team);
        site.upgrading = next->ticks;
        return true;
    }

    // Whether a team has a finished building of this kind.
    bool owns(const std::string& kind, int team = 1) const {
        return std::any_of(active.begin(),active.end(),[&](const Entity& e) {
            return e.type == kind && e.stats.team == team && !buildings.at(e.id).construction;
        });
    }

    // What a team still lacks to train a unit, or an empty string.
    std::string missing(Role role, int team = 1, int site_id = 0) const {
        const auto* e = site_id ? find(site_id) : nullptr;
        const auto* found = recruit_type(role,e ? e->type : "");
        return found ? missing(*found,team,site_id) : "Nothing here trains it";
    }
    std::string missing(const RecruitType& type, int team, int site_id) const {
        const Role role = type.role;
        for (auto kind : type.needs)
            if (kind && !owns(kind,team)) return building_type(kind)->name;
        if (type.level > 1 && std::none_of(active.begin(),active.end(),[&](const Entity& e) {
            return (!site_id || e.id == site_id) && e.type == type.site && e.stats.team == team && buildings.at(e.id).level >= type.level;
        })) return std::string(building_type(type.site)->name) + " Lv " + std::to_string(type.level);
        if (type.palace > 1 && level(team) < type.palace) return "Palace Lv " + std::to_string(type.palace);
        if (!type.unique) return {};
        bool taken = std::any_of(active.begin(),active.end(),[&](const Entity& e) {
            return e.type == "unit" && e.stats.team == team && e.stats.role == role;
        });
        for (const auto& [id,site] : buildings)
            taken |= team_of(id) == team && std::find(site.queue.begin(),site.queue.end(),role) != site.queue.end();
        return taken ? std::string("Only one ") + role_name(role) : "";
    }

    // Every side is Human until other races arrive; a test may say otherwise.
    std::map<int,std::string> races;
    std::string race_of(int team) const { return races.contains(team) ? races.at(team) : "Human"; }
    void set_race(int id, const std::string& race) { buildings.at(id).race = race; }
    // A building works only for an owner of its own race.
    bool usable(int id) const {
        return buildings.contains(id) && (temple(find(id)->type) || buildings.at(id).race == race_of(team_of(id)));
    }

    // Technical limit of one building's queue (T113). Units on repeat are
    // not counted: the cycle adds one when the queue runs empty.
    static constexpr int max_queue = 99;

    // Paid when it joins the queue; unqueue gives the price back.
    bool recruit(int id, Role role, int team = 1) {
        const auto* type = buildings.contains(id) ? recruit_type(role,find(id)->type) : nullptr;
        if (result != "playing" || !type || find(id)->stats.team != team || !usable(id) || next_id > INT32_MAX) return false;
        auto& site = buildings.at(id);
        if (site.upgrading || !site.studying.empty() || conversions.contains(id) || site.construction || site.queued() >= max_queue ||
            site.level < type->level || !affords(type->price,team) || !missing(*type,team,0).empty()) return false;
        pay(type->price,team);
        if (!site.queued()) site.remaining = type->ticks;
        site.queue.push_back(role);
        return true;
    }

    // Takes the unit at this place of the queue out, price back. The first
    // is the one in training: the next starts from scratch.
    bool unqueue(int id, int index, int team = 1) {
        if (result != "playing" || !buildings.contains(id) || team_of(id) != team) return false;
        auto& site = buildings.at(id);
        if (index < 0 || index >= site.queued()) return false;
        refund(recruit_type(site.queue[index],find(id)->type)->price,team);
        site.queue.erase(site.queue.begin()+index);
        if (!index) site.remaining = site.queued() ? recruit_type(site.queue.front(),find(id)->type)->ticks : 0;
        return true;
    }

    // Marks a type of this building as repeating, or clears it (T113).
    bool toggle_repeat(int id, Role role, int team = 1) {
        if (result != "playing" || !buildings.contains(id) || team_of(id) != team || !usable(id) ||
            !recruit_type(role,find(id)->type)) return false;
        auto& site = buildings.at(id);
        auto found = std::find(site.cycle.begin(),site.cycle.end(),role);
        if (found == site.cycle.end()) {
            site.cycle.push_back(role);
            return true;
        }
        if (size_t(found-site.cycle.begin()) < site.cycle_next) --site.cycle_next;
        site.cycle.erase(found);
        if (site.cycle.empty()) site.cycle_next = 0;
        return true;
    }
    const std::vector<Role>& repeating(int id) const { return buildings.at(id).cycle; }

    // An idle building trains the next type of its cycle, paid as it starts.
    // Short of resources it waits for that type; one it can no longer train
    // (a lost requirement, a second unique unit) is passed over.
    void feed(int id) {
        auto& site = buildings.at(id);
        const int team = team_of(id);
        for (size_t n=0; n<site.cycle.size(); ++n) {
            const size_t k = (site.cycle_next+n) % site.cycle.size();
            const auto* type = recruit_type(site.cycle[k],find(id)->type);
            if (!missing(*type,team,0).empty() || site.level < type->level) continue;
            if (recruit(id,site.cycle[k],team)) site.cycle_next = k+1;
            return;
        }
    }

    // Ticks the work under way in a building takes from start to end.
    int duration(int id) const {
        const auto& site = buildings.at(id);
        if (site.upgrading || site.construction)
            for (const auto& e : active)
                if (e.id == id)
                    return site.upgrading ? next_upgrade(e.type,site.level)->ticks : catalog_.rules.ticks(e.type);
        if (!site.studying.empty()) return research_type(site.studying)->ticks;
        return site.queued() ? recruit_type(site.queue.front(),find(id)->type)->ticks : 0;
    }

    const std::set<std::string>& learned(int team) const {
        static const std::set<std::string> none;
        auto found = knowledge.find(team);
        return found == knowledge.end() ? none : found->second;
    }
    bool knows(int team, const std::string& code) const { return learned(team).contains(code); }

    // Whether a team may start this research in this building now.
    bool can_study(int id, const std::string& code, int team = 1) const {
        const auto* type = research_type(code);
        const auto* e = find(id);
        if (result != "playing" || !type || !e || e->stats.team != team || e->type != type->site || !usable(id)) return false;
        const auto& site = buildings.at(id);
        if (site.construction || site.upgrading || site.queued() || !site.studying.empty() || conversions.contains(id) ||
            site.level < type->level || knows(team,code) || (type->needs && !knows(team,type->needs))) return false;
        // Paid once per team: no second building may study it at the same time.
        for (const auto& [other,busy] : buildings)
            if (busy.studying == code && team_of(other) == team) return false;
        return affords(type->price,team);
    }

    bool study(int id, const std::string& code, int team = 1) {
        if (!can_study(id,code,team)) return false;
        const auto* type = research_type(code);
        pay(type->price,team);
        auto& site = buildings.at(id);
        site.studying = code;
        site.study_left = type->ticks;
        return true;
    }

    // Sell at a Market: the team gets trade_percent of what it pays, rounded down.
    bool trade(const std::string& from, const std::string& to, int amount, int team = 1) {
        static const std::set<std::string> kinds{"gold","metal","crystal","stone"};
        if (result != "playing" || amount <= 0 || from == to || !kinds.contains(from) || !kinds.contains(to) ||
            !knows(team,"PTRA") || !owns("market",team) || balance(from,team) < amount) return false;
        stock[team][from] -= amount;
        auto& wallet = stock[team][to];
        wallet += std::min<int64_t>(int64_t(amount)*trade_percent/100,std::max<int64_t>(0,capacity(team)-wallet));
        return true;
    }

private:
    std::map<int,std::set<std::string>> knowledge;

    // Existing units learn at once, inside towers and mines too.
    void learn(int team, const std::string& code) {
        if (!knowledge[team].insert(code).second) return;
        auto teach = [&](Entity& e) { if (e.type == "unit" && e.stats.team == team) improve(e.stats,code); };
        for (auto& e : active) teach(e);
        for (auto& [id,site] : buildings) for (auto& e : site.crew) teach(e);
        for (auto& node : nodes) for (auto& e : node.inside) teach(e);
    }

    void pay(const Price& price, int team) {
        auto& wallet = stock[team];
        wallet["gold"] -= price.gold;
        wallet["metal"] -= price.metal;
        wallet["crystal"] -= price.crystal;
        wallet["stone"] -= price.stone;
    }
    void refund(const Price& price, int team) {
        pay({-price.gold,-price.metal,-price.crystal,-price.stone},team);
    }

public:
    static bool trains(const std::string& kind) {
        return std::any_of(std::begin(human_recruits),std::end(human_recruits),
            [&](const RecruitType& type) { return kind == type.site; });
    }

    bool rally(int id, int x, int z, int team = 1) {
        if (result != "playing" || !buildings.contains(id) || find(id)->stats.team != team ||
            !trains(find(id)->type)) return false;
        buildings.at(id).rally = {std::clamp(x,nav::west,nav::east),std::clamp(z,-nav::limit,nav::limit)};
        return true;
    }

    bool clear_rally(int id, int team = 1) {
        if (result != "playing" || !buildings.contains(id) || find(id)->stats.team != team) return false;
        buildings.at(id).rally.reset();
        return true;
    }

    bool worker(int id, int team) {
        auto* e = find(id);
        return e && e->type == "unit" && e->stats.team == team && e->stats.role == Role::Peasant;
    }

    // Peasants and Heroes raise buildings, the Palace included.
    bool builds(int id, int team) {
        auto* e = find(id);
        return e && e->type == "unit" && e->stats.team == team &&
            (e->stats.role == Role::Peasant || e->stats.role == Role::Hero);
    }

    bool hero(int id, int team) {
        auto* e = find(id);
        return e && e->type == "unit" && e->stats.team == team && e->stats.role == Role::Hero;
    }

    std::vector<int> idle_peasants(int team) const {
        std::vector<int> ids;
        for (const auto& e : active) {
            if (e.type != "unit" || e.stats.team != team || e.stats.role != Role::Peasant) continue;
            if (orders.contains(e.id) || mine_attacks.contains(e.id) || jobs.contains(e.id) || targets.contains(e.id) || repairs.contains(e.id)) continue;
            if (std::any_of(buildings.begin(),buildings.end(),
                [&](const auto& entry) { return entry.second.builder == e.id; })) continue;
            if (std::any_of(tours.begin(),tours.end(),[&](const Tour& tour) { return tour.has(e.id); })) continue;
            ids.push_back(e.id);
        }
        return ids;
    }

    bool can_build(int builder, const std::string& kind, int x, int z, int team = 1, bool turned = false) {
        return build_refusal(builder,kind,x,z,team,turned).empty();
    }

    // Which way a building asked for at x, z faces (T118): a long one (a
    // gate) over a section of its side's wall runs along that wall; elsewhere,
    // or where sections meet both ways, as asked. Square buildings do not turn.
    bool facing(const std::string& kind, int x, int z, bool asked, int team = 1) const {
        if (catalog_.rules.length(kind) == cells(kind)) return false;
        const int n = cells("wall"), step = n*nav::cell;
        const auto c = snapped({x,z},n);
        const auto wall = [&](int dx, int dz) {
            return std::any_of(active.begin(),active.end(),[&](const Entity& e) {
                return replaces(kind,e,team) && position(e) == nav::Point{c.x+dx,c.z+dz};
            });
        };
        if (!wall(0,0)) return asked;
        const bool along_x = wall(-step,0) || wall(step,0), along_z = wall(0,-step) || wall(0,step);
        return along_x == along_z ? asked : along_z;
    }

    // Why a building of this kind may not go up at x, z, or "" when it may.
    // A long building turns as facing() says, from turned as asked (T118).
    std::string build_refusal(int builder, const std::string& kind, int x, int z, int team = 1, bool turned = false) {
        if (!builds(builder,team)) return "Select a Peasant or your Hero to build";
        if (result != "playing") return "The match is over";
        const auto* type = building_type(kind);
        if (!type || temple(kind)) return "Cannot build that";
        if (type->palace > 1 && level(team) < type->palace) return "Requires Palace Lv " + std::to_string(type->palace);
        if (!affords(catalog_.rules.price(kind),team)) return shortfall(catalog_.rules.price(kind),team);
        if (next_id > INT32_MAX) return "Too many buildings";
        turned = facing(kind,x,z,turned,team);
        if (!fits(kind,x,z,turned)) return "Too close to the map edge";
        const auto p = site(kind,x,z,turned);
        const auto shape = box(kind,p,turned);
        if (sight(team,p) == Sight::Unseen) return "Explore this ground first";
        if (!on_level(shape)) return "Ground must be level";
        for (const auto& e : active) {
            if (e.type != "unit" && overlap(shape,box(e)) && !replaces(kind,e,team)) return "Cell occupied";
            if (e.type == "unit" && !e.stats.flier && touches(position(e),shape)) return "Units stand in the way";
        }
        // The sections a gate replaces belong to one straight wall: none has
        // a section beside it across the gate (a bend, crossing or thick wall).
        const int across = cells("wall")*nav::cell;
        for (const auto& e : active) {
            if (!replaces(kind,e,team) || !overlap(shape,box(e))) continue;
            for (int side : {-across,across}) {
                const nav::Point beside_it = turned ? nav::Point{int(e.x100)+side,int(e.z100)} : nav::Point{int(e.x100),int(e.z100)+side};
                if (std::any_of(active.begin(),active.end(),[&](const Entity& o) {
                    return replaces(kind,o,team) && position(o) == beside_it;
                })) return "Gate must run along a straight wall";
            }
        }
        for (auto tree : trees)
            if (overlap(shape,{tree.center,nav::cell/2,nav::cell/2})) return "Trees in the way";
        for (const auto& [id,job] : jobs)
            if (touches(job.spot,shape)) return "Units stand in the way";
        for (const auto& node : nodes) {
            if (!overlap(shape,mine_box(node.location))) continue;
            auto view = sight(team,node.location)==Sight::Visible ? node.state() : node.remembered(team);
            if (view.hp || view.rebuilding) return "A mine is in the way";
        }
        // Level ground on a plateau without a ramp, or closed in (T112).
        if (approach(builder,shape).empty()) return "No way to reach the site";
        return "";
    }

    // "Not enough gold and stone": the resources a price needs more of.
    std::string shortfall(const Price& price, int team) const {
        std::vector<std::string> lacking;
        for (auto [kind,amount] : {std::pair<const char*,int>{"gold",price.gold},{"metal",price.metal},{"crystal",price.crystal},{"stone",price.stone}})
            if (balance(kind,team) < amount) lacking.push_back(kind);
        std::string text = "Not enough ";
        for (size_t i=0; i<lacking.size(); ++i)
            text += (i ? (i+1 == lacking.size() ? " and " : ", ") : "") + lacking[i];
        return text;
    }

    // Whether a slot is at the level of the click, or on a ramp next to it:
    // a group sent to a plateau lines up on it, not at the foot of its cliff.
    bool near_level(nav::Point p, nav::Point goal) const {
        return std::abs(land.ground(p)-land.ground(goal)) <= 1;
    }

    // Whether the cells of a footprint lie at one level, off ramps (T107).
    bool on_level(const Box& b) const {
        const auto& p = b.center;
        const int first = land.ground({p.x-b.hx+nav::cell/2,p.z-b.hz+nav::cell/2});
        if (first%2) return false;
        for (int x=p.x-b.hx+nav::cell/2; x<p.x+b.hx; x+=nav::cell)
            for (int z=p.z-b.hz+nav::cell/2; z<p.z+b.hz; z+=nav::cell)
                if (land.ground({x,z}) != first) return false;
        return true;
    }

    // Where a building of this kind asked for at x, z stands: on the grid.
    // Turned, a long one runs along z (T118).
    nav::Point site(const std::string& kind, int x, int z, bool turned = false) const {
        const auto b = box(kind,{x,z},turned);
        return {nav::snap(x,2*b.hx/nav::cell),nav::snap(z,2*b.hz/nav::cell)};
    }
    // Its footprint lies on the map, with a cell to spare at the border.
    bool fits(const std::string& kind, int x, int z, bool turned = false) const {
        const auto b = box(kind,site(kind,x,z,turned),turned);
        const auto& p = b.center;
        return p.x-b.hx-nav::cell >= nav::west && p.x+b.hx+nav::cell <= nav::east &&
               p.z-b.hz-nav::cell >= -nav::limit && p.z+b.hz+nav::cell <= nav::limit;
    }

private:
    // Walk up to a building's footprint, placed or about to be.
    nav::Path approach(int id, const Box& shape) {
        auto start = position(*find(id));
        if (beside(start,shape)) return {start};
        auto blocked = obstacles(id);
        block(blocked,shape);
        std::vector<nav::Point> spots;
        const auto center = shape.center;
        const int rx = shape.hx+78, rz = shape.hz+78;
        for (auto d : {nav::Point{0,rz},{0,-rz},{rx,0},{-rx,0},
                       {rx,rz},{rx,-rz},{-rx,rz},{-rx,-rz}}) {
            nav::Point spot{center.x+d.x,center.z+d.z};
            if (nav::inside(spot) && nav::clear(spot,spot,blocked)) spots.push_back(spot);
        }
        std::stable_sort(spots.begin(),spots.end(),[&](auto a,auto b) {
            return nav::distance2(start,a) < nav::distance2(start,b);
        });
        for (auto spot : spots) {
            auto path = nav::route(start,spot,blocked);
            if (!path.empty()) return path;
        }
        return {};
    }

    void assign_builder(int builder, int site, nav::Path path) {
        stop_building(builder);
        leave_tour(builder);
        targets.erase(builder);
        jobs.erase(builder);
        orders[builder] = std::move(path);
        buildings.at(site).builder = builder;
    }

public:
    bool resume(int builder,int id,int team = 1) {
        return builds(builder,team) && buildings.contains(id) && begin({builder},construction_of(id));
    }

    bool build(int builder, const std::string& kind, int x, int z, int team = 1, bool turned = false) {
        int id = place(builder,kind,x,z,team,turned);
        return id && resume(builder,id,team);
    }

private:
    bool construct(int builder, int id, int team) {
        if (result != "playing" || !builds(builder,team) || !buildings.contains(id) ||
            find(id)->stats.team != team || !buildings.at(id).construction) return false;
        auto path = approach(builder,box(*find(id)));
        if (path.empty()) return false;
        assign_builder(builder,id,std::move(path));
        return true;
    }

    // A gate goes up in place of its own side's wall sections (T114).
    static bool replaces(const std::string& kind, const Entity& e, int team) {
        return kind == "gate" && e.type == "wall" && e.stats.team == team;
    }

    // Pay for a site and put it on the map. Returns its id, or 0.
    int place(int builder, const std::string& kind, int x, int z, int team, bool turned = false) {
        if (!can_build(builder,kind,x,z,team,turned)) return 0;
        turned = facing(kind,x,z,turned,team);
        const auto p = site(kind,x,z,turned);
        const auto shape = box(kind,p,turned);
        x = p.x;
        z = p.z;
        // A footprint near the fog boundary may overlap an undiscovered mine.
        for (const auto& node : nodes)
            if (node.present() && overlap(shape,mine_box(node.location))) return 0;
        // The wall sections under a gate are taken down, nothing paid back.
        std::map<int,int64_t> removed;
        for (auto& e : active)
            if (replaces(kind,e,team) && overlap(shape,box(e))) {
                e.hp = 0;
                removed[e.id] = 0;
            }
        if (!removed.empty()) bury(removed);
        pay(catalog_.rules.price(kind),team);
        int id = int(next_id++);
        Entity site{id,kind,0,0};
        site.stats.team = team;
        site.turned = turned;
        site.x100 = x;
        site.z100 = z;
        active.push_back(site);
        Site work;
        work.construction = catalog_.rules.ticks(kind);
        buildings.emplace(id,std::move(work));
        return id;
    }

public:
    // A mine fills the cells of its footprint nearest to the location.
    void add_deposit(std::string kind, nav::Point location, int amount, int level = 1, int team = 0) {
        nodes.push_back({kind,snapped(location,cells("mine")),amount,level,team});
    }
    const auto& deposits() const { return nodes; }
    int64_t balance(const std::string& kind, int team = 1) const {
        if (!stock.contains(team)) return 0;
        const auto& wallet = stock.at(team);
        return wallet.contains(kind) ? wallet.at(kind) : 0;
    }

    // Send a Peasant to work inside a mine of its team. It does not come back.
    bool gather(int id, size_t index, int team = 1) {
        if (result != "playing" || !worker(id,team) || index >= nodes.size()) return false;
        if (jobs.contains(id) && jobs.at(id).node == index) return true;
        if (vacancies(index,team) < 1) return false;
        nav::Point spot{};
        auto path = path_to_mine(id,index,spot);
        if (path.empty()) return false;
        targets.erase(id);
        leave_tour(id);
        orders[id] = std::move(path);
        stop_building(id);
        jobs[id] = {index,spot};
        return true;
    }

    // Room left in a mine, counting the Peasants on their way. 0 if not owned.
    int vacancies(size_t index, int team = 1) const {
        if (index >= nodes.size() || nodes[index].team != team || !nodes[index].left) return 0;
        auto coming = std::count_if(jobs.begin(),jobs.end(),[&](const auto& job) { return job.second.node == index; });
        return int(Deposit::room) - int(nodes[index].inside.size()) - int(coming);
    }

    // Take every mine within reach. With an index, walk close to that one first.
    bool convert(int id, int index = -1, int team = 1) {
        if (!hero(id,team)) return claim(id,index,team);
        const bool named = index >= 0 && size_t(index) < nodes.size();
        return begin({id},{Command::Convert,named ? nodes[index].location : position(*find(id)),false,index});
    }

    // Mines one conversion would take from here.
    int convertible(int id, int team = 1) {
        auto* e = find(id);
        if (!e || e->stats.team != team) return 0;
        return int(std::count_if(nodes.begin(),nodes.end(),[&](const auto& node) { return in_reach(*e,node); }) +
                   buildings_in_reach(*e).size());
    }

    // How far a Hero or finished Palace converts, in hundredths, or 0.
    int conversion_radius(int id) const {
        const auto* e = find(id);
        return e && !(buildings.contains(id) && buildings.at(id).construction) ? reach(*e) : 0;
    }

    // Percent done, or 0 when not converting.
    int conversion(int id) const {
        auto left = conversions.find(id);
        if (left == conversions.end()) return 0;
        for (const auto& e : active)
            if (e.id == id) return 100 - 100*left->second/conversion_time(e);
        return 0;
    }
    bool converting(int id) const { return conversions.contains(id); }

private:
    bool claim(int id, int index, int team) {
        auto* e = find(id);
        if (result != "playing" || !e || e->stats.team != team) return false;
        const bool walks = hero(id,team);
        if (!walks && (e->type != "palace" || buildings.at(id).construction || buildings.at(id).upgrading || buildings.at(id).queued() ||
                       !buildings.at(id).studying.empty())) return false;
        nav::Path path;
        if (index >= 0 && size_t(index) < nodes.size()) {
            if (!claimable(nodes[index],team)) return false;
            if (nav::distance2(position(*e),nodes[index].location) > nav::square(reach(*e)/2)) {
                nav::Point spot{};
                if (walks) path = path_to_mine(id,index,spot);
                if (path.empty() && !in_reach(*e,nodes[index])) return false;
            }
        } else if (index >= 0 || !anything_in_reach(*e))
            return false;
        if (walks) {
            targets.erase(id);
            orders.erase(id);
            stop_building(id);
            leave_tour(id);
            if (!path.empty()) orders[id] = std::move(path);
        }
        conversions[id] = conversion_time(*e);
        return true;
    }

    nav::Path path_to_mine(int id, size_t index, nav::Point& spot) {
        const auto center = nodes[index].location;
        const auto origin = position(*find(id));
        const auto blocked = obstacles(id);
        nav::Path best;
        // Others may stand in front, so fall back to a path that ignores units.
        for (const auto& around : {blocked,obstacles(0,team_of(id))}) {
            const int reach = mine_body()+78;
            for (auto offset : {nav::Point{-reach,0},{0,reach},{reach,0},{0,-reach},
                                {-reach,-reach},{-reach,reach},{reach,reach},{reach,-reach}}) {
                nav::Point p{center.x+offset.x,center.z+offset.z};
                if (!nav::inside(p) || !nav::clear(p,p,around)) continue;
                // Prefer a direct approach over walking around the mine.
                if (nav::clear(origin,p,around)) {
                    spot = p;
                    return {p};
                }
                if (!best.empty()) continue;
                best = nav::route(origin,p,around);
                spot = p;
            }
            if (!best.empty()) break;
        }
        return best;
    }

public:
    bool stance(int id, bool aggressive) {
        auto* e = find(id);
        if (result!="playing" || !e || e->type!="unit" || e->stats.team!=1) return false;
        e->aggressive = aggressive;
        if (!aggressive && targets.erase(id)) orders.erase(id);
        return true;
    }

    bool attack_mine(int id, size_t index, int team=1) {
        auto* unit = find(id);
        if (result!="playing" || !unit || unit->type!="unit" || unit->stats.team!=team ||
            index>=nodes.size() || sight(team,nodes[index].location)!=Sight::Visible ||
            !nodes[index].available()) return false;
        const auto goal = nodes[index].location;
        nav::Path path;
        if (nav::distance2(position(*unit),goal)>nav::square(mine_reach(*unit))) {
            path = nav::route(position(*unit),goal,obstacles(id),mine_reach(*unit));
            if (path.empty()) return false;
        }
        leave_tour(id);
        stop_building(id);
        jobs.erase(id);
        targets.erase(id);
        orders.erase(id);
        if (!path.empty()) orders[id] = std::move(path);
        mine_attacks[id] = index;
        return true;
    }

    bool terrified(int id) const {
        const auto* e = find(id);
        return e && e->terror_until > tick_;
    }

    void wound(int id, int amount) {
        if (auto* e = find(id)) e->hp = std::max(1,e->hp-amount);
    }

    // Heal Group: every hurt ally near a White Mage gets 50 back.
    bool heal_group(int id, int team = 1) { return cast(id,"HEAL",team); }

    int mana(int id) const {
        const auto* e = find(id);
        return e ? e->mana8/mana_scale : 0;
    }

    // A spell around the caster. Nothing is spent when it would do nothing.
    bool cast(int id, const std::string& code, int team = 1) {
        const auto* spell = spell_type(code);
        auto* c = find(id);
        if (result != "playing" || !spell || !c || c->type != "unit" || c->stats.team != team ||
            c->stats.role != spell->caster || c->mana8 < spell->mana*mana_scale || c->terror_until > tick_) return false;
        const auto center = position(*c);
        std::vector<Entity*> allies, enemies;
        for (auto& e : active) {
            if (e.type != "unit" || nav::distance2(position(e),center) > nav::square(spell->radius)) continue;
            if (e.stats.team == team) allies.push_back(&e);
            else if (e.stats.team != 0) enemies.push_back(&e);
        }
        switch (spell->effect) {
        case SpellEffect::Heal:
            std::erase_if(allies,[](const Entity* e) { return e->hp >= e->stats.max_hp; });
            if (allies.empty()) return false;
            for (auto* e : allies) e->hp = std::min(e->stats.max_hp,e->hp+spell->amount);
            break;
        case SpellEffect::Burn: case SpellEffect::Freeze: {
            if (enemies.empty()) return false;
            const bool fire = spell->effect == SpellEffect::Burn;
            for (auto* e : enemies) {
                spell_damage[e->id] += fire && e->fireproof_until > tick_ ? 0 : spell->amount;
                last_hit[e->id] = id;
                spell_shots.push_back({id,e->id,fire ? DamageType::Fire : DamageType::Magic});
            }
            break;
        }
        case SpellEffect::ResistFire:
            for (auto* e : allies) e->fireproof_until = tick_ + spell->ticks;
            break;
        case SpellEffect::Drain:
            std::erase_if(enemies,[](const Entity* e) { return e->mana8 == 0; });
            if (enemies.empty()) return false;
            for (auto* e : enemies) e->mana8 = 0;
            break;
        }
        c->mana8 -= spell->mana*mana_scale;
        return true;
    }

    bool attack(int id, int victim, bool automatic=false) {
        if (result != "playing") return false;
        auto* a = find(id);
        auto* b = find(victim);
        if (a && a->terror_until > tick_) return false;
        const bool tower = a && buildings.contains(id) && building_type(a->type)->range100;
        if (!a || !b || (a->type != "unit" && !tower) || (b->type != "unit" && !buildings.contains(victim)) ||
            a->stats.team == b->stats.team || !knows(a->stats.team,*b) ||
            (!tower && !reaches(a->stats,b->stats))) return false;
        if (tower) {
            buildings.at(id).target = victim;
            return true;
        }
        orders.erase(id);
        jobs.erase(id); stop_building(id);
        if (!automatic) leave_tour(id);
        a->auto_target = automatic;
        targets[id] = victim;
        no_way.erase(id);
        return true;
    }

    // A tree fills the cell that holds the point. One tree per cell.
    void add_tree(nav::Point tree) {
        auto block = nav::block(snapped(tree,1),1);
        if (std::none_of(trees.begin(),trees.end(),[&](const auto& t) { return t.center == block.center; }))
            trees.push_back(block);
    }
    void add_temple_site(nav::Point site) { temples.push_back(site); }
    // The heights of the map, before the match starts (T107).
    void set_ground(nav::Elevation ground) { land = std::move(ground); }
    const nav::Elevation& ground() const { return land; }
    // Temples take ids from their own range, so that the ids of what the
    // players make do not depend on the map.
    static constexpr int first_temple_id = 900000000;
    int next_temple_id = first_temple_id;
    void add_temple(const std::string& kind, nav::Point at, uint64_t tick = 1) {
        Entity e{next_temple_id++,kind,0,0,Stats{0}};
        e.x100 = at.x;
        e.z100 = at.z;
        pending.emplace(std::max<uint64_t>(tick,tick_+1),e);
    }
    // Destroyed temples and the tick each comes back.
    struct Ruin { std::string kind; nav::Point location; uint64_t back; };
    std::vector<Ruin> ruins() const {
        std::vector<Ruin> result;
        for (const auto& [tick,e] : pending)
            if (temple(e.type)) result.push_back({e.type,position(e),tick});
        return result;
    }
    const std::vector<nav::Point>& temple_sites() const { return temples; }
    std::vector<nav::Point> temples;

    bool move_to(int id, int x100, int z100) {
        if (result != "playing") return false;
        for (const auto& entity : active) {
            if (entity.id == id && entity.type == "unit") {
                auto path = nav::route(position(entity), {x100,z100}, terrain_for(entity));
                if (path.empty()) return false;
                jobs.erase(id); stop_building(id);
                targets.erase(id);
                leave_tour(id);
                orders[id] = std::move(path);
                return true;
            }
        }
        return false;
    }

    bool move_group(const std::vector<int>& ids, int x, int z, bool column=false) {
        return result == "playing" && begin(ids,move_stop(x,z,column));
    }

    bool attack_group(const std::vector<int>& ids, int victim) {
        return attackable(ids,victim) && begin(ids,{Command::Attack,position(*find(victim)),false,victim});
    }

    // Every unit of the group strikes the mine, as attack_mine does for one.
    bool attack_mine_group(const std::vector<int>& ids, size_t index, int team = 1) {
        return mine_target(ids,index,team) && begin(ids,{Command::Raze,nodes[index].location,false,int(index)});
    }

    // Back and forth between where the leader stands and the point, until
    // another order replaces it (T120).
    bool patrol(const std::vector<int>& ids, int x, int z, bool column=false) {
        const auto* leader = ids.empty() ? nullptr : find(ids.front());
        if (result != "playing" || !leader || leader->type != "unit") return false;
        const auto home = position(*leader);
        if (!begin(ids,move_stop(x,z,column))) return false;
        tours.back().stops.push_back(move_stop(home.x,home.z,column));
        tours.back().loop = true;
        return true;
    }

    // Own units and buildings fall at once; the Hero never (T120). How many fell.
    int destroy(const std::vector<int>& ids, int team = 1) {
        std::map<int,int64_t> damage;
        for (int id : ids)
            if (const auto* e = find(id); e && e->hp > 0 && e->stats.team == team && !hero(id,team) &&
                (e->type == "unit" || buildings.contains(id)))
                damage[id] = e->hp;
        if (result != "playing" || damage.empty()) return 0;
        bury(damage);
        return int(damage.size());
    }

    // The queue_* orders run after the ones these units already have ahead.
    bool queue_move(const std::vector<int>& ids, int x, int z, bool column=false) {
        return enqueue(ids,move_stop(x,z,column));
    }

    bool queue_attack(const std::vector<int>& ids, int victim) {
        return attackable(ids,victim) && enqueue(ids,{Command::Attack,position(*find(victim)),false,victim});
    }

    bool queue_attack_mine(const std::vector<int>& ids, size_t index, int team = 1) {
        return mine_target(ids,index,team) && enqueue(ids,{Command::Raze,nodes[index].location,false,int(index)});
    }

    bool queue_gather(const std::vector<int>& ids, size_t index, int team = 1) {
        return peasant_among(ids,team) && vacancies(index,team) > 0 &&
            enqueue(ids,{Command::Gather,nodes[index].location,false,int(index)});
    }

    bool queue_convert(const std::vector<int>& ids, size_t index, int team = 1) {
        return std::any_of(ids.begin(),ids.end(),[&](int id) { return hero(id,team); }) &&
            index < nodes.size() && claimable(nodes[index],team) &&
            enqueue(ids,{Command::Convert,nodes[index].location,false,int(index)});
    }

    bool queue_resume(const std::vector<int>& ids, int site, int team = 1) {
        return builder_among(ids,team) && buildings.contains(site) && find(site)->stats.team == team &&
            buildings.at(site).construction && enqueue(ids,construction_of(site));
    }

    // Every Peasant and Hero among the ids repairs the building (T104).
    bool repair_group(const std::vector<int>& ids, int site, int team = 1) {
        return builder_among(ids,team) && damaged(site,team) && begin(ids,{Command::Repair,position(*find(site)),false,site});
    }

    bool queue_repair(const std::vector<int>& ids, int site, int team = 1) {
        return builder_among(ids,team) && damaged(site,team) && enqueue(ids,{Command::Repair,position(*find(site)),false,site});
    }

    bool repairing(int id) const { return repairs.contains(id); }

    // One mage of the spell's type casts it: the closest to the target that
    // can. Returns its id, or 0 when nobody could. The others keep their orders.
    int cast_one(const std::vector<int>& ids, const std::string& code, nav::Point target, int team = 1) {
        const auto* spell = spell_type(code);
        if (!spell) return 0;
        std::vector<std::pair<int64_t,int>> casters;
        for (int id : ids)
            if (const auto* e = find(id); e && e->type == "unit" && e->stats.role == spell->caster && e->stats.team == team)
                casters.emplace_back(nav::distance2(position(*e),target),id);
        std::sort(casters.begin(),casters.end());
        for (auto [distance,id] : casters)
            if (cast(id,code,team)) return id;
        return 0;
    }

    // Cast where the orders ahead end, or at the target without any.
    bool queue_cast(const std::vector<int>& ids, const std::string& code, int x, int z, int team = 1) {
        const auto* spell = spell_type(code);
        if (!spell || std::none_of(ids.begin(),ids.end(),[&](int id) {
            const auto* e = find(id);
            return e && e->type == "unit" && e->stats.team == team && e->stats.role == spell->caster;
        })) return false;
        return enqueue(ids,{Command::Cast,last_goal(ids,{x,z}),false,int(spell-human_spells)});
    }

    // Convert whatever is in reach where the orders ahead end.
    bool queue_convert_here(const std::vector<int>& ids, int team = 1) {
        if (std::none_of(ids.begin(),ids.end(),[&](int id) { return hero(id,team); })) return false;
        const auto* first = find(ids.front());
        return enqueue(ids,{Command::Convert,last_goal(ids,position(*first)),false,-1});
    }

    // The site is placed and paid for now. A Peasant starts it in its turn.
    bool queue_build(const std::vector<int>& ids, const std::string& kind, int x, int z, int team = 1, bool turned = false) {
        int site = place(builder_among(ids,team),kind,x,z,team,turned);
        return site && enqueue(ids,construction_of(site));
    }

    // The owner locks a gate shut to everyone, or opens it again (T114).
    bool lock_gate(int id, bool locked, int team = 1) {
        const auto* gate = find(id);
        if (result != "playing" || !gate || gate->type != "gate" || gate->stats.team != team || !buildings.contains(id))
            return false;
        buildings.at(id).locked = locked;
        close_gates();
        return true;
    }

    // "locked" when shut, "open" while a unit of its side is at it, else
    // "closed"; "" for anything but a gate. For the renderer: the simulation
    // lets the side through whenever it is not shut.
    std::string gate_state(int id) const {
        const auto* gate = find(id);
        auto site = buildings.find(id);
        if (!gate || gate->type != "gate" || site == buildings.end()) return "";
        if (site->second.shut) return "locked";
        if (site->second.construction) return "closed";
        auto near = box(*gate);
        near.hx += nav::cell;
        near.hz += nav::cell;
        return std::any_of(active.begin(),active.end(),[&](const Entity& u) {
            return u.type == "unit" && !u.stats.flier && u.stats.team == gate->stats.team &&
                   touches(position(u),near);
        }) ? "open" : "closed";
    }

    // Wall sections on the cells from one point towards another (T106). Each
    // section touches the previous one by a side or a corner, which no unit passes.
    std::vector<nav::Point> wall_line(nav::Point from, nav::Point to) const {
        // Bound drags outside the map.
        if (std::abs(int64_t(to.x)-from.x)>4*nav::limit || std::abs(int64_t(to.z)-from.z)>4*nav::limit) return {};
        const int n = cells("wall"), step = n*nav::cell;
        const auto a = snapped(from,n), b = snapped(to,n);
        const int dx = (b.x-a.x)/step, dz = (b.z-a.z)/step, count = std::max(std::abs(dx),std::abs(dz));
        // Round half away from zero.
        auto part = [&](int delta, int i) { return (2*delta*i + (delta<0 ? -count : count))/(2*count); };
        std::vector<nav::Point> line{a};
        for (int i=1; i<=count; ++i) line.push_back({a.x+part(dx,i)*step,a.z+part(dz,i)*step});
        return line;
    }

    // Places and pays for every section that fits, as far as the stock goes.
    // The group builds them in turn. Returns how many were placed.
    int build_wall(const std::vector<int>& ids, int x1, int z1, int x2, int z2, bool queued = false, int team = 1) {
        // Place the whole line first, so that no section lands on the way to another.
        std::vector<int> line;
        for (auto p : wall_line({x1,z1},{x2,z2}))
            if (int site = place(builder_among(ids,team),"wall",p.x,p.z,team)) line.push_back(site);
        for (int site : line) {
            if (queued || site != line.front()) enqueue(ids,construction_of(site));
            else begin(ids,construction_of(site));
        }
        return int(line.size());
    }

    // Places still ahead of a unit, starting with the one it is heading to.
    std::vector<nav::Point> waypoints(int id) const {
        std::vector<nav::Point> points;
        for (const auto& tour : tours)
            if (tour.has(id))
                for (const auto& stop : tour.stops) {
                    auto victim = stop.command != Command::Attack ? active.end() :
                        std::find_if(active.begin(),active.end(),[&](const Entity& e) { return e.id == stop.subject; });
                    const bool seen = victim != active.end() && sees(team_of(id),*victim);
                    points.push_back(seen ? position(*victim) : stop.goal);
                }
        return points;
    }

private:
    enum class Command { Move, Construct, Gather, Attack, Garrison, Convert, Raze, Cast, Repair };
    struct Stop {
        Command command;
        nav::Point goal;
        bool column = false; // Move
        int subject = 0;     // Site or tower id, mine index, victim id or spell index
    };

    // Orders a group carries out in turn. The first stop is the one under way.
    struct Tour {
        std::vector<int> ids;
        std::deque<Stop> stops;
        int waited = 0;
        bool loop = false; // A patrol: each stop done goes back to the end
        std::vector<nav::Point> places; // Last tick, to notice a blocked group
        Tour(std::vector<int> ids, std::deque<Stop> stops) : ids(std::move(ids)), stops(std::move(stops)) {}
        bool has(int id) const { return std::find(ids.begin(),ids.end(),id) != ids.end(); }
    };
    std::vector<Tour> tours;

    // Where the last order ahead of these units ends, or the fallback.
    nav::Point last_goal(const std::vector<int>& ids, nav::Point fallback) const {
        for (const auto& tour : tours)
            if (std::any_of(ids.begin(),ids.end(),[&](int id) { return tour.has(id); })) return tour.stops.back().goal;
        return fallback;
    }

    void leave_tour(int id) {
        for (auto& tour : tours) std::erase(tour.ids,id);
    }

    int team_of(int id) const {
        for (const auto& e : active) if (e.id == id) return e.stats.team;
        return 0;
    }

    static Stop move_stop(int x, int z, bool column) {
        return {Command::Move,{std::clamp(x,nav::west,nav::east),std::clamp(z,-nav::limit,nav::limit)},column};
    }

    Stop construction_of(int site) { return {Command::Construct,position(*find(site)),false,site}; }

    int peasant_among(const std::vector<int>& ids, int team) {
        for (int id : ids) if (worker(id,team)) return id;
        return 0;
    }

    // A Peasant if there is one, else a Hero.
    int builder_among(const std::vector<int>& ids, int team) {
        if (int id = peasant_among(ids,team)) return id;
        for (int id : ids) if (builds(id,team)) return id;
        return 0;
    }

    bool attackable(const std::vector<int>& ids, int victim) {
        auto* target = find(victim);
        auto* unit = ids.empty() ? nullptr : find(ids.front());
        return result == "playing" && unit && target && unit->stats.team != target->stats.team &&
            (target->type == "unit" || buildings.contains(victim)) && knows(unit->stats.team,*target) &&
            std::any_of(ids.begin(),ids.end(),[&](int id) {
                auto* actor = find(id);
                return actor && actor->stats.team == unit->stats.team && reaches(actor->stats,target->stats);
            });
    }

    bool mine_target(const std::vector<int>& ids, size_t index, int team) const {
        return result == "playing" && !ids.empty() && team_of(ids.front()) == team && index < nodes.size() &&
            nodes[index].available() && sight(team,nodes[index].location) == Sight::Visible;
    }

    // Put one command into effect. False when nobody can carry it out.
    bool execute(const std::vector<int>& ids, const Stop& stop) {
        const auto* leader = ids.empty() ? nullptr : find(ids.front());
        if (!leader) return false;
        const int team = leader->stats.team;
        switch (stop.command) {
        case Command::Move:
            if (!plan_group(ids,stop.goal.x,stop.goal.z,stop.column)) return false;
            for (int id : ids) { targets.erase(id); jobs.erase(id); stop_building(id); }
            return true;
        case Command::Construct: // A Peasant of the group before its Hero
            return std::any_of(ids.begin(),ids.end(),[&](int id) { return worker(id,team) && construct(id,stop.subject,team); }) ||
                std::any_of(ids.begin(),ids.end(),[&](int id) { return construct(id,stop.subject,team); });
        case Command::Gather:
            return std::count_if(ids.begin(),ids.end(),[&](int id) { return gather(id,stop.subject,team); });
        case Command::Convert:
            return std::count_if(ids.begin(),ids.end(),[&](int id) { return hero(id,team) && claim(id,stop.subject,team); });
        case Command::Attack:
            return std::count_if(ids.begin(),ids.end(),[&](int id) { return attack(id,stop.subject); });
        case Command::Garrison:
            return std::count_if(ids.begin(),ids.end(),[&](int id) { return enter(id,stop.subject); });
        case Command::Raze:
            return std::count_if(ids.begin(),ids.end(),[&](int id) { return attack_mine(id,stop.subject,team); });
        case Command::Cast:
            return cast_one(ids,human_spells[stop.subject].code,stop.goal,team) != 0;
        case Command::Repair:
            return std::count_if(ids.begin(),ids.end(),[&](int id) { return mend_with(id,stop.subject,team); });
        }
        return false;
    }

    bool shelter(const std::vector<int>& ids, int tower) const {
        return result == "playing" && !ids.empty() && has_room(tower) && team_of(ids.front()) == team_of(tower) &&
            std::any_of(active.begin(),active.end(),[&](const Entity& e) { return e.id == tower && e.type == "tower"; });
    }

    // Send a Peasant or Hero to repair a damaged, finished building of its team.
    bool mend_with(int id, int site, int team) {
        const auto* building = find(site);
        if (!builds(id,team) || !damaged(site,team)) return false;
        auto path = approach(id,box(*building));
        if (path.empty()) return false;
        stop_building(id);
        leave_tour(id);
        targets.erase(id);
        jobs.erase(id);
        orders[id] = std::move(path);
        repairs[id] = site;
        return true;
    }

    bool damaged(int site, int team) const {
        const auto* building = find(site);
        return result == "playing" && building && buildings.contains(site) && building->stats.team == team &&
            !buildings.at(site).construction && building->hp < building->stats.max_hp;
    }

    bool enter(int id, int tower) {
        const auto* unit = find(id);
        if (!unit || unit->type != "unit" || !garrisons(unit->stats.role) ||
            !shelter({id},tower)) return false;
        auto path = approach(id,box(*find(tower)));
        if (path.empty()) return false;
        stop_building(id);
        leave_tour(id);
        targets.erase(id);
        jobs.erase(id);
        orders[id] = std::move(path);
        boarding[id] = tower;
        return true;
    }

    // Drop whatever these units were doing and start over with one command.
    bool begin(const std::vector<int>& ids, Stop stop) {
        if (!execute(ids,stop)) return false;
        for (int id : ids) leave_tour(id);
        tours.push_back({ids,{stop}});
        return true;
    }

    bool enqueue(std::vector<int> ids, Stop stop) {
        if (result != "playing" || ids.empty()) return false;
        std::sort(ids.begin(),ids.end());
        auto tour = std::find_if(tours.begin(),tours.end(),[&](const Tour& tour) {
            return std::any_of(ids.begin(),ids.end(),[&](int id) { return tour.has(id); });
        });
        // A Peasant in a mine takes no more orders, so a new one replaces the trip.
        if (tour == tours.end() || (tour->stops.size() == 1 && tour->stops.front().command == Command::Gather))
            return begin(ids,stop);
        auto stops = tour->stops;
        stops.push_back(stop);
        // Newcomers join the command under way. Everyone else carries on.
        if (!std::all_of(ids.begin(),ids.end(),[&](int id) { return tour->has(id); }) &&
            !execute(ids,stops.front())) return false;
        for (int id : ids) leave_tour(id);
        tours.push_back({ids,std::move(stops)});
        return true;
    }

    bool finished(const Tour& tour) {
        const auto& stop = tour.stops.front();
        auto busy = [&](const auto& work) {
            return std::any_of(tour.ids.begin(),tour.ids.end(),[&](int id) { return work.contains(id); });
        };
        if (stop.command == Command::Gather) return !busy(jobs);
        if (stop.command == Command::Convert) return !busy(conversions);
        if (stop.command == Command::Attack) return !busy(targets);
        if (stop.command == Command::Raze) return !busy(mine_attacks);
        if (stop.command == Command::Garrison) return !busy(boarding);
        if (stop.command == Command::Cast) return true; // At once, or skipped
        if (stop.command == Command::Repair) return !busy(repairs);
        auto site = buildings.find(stop.subject);
        if (site == buildings.end() || !site->second.construction) return true;
        // If the builder left or died, another Peasant takes over.
        return !site->second.builder && !execute(tour.ids,stop);
    }

    // Members ready for the next command, or none while a move is under way.
    std::vector<int> arrivals(Tour& tour) {
        constexpr int patience = 60; // Ticks to wait for stragglers or a blocked way
        std::vector<int> arrived;
        std::vector<nav::Point> places;
        for (int id : tour.ids) {
            places.push_back(position(*find(id)));
            if (!orders.contains(id)) arrived.push_back(id);
        }
        const bool blocked = places == tour.places;
        tour.places = std::move(places);
        if (arrived.size() == tour.ids.size()) return arrived;
        if (arrived.empty() && !blocked) tour.waited = 0;
        else if (tour.stops.size() > 1 && ++tour.waited >= patience) return arrived.empty() ? tour.ids : arrived;
        return {};
    }

    void advance_tours() {
        for (auto& tour : tours) {
            std::erase_if(tour.ids,[&](int id) { return !find(id); });
            if (tour.ids.empty()) continue;
            const auto members = tour.ids; // Commands remove units from their tour
            std::vector<int> ready = members;
            if (tour.stops.front().command == Command::Move) ready = arrivals(tour);
            else if (!finished(tour)) ready.clear();
            if (!ready.empty()) {
                tour.waited = 0;
                if (tour.loop) tour.stops.push_back(tour.stops.front());
                tour.stops.pop_front();
                // A fenced-in member would spoil the plan, so then only the rest go.
                // With nobody able to go, the next tick skips the command.
                if (!tour.stops.empty() && !execute(members,tour.stops.front()) && ready.size() < members.size())
                    execute(ready,tour.stops.front());
            }
            tour.ids = members;
        }
        std::erase_if(tours,[](const Tour& tour) { return tour.ids.empty() || tour.stops.empty(); });
    }

    struct March {
        int team;
        nav::Point start, goal;
        std::vector<int> ids;
        std::vector<nav::Point> slots;
    };
    std::vector<March> marches;

    // Only meter departures when two large formations actually converge.
    void coordinate(March march) {
        auto terrain=obstacles(0,march.team);
        std::erase_if(marches,[&](const March& group) {
            for(size_t i=0;i<group.ids.size();++i) {
                auto order=orders.find(group.ids[i]);
                if(order==orders.end() || order->second.path.back()!=group.slots[i] ||
                    targets.contains(group.ids[i]) || jobs.contains(group.ids[i])) return true;
            }
            return false;
        });
        for(auto it=marches.begin(); it!=marches.end(); ++it) {
            if(it->team==march.team) continue;
            bool single_a=false, single_b=false;
            auto a=nav::passing_lane(it->start,it->goal,march.start,terrain,single_a);
            auto b=nav::passing_lane(march.start,march.goal,it->start,terrain,single_b);
            if(a.empty() || b.empty() || single_a!=single_b || nav::distance2(a.front(),b[1])>400*400) continue;
            // Never pull units already beyond the entrance back into the queue.
            auto axis=a[1];
            if (std::any_of(it->ids.begin(),it->ids.end(),[&](int id){
                auto p=position(*find(id));
                return (p.x-a.front().x)*(axis.x-a.front().x)+(p.z-a.front().z)*(axis.z-a.front().z)>0;
            })) continue;
            std::map<int,Order> plans;
            auto stage=[&](const March& group,const nav::Path& lane, bool waits) {
                auto ids=group.ids;
                for(int id:ids) if(!orders.contains(id) || !find(id) || targets.contains(id)) return false;
                auto distance=[&](int id){return nav::distance2(position(*find(id)),lane.front());};
                std::stable_sort(ids.begin(),ids.end(),[&](int l,int r){return distance(l)<distance(r);});
                auto departure = waits ? 0 : tick_;
                for(size_t i=0;i<ids.size();++i) {
                    auto path=nav::route(position(*find(ids[i])),lane.front(),terrain);
                    if(path.empty() || nav::route(lane.back(),group.slots[i],terrain).empty()) return false;
                    auto& plan=plans[ids[i]];
                    plan.path=std::move(path);
                    plan.remaining=lane;
                    plan.remaining.pop_front();
                    plan.remaining.push_back(group.slots[i]);
                    // Give the preceding unit 240 hundredths to clear the entrance.
                    plan.depart=departure;
                    const int speed = find(ids[i])->stats.speed;
                    departure += (240+speed-1)/speed;
                    if (single_a) {
                        if (waits) plan.wait_for=crossing_sequence+1;
                        else plan.crossing=crossing_sequence+1;
                    }
                }
                return true;
            };
            if(!stage(*it,a,false) || !stage(march,b,single_a)) continue;
            if (single_a) ++crossing_sequence;
            for(auto& [id,plan]:plans) orders[id]=std::move(plan);
            marches.erase(it);
            return;
        }
        marches.push_back(std::move(march));
    }

    bool plan_ranks(std::vector<const Entity*> units, nav::Point goal, bool along_z, bool column,
                    const nav::Obstacles& blocked) {
        // Fill nearby free cells, leaving room for paths through a broken rank.
        const int count = int(units.size());
        int width = 1;
        while (width*width < count) ++width;
        if (column) width += width/2;
        else if (width < 10) ++width;
        int depth = (count+width-1)/width;
        std::vector<nav::Point> slots;
        const bool flying = std::all_of(units.begin(),units.end(),[](auto* e) { return e->stats.flier; });
        for(int pad=0;pad<=2*nav::limit && int(slots.size())<count;pad+=240) {
            int across=120*(width-1)+pad, back=120*(depth-1)+pad;
            for(int u=-back;u<=back;u+=240) {
                for(int v=-across;v<=across && int(slots.size())<count;v+=240) {
                    if(pad && std::abs(u)!=back && std::abs(v)!=across) continue;
                    nav::Point point{goal.x+(along_z?u:v),goal.z+(along_z?v:u)};
                    if(nav::inside(point) && nav::clear(point,point,blocked) &&
                       (flying || near_level(point,goal))) slots.push_back(point);
                }
            }
        }
        if(int(slots.size())!=count) return false;
        auto rank = [along_z](nav::Point p) { return along_z ? p : nav::Point{p.z,p.x}; };
        std::sort(slots.begin(),slots.end(),[&](auto a,auto b){return rank(a)<rank(b);});
        std::sort(units.begin(),units.end(),[&](auto a,auto b){return rank(position(*a))<rank(position(*b));});
        std::map<int,nav::Path> paths;
        for(int i=0;i<count;++i) {
            auto path = nav::route(position(*units[i]),slots[i],blocked);
            if(path.empty()) path=nav::route(position(*units[i]),slots[i],terrain_for(*units[i]));
            if(path.empty()) return false;
            paths.emplace(units[i]->id,std::move(path));
        }
        for(auto& [id,path]:paths) orders[id]=std::move(path);
        March group{units.front()->stats.team,{},goal,{},std::move(slots)};
        for(auto* unit:units) {
            group.ids.push_back(unit->id);
            group.start.x+=unit->x100;
            group.start.z+=unit->z100;
        }
        group.start.x/=count;
        group.start.z/=count;
        if (!units.front()->stats.flier) coordinate(std::move(group));
        return true;
    }

    bool plan_group(const std::vector<int>& ids, int x, int z, bool column) {
        x = std::clamp(x,nav::west,nav::east);
        z = std::clamp(z,-nav::limit,nav::limit);
        std::vector<const Entity*> units;
        int64_t dx = 0, dz = 0;
        for (const auto& e : active) {
            if (e.type != "unit" || std::find(ids.begin(),ids.end(),e.id) == ids.end()) continue;
            units.push_back(&e);
            dx += x - e.x100;
            dz += z - e.z100;
        }
        if (units.empty() || units.size() != ids.size() || units.size() > 400) return false;
        const int half = 75 * (int(units.size())-1);
        const bool preferred = (std::abs(dx) > std::abs(dz)) != column;
        // A group with anyone on foot travels as one on the ground.
        const bool flying = std::all_of(units.begin(),units.end(),[](auto* e) { return e->stats.flier; });
        auto blocked = flying ? nav::Obstacles{} : obstacles(0,units.front()->stats.team);
        for (const auto& e : active)
            if (e.type == "unit" && e.stats.flier == flying && std::find(ids.begin(),ids.end(),e.id) == ids.end())
                blocked.push_back({position(e),110});

        if (units.size()>10) return plan_ranks(units,{x,z},preferred,column,blocked);
        auto placement = blocked;
        // Leave half a world unit of approach room around trees for regrouping.
        if (units.size() > 1 && !flying)
            for (size_t i=0; i<trees.size(); ++i) placement[i].radius += 50;
        const nav::Point goal{x,z};
        auto line = flying ? nav::formation(goal,half,preferred,placement)
                           : nav::formation(goal,half,preferred,placement,[&](nav::Point p) { return near_level(p,goal); });
        if (line.slots.empty()) return false;
        auto axis = [&](auto e) { return line.along_z ? e->z100 : e->x100; };
        std::sort(units.begin(),units.end(),[&](auto a, auto b) {
            return axis(a) == axis(b) ? a->id < b->id : axis(a) < axis(b);
        });

        if (follow_line(units,line,blocked)) return true;

        // Plan atomically. Keep approaches clear of already reserved final slots.
        std::map<int,nav::Path> paths;
        for (size_t i=0; i<units.size(); ++i) {
            auto start = position(*units[i]);
            auto reserved = blocked;
            for (auto slot : line.slots)
                if (slot != line.slots[i] && nav::distance2(start,slot) >= 110*110)
                    reserved.push_back({slot,110});
            auto path = nav::route(start,line.slots[i],reserved);
            if (path.empty()) path = nav::route(start,line.slots[i],blocked);
            if (path.empty()) return false;
            paths.emplace(units[i]->id,std::move(path));
        }
        for (auto& [id,path] : paths) orders[id] = std::move(path);
        return true;
    }

public:
    const std::string& outcome() const { return result; }
    uint64_t countdown() const { return attack_tick > tick_ ? attack_tick-tick_ : 0; }
    void start_match(uint64_t tick) { attack_tick = tick; }
    // A match keeps the catalog it was given across resets.
    void reset() { auto kept = std::move(catalog_); *this = World{}; catalog_ = std::move(kept); }
    void use(Catalog catalog) { catalog_ = std::move(catalog); }
    const Catalog& catalog() const { return catalog_; }
    uint64_t tick() const { return tick_; }
    // Each cycle starts with day_ticks of day, then night_ticks of night.
    bool night() const {
        const uint64_t day = catalog_.rules.day_ticks, cycle = day + catalog_.rules.night_ticks;
        return tick_ % cycle >= day;
    }
    // Ticks until day turns to night or night to day.
    uint64_t daylight_change() const {
        const uint64_t day = catalog_.rules.day_ticks, cycle = day + catalog_.rules.night_ticks;
        const uint64_t at = tick_ % cycle;
        return at < day ? day - at : cycle - at;
    }
    // The Combat a unit fights with now; 0 when there is no such entity.
    int combat(int id) const {
        const auto* e = find(id);
        return e ? combat_now(*e) : 0;
    }

    void schedule(uint64_t tick, Entity entity) {
        if (tick <= tick_) return;
        next_id = std::max(next_id,int64_t(entity.id)+1);
        pending.emplace(tick, entity);
    }

    void step() {
        if (result != "playing") return;
        ++tick_;
        for (auto& mine : nodes)
            if (mine.rebuilding && !--mine.rebuilding) mine.hp = mine.max_hp();
        close_gates();
        manage_mines();
        manage_camp();
        acquire_nearby();
        decide();
        pursue();
        advance_units();
        board();
        combat();
        for (auto& e : active)
            if (e.type == "unit" && caster(e.stats.role))
                e.mana8 = std::min(mana_max*mana_scale,e.mana8+mana_regen);
        cast_on_their_own();
        advance_tours();
        convert_mines();
        harvest();
        produce();
        mend();
        while (!pending.empty() && pending.begin()->first == tick_) {
            auto spawn = pending.begin()->second;
            pending.erase(pending.begin());
            if (spawn.type == "unit" && std::any_of(nodes.begin(), nodes.end(), [&](const Deposit& node) {
                return node.present() && touches(position(spawn),mine_box(node.location));
            })) {
                auto free = nav::formation(position(spawn),0,false,obstacles(-1));
                if (free.slots.empty()) {
                    pending.emplace(tick_+1,spawn);
                    continue;
                }
                spawn.x100 = free.slots.front().x;
                spawn.z100 = free.slots.front().z;
            }
            if (spawn.stats.team == 2 && spawn.type == "unit" && (spawn.stats.role == Role::Peasant || !camp_found)) {
                camp = position(spawn);
                camp_found = true;
            }
            if (spawn.stats.team == 1 && (!blue_start || spawn.type == "palace")) blue_start = position(spawn);
            if (spawn.type != "unit") {
                // Buildings and temples stand on the grid.
                auto p = site(spawn.type,int(spawn.x100),int(spawn.z100),spawn.turned);
                spawn.x100 = p.x;
                spawn.z100 = p.z;
            }
            if (building_type(spawn.type)) buildings[spawn.id].construction = 0;
            active.push_back(spawn);
        }
        observe();
        resolve_match();
    }

    // Without fog every team sees the whole map, for sandbox and isolated tests.
    void enable_fog() { fog = true; }
    Sight sight(int team, nav::Point p) const {
        if (!fog) return Sight::Visible;
        auto vision = visions.find(team);
        return vision == visions.end() ? Sight::Unseen : vision->second.at(p);
    }

    // What a team may know. The player's client reads this, not the snapshot.
    std::vector<Sighting> view(int team) const {
        std::vector<Sighting> result;
        for (const auto& e : active)
            if (sees(team,e)) result.push_back({e,true});
        if (auto known = memories.find(team); known != memories.end())
            for (auto [id,e] : known->second) {
                if (sight(team,position(e)) == Sight::Visible) continue;
                if (e.stats.team == team) {
                    // A team knows it lost a building, not who holds it now.
                    if (!find(id)) continue;
                    if (find(id)->stats.team == team) continue;
                    e.stats.team = 0;
                }
                result.push_back({e,false});
            }
        return result;
    }

    const std::vector<Entity>& snapshot() const { return active; }
};
