#include "world.hpp"
#include <cassert>
#include <set>
#include <vector>

static void run(World& w, int ticks) {
    while (ticks-- > 0) w.step();
}

static int newest(const World& w) {
    int id = 0;
    for (const auto& e : w.snapshot()) id = std::max(id,e.id);
    return id;
}

static const Entity& look(const World& w, int id) {
    for (const auto& e : w.snapshot()) if (e.id == id) return e;
    std::abort();
}

static void fund(World& w, int amount = 100000, int team = 1) {
    for (auto kind : {"gold","metal","crystal","stone"}) w.credit(kind,amount,team);
}

// Palace 1, Peasant 2 and deep pockets.
static World base() {
    World w;
    w.schedule(1,{1,"palace",0,0});
    w.schedule(1,{2,"unit",0,5,human_stats(Role::Peasant)});
    w.step();
    fund(w);
    return w;
}

static int raise(World& w, const std::string& kind, int x, int z) {
    assert(w.build(2,kind,x,z));
    int id = newest(w);
    for (int i=0; i<600 && w.sites().at(id).construction; ++i) w.step();
    assert(!w.sites().at(id).construction);
    return id;
}

static void grow(World& w, int level) {
    while (w.level(1) < level) {
        if (!w.sites().at(1).upgrading) assert(w.upgrade(1));
        w.step();
    }
}

static void prices() {
    struct Row { const char* kind; int palace, gold, stone, hits; };
    for (auto [kind,palace,gold,stone,hits] : {
            Row{"palace",1,100,100,500}, {"barracks",1,100,100,600}, {"smithy",1,100,100,500}, {"stables",2,150,150,600},
            {"archery range",2,100,0,400}, {"market",2,200,50,450}, {"cathedral",3,200,200,600},
            {"library",4,100,200,650}, {"tower",1,350,250,300}}) {
        auto w = base();
        if (palace > 1) {
            grow(w,palace-1);
            assert(!w.can_build(2,kind,700,0));
            grow(w,palace);
        }
        auto g = w.balance("gold"), s = w.balance("stone");
        assert(w.can_build(2,kind,700,0) && w.build(2,kind,700,0));
        assert(g-w.balance("gold")==gold && s-w.balance("stone")==stone);
        assert(look(w,newest(w)).hp==hits);
    }
    auto w = base();
    for (auto kind : {"shrine","unit","",
                      "celestial temple"}) assert(!w.can_build(2,kind,700,0));
}

static void palace() {
    auto w = base();
    struct Row { int gold, metal, crystal, stone, hits, ticks; };
    for (auto [gold,metal,crystal,stone,hits,ticks] : {
            Row{300,0,0,100,600,160}, {500,0,0,100,700,160}, {1000,0,0,200,800,160}, {1000,500,500,500,900,320}}) {
        auto g = w.balance("gold"), m = w.balance("metal"), c = w.balance("crystal"), s = w.balance("stone");
        assert(w.upgrade(1));
        assert(g-w.balance("gold")==gold && m-w.balance("metal")==metal);
        assert(c-w.balance("crystal")==crystal && s-w.balance("stone")==stone);
        assert(!w.upgrade(1) && !w.recruit(1,Role::Peasant));
        run(w,ticks-1);
        assert(w.sites().at(1).upgrading==1);
        w.step();
        assert(!w.sites().at(1).upgrading && look(w,1).hp==hits && look(w,1).stats.max_hp==hits);
    }
    assert(w.level(1)==5 && !w.upgrade(1));
}

static void army() {
    auto w = base();
    const int barracks = raise(w,"barracks",700,0);
    const int smithy = raise(w,"smithy",-700,0);
    auto refuses = [&](int site, Role role) { return !w.recruit(site,role); };
    // Every building trains its own units only.
    assert(refuses(smithy,Role::Pikeman) && refuses(1,Role::Pikeman) && refuses(barracks,Role::Peasant));
    assert(refuses(barracks,Role::Knight) && refuses(99,Role::Pikeman));

    auto trains = [&](int site, Role role, int gold, int metal, int crystal, int stone, int ticks) {
        auto g = w.balance("gold"), m = w.balance("metal"), c = w.balance("crystal"), s = w.balance("stone");
        assert(w.recruit(site,role));
        assert(g-w.balance("gold")==gold && m-w.balance("metal")==metal);
        assert(c-w.balance("crystal")==crystal && s-w.balance("stone")==stone);
        run(w,ticks-1);
        assert(w.sites().at(site).queued()==1);
        w.step();
        assert(!w.sites().at(site).queued());
        auto unit = look(w,newest(w));
        assert(unit.stats.role==role && w.move_to(unit.id,-2500+200*(unit.id%8),-2500+200*(unit.id/8)));
        run(w,400);
        return look(w,newest(w)).stats;
    };
    assert(trains(1,Role::Peasant,20,0,0,0,66).max_hp==10);
    auto pike = trains(barracks,Role::Pikeman,0,40,0,0,53);
    assert(pike.max_hp==40 && pike.combat==7 && pike.damage==10 && pike.type==DamageType::Piercing);

    assert(refuses(barracks,Role::Squire) && w.missing(Role::Squire)=="Archery Range");
    grow(w,2);
    raise(w,"archery range",700,700);
    assert(w.missing(Role::Squire).empty());
    auto squire = trains(barracks,Role::Squire,60,0,0,0,66);
    assert(squire.missile && squire.max_hp==30 && squire.range100==450);

    const int stables = raise(w,"stables",0,700);
    assert(trains(stables,Role::Mercenary,100,0,0,0,106).max_hp==120);
    assert(refuses(stables,Role::Knight) && w.missing(Role::Knight)=="Cathedral");
    grow(w,3);
    const int cathedral = raise(w,"cathedral",-700,700);
    assert(trains(stables,Role::Knight,150,150,0,0,293).max_hp==150);
    assert(refuses(stables,Role::KnightLord) && refuses(smithy,Role::Catapult));
    assert(w.missing(Role::Catapult)=="Library");
    grow(w,4);
    const int library = raise(w,"library",-700,-700);
    assert(trains(stables,Role::KnightLord,300,300,0,0,533).max_hp==220);
    auto catapult = trains(smithy,Role::Catapult,120,0,0,60,120);
    assert(catapult.range100==1050 && catapult.damage==60 && catapult.type==DamageType::Crushing);
    auto white = trains(library,Role::WhiteMage,0,0,200,0,320);
    assert(white.max_hp==100 && white.damage==25);
    assert(refuses(library,Role::BlackMage) && w.missing(Role::RedMage)=="Palace Lv 5");
    grow(w,5);
    assert(trains(library,Role::BlackMage,200,0,200,0,320).max_hp==120);
    assert(trains(library,Role::RedMage,100,0,100,0,320).fire==5);
    // One Titan at a time, counting the one in training.
    assert(w.recruit(cathedral,Role::Sirian) && refuses(cathedral,Role::Sirian));
    assert(w.missing(Role::Sirian)=="Only one Sirian");
    run(w,1600);
    auto titan = look(w,newest(w));
    assert(titan.stats.role==Role::Sirian && titan.hp==850 && refuses(cathedral,Role::Sirian));
}

static void queue() {
    auto w = base();
    const int barracks = raise(w,"barracks",700,0);
    for (int i=0; i<5; ++i) assert(w.recruit(barracks,Role::Pikeman));
    run(w,53*5);
    assert(!w.sites().at(barracks).queued());
    World poor;
    poor.schedule(1,{1,"palace",0,0});
    poor.step();
    poor.credit("gold",19);
    assert(!poor.recruit(1,Role::Peasant));
    poor.credit("gold",1);
    assert(poor.recruit(1,Role::Peasant) && !poor.recruit(1,Role::Peasant) && poor.balance("gold")==0);
}

// The units a building turns out, in order, over some ticks.
static std::vector<Role> output(World& w, int ticks) {
    std::vector<Role> roles;
    int last = newest(w);
    while (ticks-- > 0) {
        w.step();
        for (const auto& e : w.snapshot())
            if (e.id > last && e.type == "unit") roles.push_back(e.stats.role);
        last = std::max(last,newest(w));
    }
    return roles;
}

// T113: no five-unit cap, only the technical limit World::max_queue.
static void long_queue() {
    auto w = base();
    const int barracks = raise(w,"barracks",700,0);
    assert(w.rally(barracks,700,2500));
    const int metal = w.balance("metal");
    for (int i=0; i<12; ++i) assert(w.recruit(barracks,Role::Pikeman));
    assert(w.sites().at(barracks).queued()==12 && metal-w.balance("metal")==12*40);
    assert(output(w,53*12+40)==std::vector<Role>(12,Role::Pikeman));
    for (int i=0; i<World::max_queue; ++i) assert(w.recruit(barracks,Role::Pikeman));
    assert(!w.recruit(barracks,Role::Pikeman) && w.sites().at(barracks).queued()==World::max_queue);
    // Taking a unit out of the queue gives its price back.
    const int before = w.balance("metal");
    assert(w.unqueue(barracks,5) && w.balance("metal")==before+40);
    assert(w.sites().at(barracks).queued()==World::max_queue-1);
    assert(!w.unqueue(barracks,World::max_queue) && !w.unqueue(barracks,0,2) && !w.unqueue(1,0));
    // Taking out the one in training starts the next from scratch.
    run(w,10);
    assert(w.unqueue(barracks,0) && w.sites().at(barracks).remaining==53);
}

// T113: White, Red and Black on repeat come out W, R, B, W, R, B; a unit
// queued by hand goes first; repeat off stops after the unit under way.
static void repeat_cycle() {
    auto w = base();
    grow(w,5);
    const int library = raise(w,"library",700,0);
    assert(w.rally(library,700,2500));
    const Role W = Role::WhiteMage, R = Role::RedMage, B = Role::BlackMage;
    assert(w.toggle_repeat(library,W) && w.toggle_repeat(library,R) && w.toggle_repeat(library,B));
    assert(w.repeating(library)==(std::vector<Role>{W,R,B}));
    assert(!w.toggle_repeat(library,Role::Pikeman) && !w.toggle_repeat(library,W,2));
    const int crystal = w.balance("crystal");
    // Paid as each one starts: the first is under way at once.
    w.step();
    assert(w.sites().at(library).queued()==1 && crystal-w.balance("crystal")==200);
    assert(output(w,6*320+30)==(std::vector<Role>{W,R,B,W,R,B}));
    // A Black Mage queued by hand comes after the White one under way and
    // before the cycle goes on with Red.
    assert(w.recruit(library,B));
    assert(output(w,2*320+20)==(std::vector<Role>{W,B}));
    // Repeat off for all three: the Red Mage under way is the last.
    assert(w.toggle_repeat(library,R) && w.toggle_repeat(library,W) && w.toggle_repeat(library,B));
    assert(w.repeating(library).empty() && w.sites().at(library).queued()==1);
    assert(output(w,3*320)==std::vector<Role>{R});
    assert(!w.sites().at(library).queued());
    // Types marked while the first is under way follow it.
    assert(w.toggle_repeat(library,W));
    w.step();
    assert(w.toggle_repeat(library,R) && w.toggle_repeat(library,B));
    assert(output(w,3*320)==(std::vector<Role>{W,R,B}));
    // Short of crystal, the cycle waits for it and keeps its order.
    World poor = base();
    grow(poor,5);
    const int books = raise(poor,"library",700,0);
    assert(poor.rally(books,700,2500));
    for (auto kind : {"gold","crystal"}) poor.credit(kind,-poor.balance(kind));
    assert(poor.toggle_repeat(books,B) && poor.toggle_repeat(books,W));
    run(poor,50);
    assert(!poor.sites().at(books).queued());
    poor.credit("crystal",200);
    assert(output(poor,400).empty() && !poor.sites().at(books).queued()); // Black needs gold too
    poor.credit("gold",200);
    assert(output(poor,340)==std::vector<Role>{B});
    assert(poor.balance("gold")==0 && poor.balance("crystal")==0);
    poor.credit("crystal",200);
    assert(output(poor,340)==std::vector<Role>{W});
}

// Losing the Cathedral closes the Knight again.
static void lost_requirement() {
    auto w = base();
    grow(w,3);
    const int stables = raise(w,"stables",700,0);
    const int cathedral = raise(w,"cathedral",-700,0);
    assert(w.missing(Role::Knight).empty());
    w.schedule(w.tick()+1,{900,"unit",-10,0,{2,100,5000,20,210}});
    w.step();
    assert(w.attack(900,cathedral));
    run(w,5);
    assert(w.missing(Role::Knight)=="Cathedral" && !w.recruit(stables,Role::Knight));
}

static void special_attacks() {
    const auto pike = human_stats(Role::Pikeman), squire = human_stats(Role::Squire);
    const auto titan = human_stats(Role::Sirian), knight = human_stats(Role::Knight);
    // Roll 20 is a plain good hit: 10 * 3, against piercing armor 3.
    assert(strike_damage(pike,knight,20)==24 && strike_damage(pike,human_stats(Role::Mercenary),20)==30);
    assert(strike_damage(pike,squire,20)==12);
    // The Titan ignores armor.
    assert(strike_damage(titan,knight,60)==140);
    assert(cavalry(Role::KnightLord) && !cavalry(Role::Pikeman) && !cavalry(Role::Sirian));

    // A Catapult stone also hurts the enemies next to its target.
    World w;
    w.schedule(1,{1,"unit",0,0,human_stats(Role::Catapult)});
    for (int i=0; i<3; ++i) w.schedule(1,{10+i,"unit",9,i ? (i==1 ? 1 : 4) : 0,{2,1000,1,20,210}});
    w.schedule(1,{20,"unit",9,-1});
    w.step();
    assert(w.attack(1,10));
    run(w,200);
    assert(look(w,10).hp<1000 && look(w,11).hp==look(w,10).hp);
    assert(look(w,12).hp==1000 && look(w,20).hp==100);
}

static void garrison_sizes() {
    auto w = base();
    const int tower = raise(w,"tower",700,0);
    w.schedule(w.tick()+1,{500,"unit",10,5,human_stats(Role::Catapult)});
    w.schedule(w.tick()+1,{501,"unit",12,5,human_stats(Role::Sirian)});
    w.schedule(w.tick()+1,{502,"unit",8,5,human_stats(Role::Squire)});
    w.schedule(w.tick()+1,{503,"unit",6,5,human_stats(Role::Pikeman)});
    w.step();
    assert(!w.garrison({500},tower) && !w.garrison({501},tower) && w.garrison({502,503},tower));
    run(w,100);
    assert(w.tower(tower)==(Tower{16,35,975,2,DamageType::Piercing}));
}

// Red climbs the same tree with one worker and mixes its troops.
static void red() {
    World w;
    w.start_match(100000);
    w.schedule(1,{1,"unit",-30,-30});
    w.schedule(1,{2,"unit",12,0,{2,10,5,20,210,Role::Peasant}});
    w.schedule(1,{3,"palace",16,0,{2}});
    int x = 8;
    for (auto kind : {"gold","stone","metal","crystal"}) {
        w.add_deposit(kind,{100*x,-900},100000,3,2);
        x += 3;
    }
    std::set<std::string> kinds;
    std::set<Role> roles;
    for (int i=0; i<30000; ++i) {
        w.step();
        if (i%100) continue;
        for (const auto& e : w.snapshot()) {
            if (e.stats.team!=2) continue;
            if (e.type=="unit") roles.insert(e.stats.role);
            else if (w.sites().contains(e.id)) kinds.insert(e.type);
        }
    }
    for (auto kind : {"barracks","archery range","stables","cathedral","library","tower"}) assert(kinds.contains(kind));
    assert(w.level(2)==5 && roles.size()>=6);
}

int main() {
    prices();
    palace();
    army();
    queue();
    long_queue();
    repeat_cycle();
    lost_requirement();
    special_attacks();
    garrison_sizes();
    red();
}
