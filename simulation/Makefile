CXXFLAGS = -std=c++20 -Wall -Wextra -Werror
.PHONY: test
test:
	mkdir -p build
	$(CXX) $(CXXFLAGS) test.cpp -o build/test
	./build/test
