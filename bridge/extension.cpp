#include "balance.hpp"
#include "fixture.hpp"
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/godot.hpp>

using namespace godot;

class WarlordsSimulation : public RefCounted {
    GDCLASS(WarlordsSimulation, RefCounted)
    World world;

protected:
    static void _bind_methods() {
        ClassDB::bind_method(D_METHOD("resume_build", "builder", "id"), &WarlordsSimulation::resume_build);
        ClassDB::bind_method(D_METHOD("upgrade","id"), &WarlordsSimulation::upgrade);
        ClassDB::bind_method(D_METHOD("level"), &WarlordsSimulation::level);
        ClassDB::bind_method(D_METHOD("recruit", "id", "role"), &WarlordsSimulation::recruit);
        ClassDB::bind_method(D_METHOD("unqueue", "id", "index"), &WarlordsSimulation::unqueue);
        ClassDB::bind_method(D_METHOD("toggle_repeat", "id", "role"), &WarlordsSimulation::toggle_repeat);
        ClassDB::bind_method(D_METHOD("production", "id"), &WarlordsSimulation::production);
        ClassDB::bind_method(D_METHOD("repeating", "id"), &WarlordsSimulation::repeating);
        ClassDB::bind_method(D_METHOD("max_queue"), &WarlordsSimulation::max_queue);
        ClassDB::bind_method(D_METHOD("missing", "role", "site"), &WarlordsSimulation::missing,DEFVAL(0));
        ClassDB::bind_method(D_METHOD("recruits"), &WarlordsSimulation::recruits);
        ClassDB::bind_method(D_METHOD("upgrades","kind"), &WarlordsSimulation::upgrades);
        ClassDB::bind_method(D_METHOD("researches"), &WarlordsSimulation::researches);
        ClassDB::bind_method(D_METHOD("usable","id"), &WarlordsSimulation::usable);
        ClassDB::bind_method(D_METHOD("ruins"), &WarlordsSimulation::ruins);
        ClassDB::bind_method(D_METHOD("heal_group","ids"), &WarlordsSimulation::heal_group);
        ClassDB::bind_method(D_METHOD("cast_one","ids","code","x100","z100"), &WarlordsSimulation::cast_one);
        ClassDB::bind_method(D_METHOD("queue_cast","ids","code","x100","z100"), &WarlordsSimulation::queue_cast);
        ClassDB::bind_method(D_METHOD("queue_convert_here","ids"), &WarlordsSimulation::queue_convert_here);
        ClassDB::bind_method(D_METHOD("repair_group","ids","site"), &WarlordsSimulation::repair_group);
        ClassDB::bind_method(D_METHOD("queue_repair","ids","site"), &WarlordsSimulation::queue_repair);
        ClassDB::bind_method(D_METHOD("repairing","id"), &WarlordsSimulation::repairing);
        ClassDB::bind_method(D_METHOD("spells"), &WarlordsSimulation::spells);
        ClassDB::bind_method(D_METHOD("mana","id"), &WarlordsSimulation::mana);
        ClassDB::bind_method(D_METHOD("terrified","id"), &WarlordsSimulation::terrified);
        ClassDB::bind_method(D_METHOD("learned"), &WarlordsSimulation::learned);
        ClassDB::bind_method(D_METHOD("study","id","code"), &WarlordsSimulation::study);
        ClassDB::bind_method(D_METHOD("can_study","id","code"), &WarlordsSimulation::can_study);
        ClassDB::bind_method(D_METHOD("trade","from","to","amount"), &WarlordsSimulation::trade);
        ClassDB::bind_method(D_METHOD("wall_line","x1","z1","x2","z2"), &WarlordsSimulation::wall_line);
        ClassDB::bind_method(D_METHOD("build_wall","ids","x1","z1","x2","z2","queued"), &WarlordsSimulation::build_wall);
        ClassDB::bind_method(D_METHOD("lock_gate","id","locked"), &WarlordsSimulation::lock_gate);
        ClassDB::bind_method(D_METHOD("gates"), &WarlordsSimulation::gates);
        ClassDB::bind_method(D_METHOD("build", "builder", "kind", "x", "z", "turned"), &WarlordsSimulation::build,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("can_build", "builder", "kind", "x", "z", "turned"), &WarlordsSimulation::can_build,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("build_refusal", "builder", "kind", "x", "z", "turned"), &WarlordsSimulation::build_refusal,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("site", "kind", "x", "z", "turned"), &WarlordsSimulation::site,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("facing", "kind", "x", "z", "turned"), &WarlordsSimulation::facing);
        ClassDB::bind_method(D_METHOD("cell"), &WarlordsSimulation::cell);
        ClassDB::bind_method(D_METHOD("cells", "kind"), &WarlordsSimulation::cells);
        ClassDB::bind_method(D_METHOD("gather", "id", "index"), &WarlordsSimulation::gather);
        ClassDB::bind_method(D_METHOD("attack_mine", "id", "index"), &WarlordsSimulation::attack_mine);
        ClassDB::bind_method(D_METHOD("mine_view"), &WarlordsSimulation::mine_view);
        ClassDB::bind_method(D_METHOD("deposits"), &WarlordsSimulation::deposits);
        ClassDB::bind_method(D_METHOD("sites"), &WarlordsSimulation::sites);
        ClassDB::bind_method(D_METHOD("economy"), &WarlordsSimulation::economy);
        ClassDB::bind_method(D_METHOD("reset", "json"), &WarlordsSimulation::reset);
        ClassDB::bind_method(D_METHOD("step"), &WarlordsSimulation::step);
        ClassDB::bind_method(D_METHOD("move_to", "id", "x100", "z100"), &WarlordsSimulation::move_to);
        ClassDB::bind_method(D_METHOD("attack", "id", "victim"), &WarlordsSimulation::attack);
        ClassDB::bind_method(D_METHOD("stance","id","aggressive"), &WarlordsSimulation::stance);
        ClassDB::bind_method(D_METHOD("aggressive","id"), &WarlordsSimulation::aggressive);
        ClassDB::bind_method(D_METHOD("move_group", "ids", "x100", "z100","column"), &WarlordsSimulation::move_group,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("queue_move", "ids", "x100", "z100", "column"), &WarlordsSimulation::queue_move,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("attack_group", "ids", "victim"), &WarlordsSimulation::attack_group);
        ClassDB::bind_method(D_METHOD("queue_attack", "ids", "victim"), &WarlordsSimulation::queue_attack);
        ClassDB::bind_method(D_METHOD("attack_mine_group", "ids", "index"), &WarlordsSimulation::attack_mine_group);
        ClassDB::bind_method(D_METHOD("queue_attack_mine", "ids", "index"), &WarlordsSimulation::queue_attack_mine);
        ClassDB::bind_method(D_METHOD("queue_gather", "ids", "index"), &WarlordsSimulation::queue_gather);
        ClassDB::bind_method(D_METHOD("convert", "id", "index"), &WarlordsSimulation::convert,DEFVAL(-1));
        ClassDB::bind_method(D_METHOD("queue_convert", "ids", "index"), &WarlordsSimulation::queue_convert);
        ClassDB::bind_method(D_METHOD("convertible", "id"), &WarlordsSimulation::convertible);
        ClassDB::bind_method(D_METHOD("converting", "id"), &WarlordsSimulation::converting);
        ClassDB::bind_method(D_METHOD("conversion", "id"), &WarlordsSimulation::conversion);
        ClassDB::bind_method(D_METHOD("conversion_radius", "id"), &WarlordsSimulation::conversion_radius);
        ClassDB::bind_method(D_METHOD("queue_resume", "ids", "site"), &WarlordsSimulation::queue_resume);
        ClassDB::bind_method(D_METHOD("queue_build", "ids", "kind", "x100", "z100", "turned"), &WarlordsSimulation::queue_build,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("garrison", "ids", "tower"), &WarlordsSimulation::garrison);
        ClassDB::bind_method(D_METHOD("queue_garrison", "ids", "tower"), &WarlordsSimulation::queue_garrison);
        ClassDB::bind_method(D_METHOD("unload", "tower", "unit"), &WarlordsSimulation::unload,DEFVAL(0));
        ClassDB::bind_method(D_METHOD("crew", "tower"), &WarlordsSimulation::crew);
        ClassDB::bind_method(D_METHOD("tower", "id"), &WarlordsSimulation::tower);
        ClassDB::bind_method(D_METHOD("unit_stats", "id"), &WarlordsSimulation::unit_stats);
        ClassDB::bind_method(D_METHOD("patrol", "ids", "x100", "z100", "column"), &WarlordsSimulation::patrol,DEFVAL(false));
        ClassDB::bind_method(D_METHOD("destroy", "ids"), &WarlordsSimulation::destroy);
        ClassDB::bind_method(D_METHOD("shots"), &WarlordsSimulation::shots);
        ClassDB::bind_method(D_METHOD("catalog"), &WarlordsSimulation::catalog);
        ClassDB::bind_method(D_METHOD("rally", "id", "x100", "z100"), &WarlordsSimulation::rally);
        ClassDB::bind_method(D_METHOD("clear_rally", "id"), &WarlordsSimulation::clear_rally);
        ClassDB::bind_method(D_METHOD("rally_point", "id"), &WarlordsSimulation::rally_point);
        ClassDB::bind_method(D_METHOD("waypoints", "id"), &WarlordsSimulation::waypoints);
        ClassDB::bind_method(D_METHOD("tick"), &WarlordsSimulation::tick);
        ClassDB::bind_method(D_METHOD("outcome"), &WarlordsSimulation::outcome);
        ClassDB::bind_method(D_METHOD("countdown"), &WarlordsSimulation::countdown);
        ClassDB::bind_method(D_METHOD("night"), &WarlordsSimulation::night);
        ClassDB::bind_method(D_METHOD("daylight_change"), &WarlordsSimulation::daylight_change);
        ClassDB::bind_method(D_METHOD("idle_peasants"), &WarlordsSimulation::idle_peasants);
        ClassDB::bind_method(D_METHOD("view"), &WarlordsSimulation::view);
        ClassDB::bind_method(D_METHOD("vision"), &WarlordsSimulation::vision);
        ClassDB::bind_method(D_METHOD("grounds"), &WarlordsSimulation::grounds);
        ClassDB::bind_method(D_METHOD("ground_height","x","z"), &WarlordsSimulation::ground_height);
        ClassDB::bind_method(D_METHOD("snapshot"), &WarlordsSimulation::snapshot);
    }

    // Content files staged by bridge/build.sh, read again at every reset.
    static Json::Value staged(const std::string& path) {
        const String full = String("res://bin/content/") + String::utf8(path.c_str());
        if (!FileAccess::file_exists(full)) throw std::invalid_argument(path + ": missing, run bridge/build.sh");
        return parse_document(FileAccess::get_file_as_string(full).utf8().get_data(),path);
    }
    static Catalog balance() {
        BalanceFiles files;
        for (const auto& id : balance_unit_ids()) files.units[id] = staged("balance/units/" + id + ".json");
        for (const auto& id : balance_mechanic_ids()) files.mechanics[id] = staged("mechanics/" + id + ".json");
        return load_catalog(files);
    }

public:
    // Starts a match from the scene, with the units and mechanics of the
    // Balance files. Returns an empty string, or why the match cannot start.
    String reset(const String& json) {
        try {
            world = load_scene(json.utf8().get_data(),true,balance());
            return {};
        } catch (const std::exception& e) {
            return String::utf8(e.what());
        }
    }

    bool stance(int id, bool enabled) { return world.stance(id,enabled); }
    bool aggressive(int id) const {
        for (const auto& e : world.snapshot()) if (e.id==id) return e.aggressive;
        return false;
    }
    static std::vector<int> selected(const Array& selection) {
        std::vector<int> ids;
        for (int i=0; i<selection.size(); ++i) ids.push_back(int(selection[i]));
        return ids;
    }
    bool move_group(const Array& selection, int x100, int z100, bool column) {
        return world.move_group(selected(selection),x100,z100,column);
    }
    bool queue_move(const Array& selection, int x100, int z100, bool column) {
        return world.queue_move(selected(selection),x100,z100,column);
    }
    bool patrol(const Array& selection, int x100, int z100, bool column) {
        return world.patrol(selected(selection),x100,z100,column);
    }
    int destroy(const Array& ids) { return world.destroy(selected(ids)); }
    bool attack_group(const Array& ids, int victim) { return world.attack_group(selected(ids),victim); }
    bool queue_attack(const Array& ids, int victim) { return world.queue_attack(selected(ids),victim); }
    bool attack_mine_group(const Array& ids, int index) { return index >= 0 && world.attack_mine_group(selected(ids),index); }
    bool queue_attack_mine(const Array& ids, int index) { return index >= 0 && world.queue_attack_mine(selected(ids),index); }
    bool queue_gather(const Array& ids, int index) { return world.queue_gather(selected(ids),index); }
    bool queue_resume(const Array& ids, int site) { return world.queue_resume(selected(ids),site); }
    bool queue_build(const Array& ids, const String& kind, int x100, int z100, bool turned) {
        return world.queue_build(selected(ids),kind.utf8().get_data(),x100,z100,1,turned);
    }

    bool garrison(const Array& ids, int tower) { return world.garrison(selected(ids),tower); }
    bool queue_garrison(const Array& ids, int tower) { return world.queue_garrison(selected(ids),tower); }
    bool unload(int tower, int unit) { return world.unload(tower,unit); }

    // Snapshot rows of the units inside a tower.
    Array crew(int tower) const {
        Array rows;
        if (world.sites().contains(tower))
            for (const auto& e : world.crew(tower)) rows.push_back(row(e));
        return rows;
    }

    // What the selection panel shows of a unit, as WBC2 does (T120): Combat,
    // Hits, Speed, Damage, Range (0 for melee) and View, in world units.
    Dictionary unit_stats(int id) const {
        Dictionary result;
        for (const auto& e : world.snapshot()) {
            if (e.id != id || e.type != "unit") continue;
            result["combat"] = e.stats.combat;
            result["hits"] = e.hp;
            result["max_hits"] = e.stats.max_hp;
            result["speed"] = e.stats.speed;
            result["damage"] = e.stats.damage;
            result["range"] = e.stats.missile ? e.stats.range100 / 100.0 : 0.0;
            result["view"] = e.stats.sight100 / 100.0;
        }
        return result;
    }

    Dictionary tower(int id) const {
        Dictionary result;
        if (!world.sites().contains(id)) return result;
        const auto arms = world.tower(id);
        result["combat"] = arms.combat;
        result["damage"] = arms.damage;
        result["range"] = arms.range100 / 100.0;
        return result;
    }

    // Missiles of the last tick, as [attacker, victim, damage type].
    Array shots() const {
        Array rows;
        for (const auto& shot : world.shots())
            rows.push_back(Array::make(shot.from,shot.to,int(shot.type)));
        return rows;
    }

    // What each kind of building costs and needs.
    Dictionary catalog() const {
        Dictionary result;
        for (const auto& type : human_buildings) {
            Dictionary entry;
            entry["price"] = price(world.catalog().rules.price(type.kind));
            entry["palace"] = type.palace;
            entry["ticks"] = world.catalog().rules.ticks(type.kind);
            // Footprint in cells and half its side in world units (T106); a
            // long one (the gate, T118) is length cells along x, or along z
            // when turned, and cells deep.
            entry["cells"] = world.catalog().rules.footprint(type.kind);
            entry["length"] = world.catalog().rules.length(type.kind);
            entry["radius"] = world.catalog().rules.footprint(type.kind)*nav::cell/200.0;
            result[type.kind] = entry;
        }
        return result;
    }

    bool rally(int id, int x100, int z100) { return world.rally(id,x100,z100); }
    bool clear_rally(int id) { return world.clear_rally(id); }
    // The building's flag as Vector2(x, z), or null without one.
    Variant rally_point(int id) const {
        auto site = world.sites().find(id);
        if (site == world.sites().end() || !site->second.rally) return {};
        return Vector2(site->second.rally->x/100.0,site->second.rally->z/100.0);
    }

    // Points still ahead of a unit, as Vector2(x, z) in world units.
    Array waypoints(int id) const {
        Array points;
        for (auto p : world.waypoints(id)) points.push_back(Vector2(p.x/100.0,p.z/100.0));
        return points;
    }

    Dictionary economy() const {
        Dictionary result;
        for (auto kind : {"gold","stone","metal","crystal"}) result[kind] = world.balance(kind);
        return result;
    }

    bool attack_mine(int id, int index) { return world.attack_mine(id,index); }

    // Rows of [kind, x, z, left, level, team, workers, hp, rebuild seconds].
    Array deposits() const { return mine_rows(false); }
    Array mine_view() const { return mine_rows(true); }
    // Destroyed temples blue has explored: kind, x, z, seconds until they return.
    Array ruins() const {
        Array rows;
        for (const auto& ruin : world.ruins())
            if (world.sight(1,ruin.location) != Sight::Unseen)
                rows.push_back(Array::make(String(ruin.kind.c_str()),ruin.location.x/100.0,ruin.location.z/100.0,
                                           int((ruin.back-world.tick()+19)/20)));
        return rows;
    }
    Array mine_rows(bool player) const {
        Array rows;
        for (const auto& node : world.deposits()) {
            auto view = player && world.sight(1,node.location)!=Sight::Visible ? node.remembered(1) : node.state();
            rows.push_back(Array::make(String(node.kind.c_str()), node.location.x / 100.0,
                                       node.location.z / 100.0, view.left, node.level, view.team,
                                       view.workers,view.hp,(view.rebuilding+19)/20,node.max_hp()));
        }
        return rows;
    }

    Dictionary sites() const {
        Dictionary result;
        for (const auto& [id,site] : world.sites())
            result[id] = Array::make(site.construction,site.queued(),site.remaining,site.level,site.upgrading,world.duration(id),
                                     site.study_left,String(site.studying.c_str()));
        return result;
    }

    Array idle_peasants() const {
        Array ids;
        for (int id : world.idle_peasants(1)) ids.push_back(id);
        return ids;
    }

    bool gather(int id, int index) { return world.gather(id,index); }
    bool convert(int id, int index) { return world.convert(id,index); }
    bool queue_convert(const Array& ids, int index) { return world.queue_convert(selected(ids),index); }
    int convertible(int id) { return world.convertible(id); }
    bool converting(int id) const { return world.converting(id); }
    int conversion(int id) const { return world.conversion(id); }
    // In world units; 0 for anything that cannot convert now.
    double conversion_radius(int id) const { return world.conversion_radius(id)/100.0; }
    // Turned asks a long building (a gate) to run along z (T118).
    bool can_build(int builder, const String& kind, int x, int z, bool turned) {
        return world.can_build(builder,kind.utf8().get_data(),x,z,1,turned);
    }
    // Why the builder may not raise this building at x, z, or "" (T112).
    String build_refusal(int builder, const String& kind, int x, int z, bool turned) {
        return String::utf8(world.build_refusal(builder,kind.utf8().get_data(),x,z,1,turned).c_str());
    }
    // Where a building of this kind asked for at x, z (hundredths) would stand.
    Vector2i site(const String& kind, int x, int z, bool turned) const {
        auto p = world.site(kind.utf8().get_data(),x,z,turned);
        return Vector2i(p.x,p.z);
    }
    // Whether a building asked for at x, z runs along z: over the player's
    // wall a gate takes the wall's direction, elsewhere it is as asked (T118).
    bool facing(const String& kind, int x, int z, bool turned) const {
        return world.facing(kind.utf8().get_data(),x,z,turned);
    }
    // Side of a map cell, in hundredths.
    int cell() const { return nav::cell; }
    // Cells on each side of a building, temple or mine ("mine") footprint.
    int cells(const String& kind) const { return world.catalog().rules.footprint(kind.utf8().get_data()); }
    bool build(int builder, const String& kind, int x, int z, bool turned) {
        return world.build(builder,kind.utf8().get_data(),x,z,1,turned);
    }
    bool resume_build(int builder, int id) { return world.resume(builder,id); }
    bool upgrade(int id) { return world.upgrade(id); }
    int level() const { return world.level(1); }

    static const RecruitType* recruit_named(const String& role) {
        for (const auto& type : human_recruits) if (role == role_name(type.role)) return &type;
        return nullptr;
    }
    bool recruit(int id, const String& role) {
        const auto* type = recruit_named(role);
        return type && world.recruit(id,type->role);
    }
    // T113: queue without the cap of five, and types on repeat.
    bool unqueue(int id, int index) { return world.unqueue(id,index); }
    bool toggle_repeat(int id, const String& role) {
        const auto* type = recruit_named(role);
        return type && world.toggle_repeat(id,type->role);
    }
    // The units queued in a building, the one in training first.
    Array production(int id) const {
        Array roles;
        if (world.sites().contains(id))
            for (Role role : world.sites().at(id).queue) roles.push_back(String(role_name(role)));
        return roles;
    }
    // Its types on repeat, in the order they were marked.
    Array repeating(int id) const {
        Array roles;
        if (world.sites().contains(id))
            for (Role role : world.repeating(id)) roles.push_back(String(role_name(role)));
        return roles;
    }
    int max_queue() const { return World::max_queue; }
    // What blue still lacks for a unit, or an empty string.
    String missing(const String& role, int site) const {
        const auto* type = recruit_named(role);
        return type ? String(world.missing(type->role,1,site).c_str()) : String("Unknown unit");
    }
    static Dictionary price(const Price& cost) {
        Dictionary result;
        result["gold"] = cost.gold;
        result["metal"] = cost.metal;
        result["crystal"] = cost.crystal;
        result["stone"] = cost.stone;
        return result;
    }
    Array recruits() const {
        Array rows;
        for (const auto& type : world.catalog().recruits) {
            Dictionary entry;
            entry["role"] = role_name(type.role);
            entry["site"] = type.site;
            entry["price"] = price(type.price);
            rows.push_back(entry);
        }
        return rows;
    }
    Array upgrades(const String& kind) const {
        Array rows;
        for (const auto& next : human_upgrades) {
            if (kind != next.kind) continue;
            Dictionary row;
            row["price"] = price(next.price);
            row["palace"] = next.palace;
            rows.push_back(row);
        }
        return rows;
    }
    // Research of every building: code, name, site, price, building level, need, effect.
    Array researches() const {
        Array rows;
        for (const auto& type : human_research) {
            Dictionary row;
            row["code"] = type.code;
            row["name"] = type.name;
            row["site"] = type.site;
            row["price"] = price(type.price);
            row["level"] = type.level;
            row["needs"] = type.needs ? String(type.needs) : String();
            row["effect"] = type.effect;
            rows.push_back(row);
        }
        return rows;
    }
    Array learned() const {
        Array codes;
        for (const auto& code : world.learned(1)) codes.push_back(String(code.c_str()));
        return codes;
    }
    bool study(int id, const String& code) { return world.study(id,code.utf8().get_data()); }
    bool can_study(int id, const String& code) const { return world.can_study(id,code.utf8().get_data()); }
    // One mage of the spell's type among the ids casts it, the closest to
    // the point with enough mana. Returns its id, or 0.
    int cast_one(const Array& ids, const String& code, int x100, int z100) {
        return world.cast_one(selected(ids),code.utf8().get_data(),{x100,z100});
    }
    bool queue_cast(const Array& ids, const String& code, int x100, int z100) {
        return world.queue_cast(selected(ids),code.utf8().get_data(),x100,z100);
    }
    bool queue_convert_here(const Array& ids) { return world.queue_convert_here(selected(ids)); }
    bool repair_group(const Array& ids, int site) { return world.repair_group(selected(ids),site); }
    bool queue_repair(const Array& ids, int site) { return world.queue_repair(selected(ids),site); }
    bool repairing(int id) const { return world.repairing(id); }
    // Spells by caster: code, name, caster, slot, mana, summary.
    Array spells() const {
        Array rows;
        for (const auto& spell : human_spells) {
            Dictionary row;
            row["code"] = spell.code;
            row["name"] = spell.name;
            row["caster"] = role_name(spell.caster);
            auto list = spells_of(spell.caster);
            row["slot"] = int(std::find(list.begin(),list.end(),&spell)-list.begin());
            row["mana"] = spell.mana;
            row["summary"] = spell.summary;
            rows.push_back(row);
        }
        return rows;
    }
    int mana(int id) const { return world.mana(id); }
    int heal_group(const Array& ids) {
        int count = 0;
        for (int i=0; i<ids.size(); ++i) count += world.heal_group(int(ids[i]));
        return count;
    }
    bool terrified(int id) const { return world.terrified(id); }
    bool usable(int id) const { return world.usable(id); }
    bool trade(const String& from, const String& to, int amount) {
        return world.trade(from.utf8().get_data(),to.utf8().get_data(),amount);
    }
    Array wall_line(int x1, int z1, int x2, int z2) const {
        Array points;
        for (auto p : world.wall_line({x1,z1},{x2,z2})) points.push_back(Vector2i(p.x,p.z));
        return points;
    }
    int build_wall(const Array& ids, int x1, int z1, int x2, int z2, bool queued) {
        return world.build_wall(selected(ids),x1,z1,x2,z2,queued);
    }

    bool lock_gate(int id, bool locked) { return world.lock_gate(id,locked); }
    // Gates the player sees (T114): id to [state, along_x, locked]. The state is
    // "open", "closed" or "locked"; along_x is true when the gate runs along
    // x, as its door does (T118: it is not turned); locked is the owner's
    // order, which waits for the gate to empty.
    Dictionary gates() const {
        Dictionary result;
        for (const auto& e : world.snapshot()) {
            if (e.type != "gate" || (e.stats.team != 1 && world.sight(1,{int(e.x100),int(e.z100)}) != Sight::Visible)) continue;
            const String state = world.gate_state(e.id) == "open" && e.stats.team == 1 ? "open" :
                                 world.gate_state(e.id) == "locked" ? "locked" : "closed";
            const auto site = world.sites().find(e.id);
            result[e.id] = Array::make(state,!e.turned,e.stats.team == 1 && site != world.sites().end() && site->second.locked);
        }
        return result;
    }

    bool attack(int id, int victim) { return world.attack(id,victim); }
    bool move_to(int id, int x100, int z100) { return world.move_to(id, x100, z100); }
    void step() { world.step(); }
    int64_t tick() const { return world.tick(); }
    String outcome() const { return String(world.outcome().c_str()); }
    int64_t countdown() const { return world.countdown(); }
    bool night() const { return world.night(); }
    int64_t daylight_change() const { return world.daylight_change(); }

    static Array row(const Entity& e) {
        const bool scenery = e.type == "building";
        return Array::make(e.id, String(e.type.c_str()), e.x100 / 100.0, e.z100 / 100.0,
                           scenery ? 0 : e.stats.team, scenery ? 0 : e.hp, scenery ? 0 : e.stats.max_hp,
                           String(e.type == "unit" ? role_name(e.stats.role) : ""));
    }

    // The whole world, for tests and tools. The player's client reads view().
    Array snapshot() const {
        Array rows;
        for (const auto& e : world.snapshot()) rows.push_back(row(e));
        return rows;
    }

    // Snapshot rows the player may know, plus whether each one is in sight now.
    Array view() const {
        Array rows;
        for (const auto& sighting : world.view(1)) {
            Array known = row(sighting.entity);
            known.push_back(sighting.visible);
            rows.push_back(known);
        }
        return rows;
    }

    // One byte per map cell, row by row: 0 unseen, 1 explored, 2 visible.
    // The ground of each map cell (T107), x first from the corner of lowest x
    // and z: 0, 2 and 4 for low, middle and high, odd on a ramp between them.
    PackedByteArray grounds() const {
        PackedByteArray cells;
        const auto all = world.ground().grounds();
        cells.resize(int64_t(all.size()));
        for (size_t i=0; i<all.size(); ++i) cells[int64_t(i)] = all[i];
        return cells;
    }
    // Height of the ground at x, z in world units, in levels (1.0 is middle ground).
    double ground_height(double x, double z) const {
        return world.ground().height({int(std::lround(x*100)),int(std::lround(z*100))})/double(nav::Elevation::rise);
    }
    PackedByteArray vision() const {
        PackedByteArray cells;
        cells.resize(Vision::side*Vision::side);
        for (int row=0; row<Vision::side; ++row)
            for (int col=0; col<Vision::side; ++col)
                cells[row*Vision::side+col] = uint8_t(world.sight(1,{100*col+nav::west,100*row-nav::limit}));
        return cells;
    }
};

extern "C" GDExtensionBool GDE_EXPORT warlords_init(
        GDExtensionInterfaceGetProcAddress address, GDExtensionClassLibraryPtr library,
        GDExtensionInitialization* initialization) {
    GDExtensionBinding::InitObject init(address, library, initialization);
    init.register_initializer([](ModuleInitializationLevel level) {
        if (level == MODULE_INITIALIZATION_LEVEL_SCENE)
            GDREGISTER_CLASS(WarlordsSimulation);
    });
    init.register_terminator([](ModuleInitializationLevel) {});
    init.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
    return init.init();
}
