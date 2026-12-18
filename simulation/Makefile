CXXFLAGS = -std=c++20 -Wall -Wextra -Werror
.PHONY: test
test: crowd core fixture navigation combat economy match humans vision waypoints queue towers base mines eyrie research abilities conversion temples spells start balance daynight grid elevation gates

core:
	mkdir -p build
	$(CXX) $(CXXFLAGS) test.cpp -o build/test
	./build/test

.PHONY: core fixture
fixture:
	mkdir -p build
	$(CXX) $(CXXFLAGS) fixture_test.cpp -ljsoncpp -o build/fixture_test
	./build/fixture_test

.PHONY: navigation
navigation:
	mkdir -p build
	$(CXX) $(CXXFLAGS) navigation_test.cpp -o build/navigation_test
	./build/navigation_test

.PHONY: combat
combat:
	mkdir -p build
	$(CXX) $(CXXFLAGS) combat_test.cpp -o build/combat_test
	./build/combat_test

.PHONY: economy
economy:
	mkdir -p build
	$(CXX) $(CXXFLAGS) economy_test.cpp -o build/economy_test
	./build/economy_test

.PHONY: match
match:
	mkdir -p build
	$(CXX) $(CXXFLAGS) match_test.cpp -o build/match_test
	./build/match_test

.PHONY: humans
humans:
	mkdir -p build
	$(CXX) $(CXXFLAGS) human_test.cpp -o build/human_test
	./build/human_test

.PHONY: crowd
crowd:
	mkdir -p build
	$(CXX) $(CXXFLAGS) -O2 crowd_test.cpp -o build/crowd_test
	./build/crowd_test

.PHONY: vision
vision:
	mkdir -p build
	$(CXX) $(CXXFLAGS) vision_test.cpp -o build/vision_test
	./build/vision_test

.PHONY: waypoints
waypoints:
	mkdir -p build
	$(CXX) $(CXXFLAGS) waypoint_test.cpp -o build/waypoint_test
	./build/waypoint_test

.PHONY: queue
queue:
	mkdir -p build
	$(CXX) $(CXXFLAGS) queue_test.cpp -o build/queue_test
	./build/queue_test

.PHONY: towers
towers:
	mkdir -p build
	$(CXX) $(CXXFLAGS) tower_test.cpp -o build/tower_test
	./build/tower_test

.PHONY: base
base:
	mkdir -p build
	$(CXX) $(CXXFLAGS) -O2 human_base_test.cpp -o build/human_base_test
	./build/human_base_test

.PHONY: mines
mines:
	mkdir -p build
	$(CXX) $(CXXFLAGS) mine_test.cpp -o build/mine_test
	./build/mine_test

.PHONY: eyrie
eyrie:
	mkdir -p build
	$(CXX) $(CXXFLAGS) -O2 eyrie_test.cpp -o build/eyrie_test
	./build/eyrie_test

.PHONY: research
research:
	mkdir -p build
	$(CXX) $(CXXFLAGS) research_test.cpp -o build/research_test
	./build/research_test

.PHONY: abilities
abilities:
	mkdir -p build
	$(CXX) $(CXXFLAGS) ability_test.cpp -o build/ability_test
	./build/ability_test

.PHONY: conversion
conversion:
	mkdir -p build
	$(CXX) $(CXXFLAGS) convert_test.cpp -o build/convert_test
	./build/convert_test

.PHONY: temples
temples:
	mkdir -p build
	$(CXX) $(CXXFLAGS) temple_test.cpp -o build/temple_test
	./build/temple_test

.PHONY: spells
spells:
	mkdir -p build
	$(CXX) $(CXXFLAGS) spell_test.cpp -o build/spell_test
	./build/spell_test

.PHONY: start
start:
	mkdir -p build
	$(CXX) $(CXXFLAGS) start_test.cpp -o build/start_test
	./build/start_test

.PHONY: balance
balance:
	mkdir -p build
	$(CXX) $(CXXFLAGS) balance_test.cpp -ljsoncpp -o build/balance_test
	./build/balance_test

.PHONY: daynight
daynight:
	mkdir -p build
	$(CXX) $(CXXFLAGS) daynight_test.cpp -ljsoncpp -o build/daynight_test
	./build/daynight_test

.PHONY: grid
grid:
	mkdir -p build
	$(CXX) $(CXXFLAGS) -O2 grid_test.cpp -o build/grid_test
	./build/grid_test

.PHONY: elevation
elevation:
	mkdir -p build
	$(CXX) $(CXXFLAGS) -O2 elevation_test.cpp -ljsoncpp -o build/elevation_test
	./build/elevation_test

.PHONY: gates
gates:
	mkdir -p build
	$(CXX) $(CXXFLAGS) -O2 gate_test.cpp -o build/gate_test
	./build/gate_test
