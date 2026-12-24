#include "lexer.h"

#include <algorithm>
#include <array>
#include <charconv>

#include "error.h"

namespace {

constexpr std::array<std::string_view, 12> KEYWORDS = {
    "let", "print", "if", "else", "while", "fn", "and", "return", "true", "false", "nil", "or"};

// Longer symbols come first, so "<=" is tried before "<".
constexpr std::array<std::string_view, 19> SYMBOLS = {"==", "!=", "<=", ">=", "+", "-", "*",
                                                      "/",  "%",  "(",  ")",  "<", ">", "=",
                                                      "!",  "{",  "}",  ",",  ";"};

bool is_digit(char c) { return c >= '0' && c <= '9'; }

/// Letters, _ and every byte of a character that isn't plain English.
bool is_letter(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' ||
           static_cast<unsigned char>(c) >= 0x80;
}

/// How each kind of token is written. std::visit picks the right one.
struct Spelling {
    std::string operator()(const Number& number) const { return write_number(number.value); }
    std::string operator()(const Text& text) const { return std::string(text.chars); }
    std::string operator()(const Name& name) const { return std::string(name.chars); }
    std::string operator()(const Word& word) const { return std::string(word.chars); }
    std::string operator()(const End&) const { return "end of file"; }
};

} // namespace

std::string spelling(const Token& token) { return std::visit(Spelling{}, token.kind); }

/// The shortest way to write a number that reads back as the same number.
std::string write_number(double number) {
    std::array<char, 400> digits; // the longest one needs fewer than this
    auto done = std::to_chars(digits.data(), digits.data() + digits.size(), number,
                              std::chars_format::fixed);
    return std::string(digits.data(), done.ptr);
}

/// The character i places ahead, or 0 if the text ends before it.
char Lexer::at(std::size_t i) const { return i < rest.size() ? rest[i] : '\0'; }

/// Cuts the first characters off, and moves past them.
std::string_view Lexer::take(std::size_t length) {
    std::string_view taken = rest.substr(0, length);
    rest.remove_prefix(taken.size());
    return taken;
}

/// Moves past spaces, new lines and comments.
void Lexer::skip_spaces() {
    while (!rest.empty()) {
        char c = at(0);
        if (c == '#') {
            take(rest.find('\n')); // up to the end of the line, or of the file
        } else if (c == ' ' || c == '\t' || c == '\r' || c == '\n') {
            if (c == '\n') line++;
            take(1);
        } else {
            return;
        }
    }
}

Token Lexer::number() {
    std::size_t length = 0;
    while (is_digit(at(length))) length++;
    if (at(length) == '.' && is_digit(at(length + 1))) {
        length++;
        while (is_digit(at(length))) length++;
    }
    if (is_letter(at(length))) throw Mistake(line, "a number can't run into a name");
    std::string_view digits = take(length);
    double value = 0;
    auto done = std::from_chars(digits.data(), digits.data() + digits.size(), value);
    if (done.ec != std::errc{}) throw Mistake(line, "this number doesn't fit");
    return {Number{value}, line};
}

Token Lexer::name() {
    std::size_t length = 0;
    while (is_letter(at(length)) || is_digit(at(length))) length++;
    std::string_view chars = take(length);
    if (std::ranges::find(KEYWORDS, chars) != KEYWORDS.end()) return {Word{chars}, line};
    return {Name{chars}, line};
}

Token Lexer::text() {
    take(1); // the opening quote
    std::size_t length = rest.find_first_of("\"\n");
    if (at(length) != '"') throw Mistake(line, "this text has no closing quote");
    std::string_view chars = take(length);
    take(1); // the closing quote
    return {Text{chars}, line};
}

/// Cuts the next token from the source.
Token Lexer::next() {
    skip_spaces();
    if (rest.empty()) return {End{}, line};
    if (is_digit(at(0))) return number();
    if (is_letter(at(0))) return name();
    if (at(0) == '"') return text();
    for (std::string_view symbol : SYMBOLS) {
        if (rest.starts_with(symbol)) return {Word{take(symbol.size())}, line};
    }
    throw Mistake(line, std::format("I don't know the character '{}'", at(0)));
}
