#include <chrono>
#include "world.hpp"
#include <cassert>
#include <iostream>

static void clearance(const World& w) {
    for(const auto& a:w.snapshot()) for(const auto& b:w.snapshot())
        if(a.id<b.id) assert(nav::square(a.x100-b.x100)+nav::square(a.z100-b.z100)>=110*110);
}

// A unit's body overlaps the cell of a tree at the given center (T106).
static bool on_tree(int64_t x, int64_t z, nav::Point tree) {
    int64_t dx = std::max<int64_t>(0,std::abs(x-tree.x)-100), dz = std::max<int64_t>(0,std::abs(z-tree.z)-100);
    return dx*dx + dz*dz < 55*55;
}

// A wall of tree cells along x in [0,200], open on the cells listed by center z.
static std::vector<nav::Point> tree_wall(std::vector<int> open, int reach=3600) {
    std::vector<nav::Point> trees;
    for (int z=-reach+100; z<reach; z+=200)
        if (std::find(open.begin(),open.end(),z) == open.end()) trees.push_back({100,z});
    return trees;
}

static void march(bool choke) {
    World w;
    std::vector<int> ids;
    for(int i=0;i<100;++i) {
        ids.push_back(i+1);
        w.schedule(1,{i+1,"unit",-28+2*(i/10),-9+2*(i%10)});
    }
    // Two free cells, z from -2 to 2.
    auto trees = choke ? tree_wall({-100,100}) : std::vector<nav::Point>{};
    for(auto tree:trees) w.add_tree(tree);
    w.step();
    assert(w.move_group(ids,1900,0));
    int arrived=0;
    for(int tick=1;tick<=4200;++tick) {
        w.step();
        clearance(w);
        arrived=0;
        for(auto& e:w.snapshot()) {
            for(auto tree:trees) assert(!on_tree(e.x100,e.z100,tree));
            if(std::abs(e.x100-1900)<=1080 && std::abs(e.z100)<=1080 && std::abs(e.x100-1900)%240==120 && std::abs(e.z100)%240==120) ++arrived;
        }
        if(arrived==100) {
            std::cerr<<(choke?"Gate":"Field")<<" arrived at tick "<<tick<<"\n";
            return;
        }
    }
    std::cerr<<arrived<<" arrived\n";
    assert(arrived==100);
}

static void battle(bool gate=false) {
    World w;
    w.start_match(2);
    if(gate) for(int z=300;z<=3600;z+=200) for(int side:{-1,1}) w.add_tree({0,side*z});
    for(int i=0;i<50;++i) {
        auto stats = human_stats(Role::Knight);
        int x=3+2*(i/10), z=-9+2*(i%10);
        w.schedule(1,{i+1,"unit",-x,z,stats});
        stats.team=2;
        w.schedule(1,{i+51,"unit",x,z,stats});
    }
    w.step();
    for(int id=1;id<=50;++id) assert(w.stance(id,true));
    using Clock = std::chrono::steady_clock;
    auto peak=Clock::duration::zero();
    for(int i=0;i<(gate?8000:3600) && w.outcome()=="playing";++i) {
        auto start=Clock::now();
        w.step();
        peak=std::max(peak,Clock::now()-start);
        clearance(w);
    }
    std::cerr<<(gate ? "Gate battle " : "Field battle ")<<w.outcome()<<" at "<<w.tick()<<", "<<w.snapshot().size()<<" survivors\n";
    assert(w.outcome()!="playing");
    std::cerr<<"Peak tick "<<std::chrono::duration<double,std::milli>(peak).count()<<" ms\n";
}
static void column() {
    World w;
    std::vector<int> ids;
    for (int i=0;i<100;++i) {
        ids.push_back(i+1);
        w.schedule(1,{i+1,"unit",-28+2*(i/10),-9+2*(i%10)});
    }
    w.step();
    assert(w.move_group(ids,1500,0,true));
    for(int i=0;i<1000;++i) { w.step(); clearance(w); }
    int64_t width=0,length=0;
    for(auto& e:w.snapshot()) {
        width=std::max(width,std::abs(e.z100));
        length=std::max(length,std::abs(e.x100-1500));
    }
    assert(length>width && length<=2000);
}

static void stationary_opponents() {
    World w;
    std::vector<int> ids;
    for(int z=300;z<=3600;z+=200) for(int side:{-1,1}) w.add_tree({0,side*z});
    for(int i=0;i<12;++i) {
        ids.push_back(i+1);
        w.schedule(1,{i+1,"unit",-12,-11+2*i});
        w.schedule(1,{i+21,"unit",12,-11+2*i,{2}});
    }
    w.step();
    assert(w.move_group(ids,2600,0));
    w.step();
    for(auto& unit:w.snapshot()) if(unit.stats.team==1) assert(unit.x100>-1200);
}

static void late_order() {
    World w;
    std::vector<int> east,west;
    for(int z=300;z<=3600;z+=200) for(int side:{-1,1}) w.add_tree({0,side*z});
    for(int i=0;i<12;++i) {
        east.push_back(i+1); west.push_back(i+21);
        w.schedule(1,{i+1,"unit",-12,-11+2*i});
        w.schedule(1,{i+21,"unit",12,-11+2*i,{2}});
    }
    w.step();
    assert(w.move_group(east,2600,0));
    for(int i=0;i<110;++i) w.step();
    auto before=w.snapshot();
    assert(std::any_of(before.begin(),before.end(),[](auto& e){return e.stats.team==1 && e.x100>0;}));
    assert(w.move_group(west,-2600,0));
    for(int i=0;i<60;++i) w.step();
    for(size_t i=0;i<before.size();++i)
        if(before[i].stats.team==1 && before[i].x100>0) assert(w.snapshot()[i].x100>=before[i].x100);
}

// Two armies cross a gate of two free cells (two lanes), or of one (single file).
static void crossing(bool vertical,int delay=0,int gap=2,bool block_destination=false,Role role=Role::Knight) {
    World w;
    std::vector<int> groups[2];
    auto trees = gap==2 ? tree_wall({-100,100}) : tree_wall({-100});
    for(auto tree:trees) w.add_tree(vertical ? nav::Point{tree.z,tree.x} : tree);
    for(int i=0;i<50;++i) for(int side:{0,1}) {
        auto stats=human_stats(role);
        stats.team=side+1;
        int id=1+i+50*side;
        int x=(side?1:-1)*(10+2*(i/10)), z=-9+2*(i%10);
        groups[side].push_back(id);
        w.schedule(1,{id,"unit",vertical?z:x,vertical?x:z,stats});
    }
    w.step();
    for(int side:{0,1}) {
        if(side) for(int i=0;i<delay;++i) w.step();
        int dest=side?-2600:2600;
        assert(w.move_group(groups[side],vertical?0:dest,vertical?dest:0));
    }
    if(block_destination) w.add_tree({3200,-960});
    int arrived[2]{};
    for(int tick=1;tick<=4200;++tick) {
        w.step();
        clearance(w);
        arrived[0]=arrived[1]=0;
        int in_throat=0;
        for(auto& e:w.snapshot()) {
            auto x=vertical?e.z100:e.x100, z=vertical?e.x100:e.z100;
            for(auto tree:trees) assert(!on_tree(x,z,tree));
            // In the wall's column, one side at a time.
            if(gap==1 && x>=0 && x<=200) {
                assert(in_throat==0 || in_throat==e.stats.team);
                in_throat=e.stats.team;
            }
            int side=e.stats.team-1;
            auto offset=std::abs(x-(side?-2600:2600));
            if(offset<=600 && offset%240==120 && std::abs(z)<=960 && z%240==0) ++arrived[side];
        }
        if(block_destination ? arrived[1]==50 : arrived[0]+arrived[1]==100) {
            std::cerr<<"Crossing "<<(vertical?"vertical":"horizontal")<<" complete "<<tick<<" ticks\n";
            return;
        }
    }
    std::cerr<<"Arrived "<<arrived[0]<<" / "<<arrived[1]<<"\n";
    assert(false && "opposing armies stalled");
}
static void diagonal_crossing() {
    World w;
    std::vector<int> groups[2];
    auto rotate=[](int x,int z) { return nav::Point{(x-z)*707/1000,(x+z)*707/1000}; };
    // Tree cells along x = -z, touching by their corners, which no unit
    // passes. One cell is open: on the grid a 45-degree gate is single file.
    std::vector<nav::Point> trees;
    for(int k=0;k<=25;++k) trees.push_back({-100-200*k,100+200*k});
    for(int k=1;k<=25;++k) trees.push_back({100+200*k,-100-200*k});
    for(auto tree:trees) w.add_tree(tree);
    for(int i=0;i<50;++i) for(int side:{0,1}) {
        int id=1+i+50*side;
        Entity unit{id,"unit",0,0,{side+1}};
        auto p=rotate((side?1:-1)*(1000+200*(i/10)),-900+200*(i%10));
        unit.x100=p.x;
        unit.z100=p.z;
        groups[side].push_back(id);
        w.schedule(1,unit);
    }
    w.step();
    for(int side:{0,1}) {
        auto goal=rotate(side?-2600:2600,0);
        assert(w.move_group(groups[side],goal.x,goal.z));
    }
    for(int tick=1;tick<=2400;++tick) {
        w.step();
        clearance(w);
        bool arrived=true;
        for(const auto& unit:w.snapshot()) {
            for(auto tree:trees) assert(!on_tree(unit.x100,unit.z100,tree));
            auto goal=rotate(unit.stats.team==1?2600:-2600,0);
            arrived &= nav::square(unit.x100-goal.x)+nav::square(unit.z100-goal.z)<=1550*1550;
        }
        if(arrived) { std::cerr<<"Diagonal crossing complete "<<tick<<" ticks\n"; return; }
    }
    assert(false && "diagonal crossing stalled");
}

// A whole civilization selected at once still obeys a single order.
static void whole_army() {
    World w;
    std::vector<int> ids;
    for(int i=0;i<400;++i) {
        ids.push_back(i+1);
        w.schedule(1,{i+1,"unit",-34+2*(i/20),-20+2*(i%20)});
    }
    w.step();
    assert(w.move_group(ids,1500,0));
    for(int tick=0;tick<900;++tick) w.step();
    clearance(w);
    for(const auto& e:w.snapshot()) assert(w.waypoints(e.id).empty() && e.x100>-1200);
}

int main() { crossing(false,0,1,false,Role::Catapult); whole_army(); diagonal_crossing(); crossing(false,0,1); crossing(false,0,1,true); late_order(); stationary_opponents(); crossing(false); crossing(true); crossing(false,10); march(false); march(true); column(); battle(); battle(true); }
