#include "world.hpp"
#include <cassert>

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

static int spawn(World& w, Role role, int x = -900, int z = 900) {
    int id = newest(w)+1;
    w.schedule(w.tick()+1,{id,"unit",x,z,human_stats(role)});
    w.step();
    return id;
}

// Finish one research and return the ticks it took.
static int learn(World& w, int site, const std::string& code) {
    assert(w.study(site,code));
    int ticks = 0;
    while (!w.learned(1).contains(code)) {
        assert(ticks < 2000);
        w.step();
        ++ticks;
    }
    return ticks;
}

// Weaponsmith: priced from the reference, paid once, adds melee damage to
// units alive and to come. The second level needs the first.
static void melee_damage() {
    auto w = base();
    int smithy = raise(w,"smithy",700,0);
    int old = spawn(w,Role::Pikeman);
    int archer = spawn(w,Role::Squire,-900,700);
    const auto& type = *research_type("PWE0");
    assert(type.price.gold == 200 && type.price.metal == 200 && type.ticks == compressed(60));
    assert(!w.study(smithy,"PWE1"));
    auto gold = w.balance("gold"), metal = w.balance("metal");
    assert(w.study(smithy,"PWE0"));
    assert(gold-w.balance("gold") == 200 && metal-w.balance("metal") == 200);
    // The Smithy is busy: no second research, no training.
    assert(!w.study(smithy,"PAR0") && !w.recruit(smithy,Role::Catapult));
    int ticks = 0;
    while (!w.learned(1).contains("PWE0")) { w.step(); ++ticks; }
    assert(ticks >= compressed(60)-1 && ticks <= compressed(60)+1);
    assert(look(w,old).stats.damage == 15 && look(w,archer).stats.damage == 8);
    assert(!w.study(smithy,"PWE0"));
    int barracks = raise(w,"barracks",-700,0);
    int before = newest(w);
    assert(w.recruit(barracks,Role::Pikeman));
    while (newest(w) == before) w.step();
    assert(look(w,newest(w)).stats.damage == 15);
    learn(w,smithy,"PWE1");
    assert(look(w,old).stats.damage == 20);
    // A second Smithy cannot sell what the team already knows.
    int other = raise(w,"smithy",700,600);
    assert(!w.study(other,"PWE0") && !w.study(other,"PWE1"));
}

static void armor() {
    auto w = base();
    int smithy = raise(w,"smithy",700,0);
    int pikeman = spawn(w,Role::Pikeman);
    learn(w,smithy,"PAR0");
    const auto& s = look(w,pikeman).stats;
    assert(s.piercing == 3 && s.slashing == 3 && s.crushing == 3 && s.fire == 3 && s.magic == 2);
    learn(w,smithy,"PAR1");
    assert(look(w,pikeman).stats.piercing == 4);
}

// Palace Guard, then Royal Guard at Palace 3: +4, then +9 in all.
static void pikemen_combat() {
    auto w = base();
    int pikeman = spawn(w,Role::Pikeman);
    learn(w,1,"PPGU");
    assert(look(w,pikeman).stats.combat == 11);
    assert(!w.study(1,"PRGU"));
    grow(w,3);
    learn(w,1,"PRGU");
    assert(look(w,pikeman).stats.combat == 16);
}

static void arrows() {
    auto w = base();
    grow(w,2);
    int range = raise(w,"archery range",700,0);
    int squire = spawn(w,Role::Squire);
    learn(w,range,"PFLE");
    learn(w,range,"PBOW");
    learn(w,range,"PFLA");
    const auto& s = look(w,squire).stats;
    assert(s.damage == 13 && s.range100 == 600 && s.type == DamageType::Fire);
}

static void cavalry_and_knights() {
    auto w = base();
    grow(w,3);
    int stables = raise(w,"stables",700,0);
    int cathedral = raise(w,"cathedral",700,700);
    int mercenary = spawn(w,Role::Mercenary);
    int knight = spawn(w,Role::Knight,-700,900);
    learn(w,stables,"PWAR");
    assert(look(w,mercenary).stats.combat == 11 && look(w,knight).stats.combat == 13);
    learn(w,cathedral,"PKNI");
    assert(look(w,knight).stats.combat == 15 && look(w,knight).stats.speed == 17);
    assert(look(w,mercenary).stats.speed == 18);
    learn(w,cathedral,"PPAL");
    assert(look(w,knight).stats.damage == 60 && look(w,mercenary).stats.damage == 20);
    // What the prototype cannot show stays out.
    for (auto code : {"PROD","PGRA","PHOL","PLI0","PSPR","PARR"}) assert(!research_type(code));
}

// Income I adds 0.5 per second to each mine the team holds.
static void income() {
    auto w = base();
    grow(w,2);
    int market = raise(w,"market",700,0);
    w.add_deposit("gold",{-1500,0},100000,1,1);
    // Below the stock cap, so that the mine pays.
    auto earned = [&] {
        w.credit("gold",-int(w.balance("gold")));
        run(w,400);
        return w.balance("gold");
    };
    assert(earned() == 10);
    w.credit("gold",100000);
    learn(w,market,"PIB0");
    assert(earned() == 20);
    w.credit("gold",100000);
    learn(w,market,"PIB1");
    assert(earned() == 30);
}

static void trade() {
    auto w = base();
    grow(w,2);
    int market = raise(w,"market",700,0);
    assert(trade_percent == 50);
    assert(!w.trade("gold","metal",100));
    learn(w,market,"PTRA");
    w.credit("metal",-int(w.balance("metal")));
    w.credit("crystal",-int(w.balance("crystal")));
    auto gold = w.balance("gold"), metal = w.balance("metal");
    assert(w.trade("gold","metal",100));
    assert(gold-w.balance("gold") == 100 && w.balance("metal")-metal == 50);
    assert(w.trade("stone","crystal",75) && w.balance("crystal") == 37);
    // What is bought still respects the stock cap of 1500 at Palace 2.
    w.credit("crystal",1443);
    assert(w.trade("stone","crystal",100) && w.balance("crystal") == 1500);
    assert(!w.trade("gold","gold",100) && !w.trade("gold","wood",100) && !w.trade("gold","metal",0));
    // Nothing is sold that the team does not have.
    assert(!w.trade("metal","gold",1000000));
}

static void holy_relic() {
    auto w = base();
    grow(w,3);
    int cathedral = raise(w,"cathedral",700,0);
    learn(w,cathedral,"PHOC");
    w.add_deposit("gold",{0,-600},1000,1,0);
    assert(w.convert(1));
    int ticks = 0;
    while (w.converting(1)) { w.step(); ++ticks; }
    assert(ticks <= 300);
}

static void lost_building() {
    auto w = base();
    int smithy = raise(w,"smithy",700,0);
    assert(w.study(smithy,"PWE0"));
    run(w,20);
    w.schedule(w.tick()+1,{900,"unit",7,-2,{2,100,5000,20,210}});
    w.step();
    assert(w.attack(900,smithy));
    run(w,400);
    assert(!w.sites().contains(smithy));
    assert(!w.learned(1).contains("PWE0"));
}

// Red studies too once its base is complete.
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
    for (int i=0; i<40000 && w.learned(2).size() < 3; ++i) w.step();
    assert(w.learned(2).size() >= 3);
}

int main() {
    melee_damage();
    armor();
    pikemen_combat();
    arrows();
    cavalry_and_knights();
    income();
    trade();
    holy_relic();
    lost_building();
    red();
}
