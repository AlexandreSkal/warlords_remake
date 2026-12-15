CXXFLAGS = -std=c++20 -Wall -Wextra -Werror
.PHONY: test
test: core fixture navigation combat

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
