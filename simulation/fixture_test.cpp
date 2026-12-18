#include "fixture.hpp"
#include <cassert>
#include <fstream>
#include <sstream>

static nav::Point at(const Entity& e) { return {int(e.x100),int(e.z100)}; }

int main() {
    std::ifstream file("../content/prototype/scene.json");
    std::ostringstream data;
    data << file.rdbuf();
    auto json = data.str();
    auto world = load_scene(json);
    assert(world.countdown() == 1200);
    auto unattended = world;
    for (int i=0;i<1200;++i) unattended.step();
    assert(unattended.snapshot()[0].hp==10 && unattended.snapshot()[1].hp==300);
    for (int i=0;i<6000;++i) unattended.step(); // Red marches 120 units first
    assert(unattended.outcome() == "defeat");
    auto growth = world;
    growth.start_match(40000);
    for(int i=0;i<34000;++i) growth.step(); // The bigger map leaves red fewer mines at first
    assert(growth.level(2)==5);
    // Red expands beyond its base: it holds a mine more than 30 units away.
    assert(std::any_of(growth.deposits().begin(),growth.deposits().end(),[](const Deposit& mine) {
        return mine.team == 2 && nav::distance2(mine.location,{11100,-100}) > 3000*3000;
    }));
    assert(std::any_of(growth.snapshot().begin(),growth.snapshot().end(),
        [](const Entity& e){return e.type=="library" && e.stats.team==2;}));
    assert(std::any_of(growth.snapshot().begin(), growth.snapshot().end(),
        [](const Entity& e){return e.stats.role==Role::Squire;}));
    assert(!unattended.sites().empty());
    assert(unattended.deposits()[4].left < 15000 && !unattended.deposits()[4].inside.empty());
    // T102: red founds its own Palace near its start and keeps it.
    assert(std::any_of(unattended.snapshot().begin(),unattended.snapshot().end(),[&](const Entity& e) {
        return e.type == "palace" && e.stats.team == 2 && !unattended.sites().at(e.id).construction &&
            nav::distance2(at(e),{11100,-100}) < 2000*2000;
    }));
    bool recruited = false;
    for (auto& e : unattended.snapshot())
        if (e.id > 7 && e.stats.team == 2 && e.type == "unit") recruited = true;
    assert(recruited);
    assert(world.balance("gold") == 300 && world.balance("stone") == 300);
    assert(world.deposits().size() == 96 && world.deposits()[0].left == 15000);
    // T093: 216x216, bases three times farther apart, everything mirrored
    // through the map centre (54,0).
    assert(nav::east - nav::west == 21600 && 2*nav::limit == 21600);
    for (const auto& mine : world.deposits()) {
        assert(nav::inside(mine.location));
        nav::Point twin{2*nav::center_x - mine.location.x, -mine.location.z};
        assert(std::any_of(world.deposits().begin(),world.deposits().end(),[&](const Deposit& other) {
            return other.location == twin && other.kind == mine.kind && other.level == mine.level;
        }));
    }
    assert(world.temple_sites().size() == 4);
    for (auto site : world.temple_sites()) assert(nav::inside(site));
    for (const auto& mine : world.deposits()) assert(mine.left == (mine.level == 1 ? 3000 : mine.level == 2 ? 8000 : 15000));
    world.step();
    const auto& initial = world.snapshot();
    assert(initial[2].x100>=2600 && !world.can_build(1,"barracks",3200,1000));
    auto clear_sky = load_scene(json,false);
    clear_sky.step();
    clear_sky.credit("gold",20);
    clear_sky.credit("stone",70);
    assert(clear_sky.can_build(1,"barracks",3200,1000));
    assert(world.can_build(1,"barracks",-200,-200));
    // T102: no Palace at the start. Four units and the four temples.
    assert(initial.size()==8 && world.level(1)==0 && world.level(2)==0);
    assert(std::none_of(initial.begin(),initial.end(),[](const Entity& e) { return e.type=="palace"; }));
    // T094: one neutral temple of each kind, standing on the temple sites.
    std::set<std::string> kinds;
    for (size_t i=4; i<8; ++i) {
        assert(temple(initial[i].type) && initial[i].stats.team == 0 && world.sites().contains(initial[i].id));
        const nav::Point at{int(initial[i].x100),int(initial[i].z100)};
        assert(std::count(world.temple_sites().begin(),world.temple_sites().end(),at) == 1);
        kinds.insert(initial[i].type);
    }
    assert(kinds.size() == 4);
    assert(initial[2].x100 - initial[1].x100 >= 10800);
    assert(initial[1].stats.team==1 && initial[2].stats.team==2);
    assert(initial[1].stats.role==Role::Hero && initial[2].stats.role==Role::Hero);
    // The Hero founds the base: a Palace for 100 gold and 100 stone trains Peasants.
    {
        auto founding = world;
        assert(founding.build(2,"palace",-200,-200));
        int palace = 0;
        for (const auto& e : founding.snapshot()) if (e.type == "palace") palace = e.id;
        for (int i=0; i<400 && founding.sites().at(palace).construction; ++i) founding.step();
        assert(!founding.sites().at(palace).construction && founding.level(1) == 1);
        assert(founding.balance("gold") == 200 && founding.balance("stone") == 200);
        assert(founding.recruit(palace,Role::Peasant) && !founding.recruit(palace,Role::Pikeman));
    }
    // One of each mine by both camps, all neutral. The others wait to be found.
    for (size_t i=0;i<world.deposits().size();++i) {
        const auto& mine = world.deposits()[i];
        assert(mine.team==0 && mine.level>=1 && mine.level<=3);
        assert(world.sight(i<4 ? 1 : 2,mine.location) == (i<8 ? Sight::Visible : Sight::Unseen));
        assert(world.sight(i<4 ? 2 : 1,mine.location) == Sight::Unseen);
        if (i<8) assert(mine.level==3);
    }
    // One conversion takes the whole base. The Hero's radius reaches the
    // farthest start mine with less than a unit to spare.
    int64_t farthest = 0;
    for (int i=0; i<4; ++i)
        farthest = std::max(farthest,nav::distance2(world.deposits()[i].location,at(initial[1])));
    const int radius = world.conversion_radius(2);
    assert(nav::square(radius) >= farthest && nav::square(radius-100) < farthest);
    auto opening = world;
    assert(opening.convert(2));
    for (int i=0;i<200;++i) opening.step();
    for (int i=0;i<4;++i) assert(opening.deposits()[i].team==1);
    json.replace(json.find("-3"), 2, "-2");
    world = load_scene(json);
    world.step();
    assert(world.snapshot()[0].x100 == -200);

    auto reject = [&](std::string bad, std::string reason) {
        auto before = world.snapshot();
        try {
            world = load_scene(bad);
            assert(false && "invalid scenario accepted");
        } catch (const std::invalid_argument& e) {
            assert(std::string(e.what()).find(reason) != std::string::npos);
            assert(world.snapshot() == before);
        }
    };
    reject(std::string(json).replace(json.find("\"id\": 4"), 7, "\"id\": 1"), "duplicate");
    reject(json + "extra", "JSON");
    reject("{", "JSON");
    reject(std::string(json).replace(json.find("-2"), 2, "2.5"), "x");
    reject("{}", "version");
    reject(R"({"version":1,"entities":[],"resources":{"gold":-1}})","gold");
    for (std::string wrong : {"\"level\":0","\"level\":4","\"level\":1.5","\"team\":3"})
        reject(R"({"version":1,"entities":[],"deposits":[{"kind":"gold","x":0,"z":0,"amount":5,)"+wrong+"}]}","Invalid deposit");
    reject(R"({"version":1,"entities":[{"id":1,"type":"unit","x":0,"z":0,"tick":1,"range100":110}]})","range100");
    reject(R"({"version":1,"entities":[{"id":1,"type":"unit","x":0,"z":0,"tick":1,"hp":0}]})","hp");

    auto lord = load_scene(R"({"version":1,"entities":[{"id":1,"type":"unit","x":0,"z":0,"tick":1,"name":"Knight Lord"}]})");
    lord.step();
    assert(lord.snapshot().front().hp==220);

    auto forest = load_scene(R"({"version":1,"trees100":[[0,0]],"entities":[
        {"id":1,"type":"unit","x":-3,"z":0,"tick":1}]})");
    forest.step();
    assert(forest.move_to(1,300,0));
    for (int i=0; i<100; ++i) {
        forest.step();
        // The tree fills the cell x and z from 0 to 2 (T106).
        auto& unit = forest.snapshot().front();
        const int64_t dx = std::max<int64_t>(0,std::abs(unit.x100-100)-100), dz = std::max<int64_t>(0,std::abs(unit.z100-100)-100);
        assert(dx*dx + dz*dz >= 55*55);
    }
    assert(forest.snapshot().front().x100 == 300);
    reject(R"({"version":1,"trees100":[[1]],"entities":[]})", "tree");

    auto misty = load_scene(R"({"version":1,"fog":true,"entities":[]})");
    assert(misty.sight(1,{0,0}) == Sight::Unseen);
    assert(load_scene(R"({"version":1,"fog":false,"entities":[]})").sight(1,{0,0}) == Sight::Visible);
    reject(R"({"version":1,"fog":1,"entities":[]})", "fog");
    assert(load_scene(data.str()).sight(1,{0,0}) == Sight::Unseen);

    // Repeated group orders across the actual groves, including blocked clicks.
    auto demo = load_scene(data.str(),false); // Isolate navigation from combat.
    demo.step();
    for (int i=0; i<100; ++i) {
        int x = (i*947)%3300-1650, z = (i*523)%3300-1650;
        assert(demo.move_group({1,2},x,z));
        for (int tick=0; tick<600; ++tick) { // Peasants walk up to 46 units
            demo.step();
            auto& a = demo.snapshot()[0];
            auto& b = demo.snapshot()[1];
            assert(nav::square(a.x100-b.x100)+nav::square(a.z100-b.z100) >= 110*110);
        }
        auto& a = demo.snapshot()[0];
        auto& b = demo.snapshot()[1];
        assert(nav::square(a.x100-b.x100)+nav::square(a.z100-b.z100) == 150*150);
        assert(std::abs(a.x100+b.x100-2*x) <= 800 && std::abs(a.z100+b.z100-2*z) <= 800);
    }
}
