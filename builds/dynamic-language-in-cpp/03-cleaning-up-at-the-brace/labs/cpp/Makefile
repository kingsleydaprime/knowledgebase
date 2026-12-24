CXXFLAGS = -std=c++20 -Wall -Wextra -Werror=switch -g -O2
CHECKS = -D_GLIBCXX_ASSERTIONS -fsanitize=address,undefined
FILES = $(wildcard *.cpp)
MAKEFLAGS += -j4

suya: $(FILES:.cpp=.o)
	$(CXX) $^ -o $@

%.o: %.cpp *.h
	$(CXX) $(CXXFLAGS) -c $< -o $@

test: suya
	sh test.sh ./suya

# The same tests, in a slower build that checks every use of memory.
suya-check: $(FILES:.cpp=.check.o)
	$(CXX) $(CHECKS) $^ -o $@

%.check.o: %.cpp *.h
	$(CXX) $(CXXFLAGS) $(CHECKS) -c $< -o $@

check: suya-check
	sh test.sh ./suya-check

clean:
	rm -f suya suya-check *.o

.PHONY: test check clean
