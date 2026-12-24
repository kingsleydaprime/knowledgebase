#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>

#include "parser.h"

/// Reads a whole file.
static std::string read_file(const std::string& path) {
    std::ifstream file(path, std::ios::binary);
    if (!file) throw std::runtime_error("can't open " + path);
    return std::string(std::istreambuf_iterator<char>(file), {});
}

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "usage: suya program.suya\n";
        return 2;
    }
    try {
        std::string source = read_file(argv[1]);
        for (const Stmt& stmt : parse(source)) std::cout << stmt << '\n';
    } catch (const std::exception& problem) {
        std::cerr << problem.what() << '\n';
        return 1;
    }
}
