#include <array>
#include <format>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>

#include "lexer.h"

/// Reads a whole file.
static std::string read_file(const std::string& path) {
    std::ifstream file(path, std::ios::binary);
    if (!file) throw std::runtime_error("can't open " + path);
    return std::string(std::istreambuf_iterator<char>(file), {});
}

/// What we call each kind of token, in the same order as in Token.
constexpr std::array KIND = {"number", "text", "name", "word", "end"};

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "usage: suya program.suya\n";
        return 2;
    }
    try {
        std::string source = read_file(argv[1]);
        Lexer lexer(source);
        Token token{};
        do {
            token = lexer.next();
            std::cout << std::format("line {}  {:<6}  {}\n", token.line, KIND[token.kind.index()],
                                     spelling(token));
        } while (!std::holds_alternative<End>(token.kind));
    } catch (const std::exception& problem) {
        std::cerr << problem.what() << '\n';
        return 1;
    }
}
