#include "world.hpp"
#include <cassert>
#include <iostream>

static void clearance(const World& w) {
    for(const auto& a:w.snapshot()) for(const auto& b:w.snapshot())
        if(a.id<b.id) assert(nav::square(a.x100-b.x100)+nav::square(a.z100-b.z100)>=110*110);
}

static void march(bool choke) {
    World w;
    std::vector<int> ids;
    for(int i=0;i<100;++i) {
        ids.push_back(i+1);
        w.schedule(1,{i+1,"unit",-28+2*(i/10),-9+2*(i%10)});
    }
    if(choke) for(int z=300;z<=3600;z+=200)
        for(int side:{-1,1}) w.add_tree({0,side*z});
    w.step();
    assert(w.move_group(ids,1900,0));
    int arrived=0;
    for(int tick=1;tick<=1800;++tick) {
        w.step();
        clearance(w);
        arrived=0;
        for(auto& e:w.snapshot()) {
            if(choke && std::abs(e.x100)<147)
                for(int z=300;z<=3600;z+=200)
                    assert(nav::square(e.x100)+nav::square(std::abs(e.z100)-z)>=147*147);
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

int main() { march(false); march(true); }
