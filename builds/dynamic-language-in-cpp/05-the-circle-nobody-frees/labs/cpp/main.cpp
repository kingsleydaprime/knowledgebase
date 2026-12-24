#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <string_view>

#include "interp.h"
#include "parser.h"
#include "scope.h"

/// Reads a whole file.
static std::string read_file(const std::string& path) {
    std::ifstream file(path, std::ios::binary);
    if (!file) throw std::runtime_error("can't open " + path);
    return std::string(std::istreambuf_iterator<char>(file), {});
}

int main(int argc, char** argv) {
    bool memory = argc == 3 && std::string_view(argv[1]) == "--memory";
    if (argc != 2 && !memory) {
        std::cerr << "usage: suya [--memory] program.suya\n";
        return 2;
    }
    try {
        std::string source = read_file(argv[argc - 1]);
        run(parse(source));
    } catch (const std::exception& problem) {
        std::cerr << problem.what() << '\n';
        return 1;
    }
    if (memory) {
        std::cerr << Scope::made() << " scopes made, " << Scope::stuck() << " stuck until the end\n";
    }
}
