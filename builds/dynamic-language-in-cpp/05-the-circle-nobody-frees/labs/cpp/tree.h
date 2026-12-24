#pragma once

#include <array>
#include <memory>
#include <ostream>
#include <string_view>
#include <variant>
#include <vector>

#include "lexer.h"

enum class Op {
    Or, And, Equal, NotEqual,
    Less, LessEqual, More, MoreEqual,
    Add, Subtract, Multiply, Divide, Remainder,
    Not, // only ever on its own: !ready
};

/// How each operator is written, in the same order as Op.
constexpr std::array<std::string_view, 14> OP_TEXT = {"or", "and", "==", "!=", "<", "<=", ">",
                                                      ">=", "+",   "-",  "*",  "/", "%",  "!"};

inline std::string_view text_of(Op op) { return OP_TEXT[static_cast<std::size_t>(op)]; }

// Expressions: pieces that have a value. Number, Text and Name come from the lexer.
struct Expr;
using ExprPtr = std::unique_ptr<Expr>; // owns one expression, and frees it

struct Nil {};
struct Truth { bool value; };
struct Assign { Name name; ExprPtr value; };
struct Unary { Op op; ExprPtr right; };
struct Binary { Op op; ExprPtr left, right; };
struct Call { ExprPtr callee; std::vector<Expr> args; };

struct Expr {
    std::variant<Nil, Truth, Number, Text, Name, Assign, Unary, Binary, Call> kind;
    int line;
};

// Statements: pieces that do something.
struct Stmt;

struct Let { Name name; Expr value; };
struct Print { Expr value; };
struct Just { Expr value; }; // an expression on its own, such as a call
struct Block { std::vector<Stmt> body; };
struct If { Expr cond; Block then; std::unique_ptr<Stmt> otherwise; }; // may be empty
struct While { Expr cond; Block body; };
struct Fn { Name name; std::vector<Name> params; Block body; };
struct Return { Expr value; };

struct Stmt {
    std::variant<Let, Print, Just, Block, If, While, Fn, Return> kind;
    int line;
};

std::ostream& operator<<(std::ostream& out, const Expr& expr);
std::ostream& operator<<(std::ostream& out, const Stmt& stmt);
