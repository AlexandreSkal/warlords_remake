CXXFLAGS = -std=c++20 -Wall -Wextra -Werror
.PHONY: test
test: core fixture

core:
	mkdir -p build
	$(CXX) $(CXXFLAGS) test.cpp -o build/test
	./build/test

.PHONY: core fixture
fixture:
	mkdir -p build
	$(CXX) $(CXXFLAGS) fixture_test.cpp -ljsoncpp -o build/fixture_test
	./build/fixture_test
