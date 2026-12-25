#pragma once

#include <cstddef>
#include <string>
#include <string_view>
#include <variant>

// The kinds of word a program is made of. Each carries only what it needs.
struct Number { double value; };
struct Text { std::string_view chars; };
struct Name { std::string_view chars; };
struct Word { std::string_view chars; }; // let, if, +, ; and the rest
struct End {};

/// One word of the program, and the line it is on.
struct Token {
    std::variant<Number, Text, Name, Word, End> kind;
    int line;
};

/// Cuts tokens from a text that somebody else owns.
class Lexer {
public:
    explicit Lexer(std::string_view source) : rest(source) {}
    Token next();

private:
    std::string_view rest; // what we haven't read yet
    int line = 1;

    char at(std::size_t i) const;
    std::string_view take(std::size_t length);
    void skip_spaces();
    Token number();
    Token name();
    Token text();
};

std::string write_number(double number);
std::string spelling(const Token& token);
