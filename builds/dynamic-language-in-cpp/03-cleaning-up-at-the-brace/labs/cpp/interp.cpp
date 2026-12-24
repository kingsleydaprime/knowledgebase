#include "interp.h"

#include <cmath>
#include <iostream>

#include "error.h"
#include "scope.h"

namespace {

void exec(const Stmt& stmt, Scope& scope);
Value eval(const Expr& expr, Scope& scope);

/// Checks that a value is a number before we do maths with it.
double need_number(Op op, const Value& value, int line) {
    if (const double* number = std::get_if<double>(&value)) return *number;
    throw Mistake(line, std::format("{} needs numbers, but got {}", text_of(op), to_text(value)));
}

/// Every operator except "and" and "or".
Value calculate(Op op, const Value& left, const Value& right, int line) {
    if (op == Op::Equal) return left == right;
    if (op == Op::NotEqual) return left != right;
    bool has_text =
        std::holds_alternative<std::string>(left) || std::holds_alternative<std::string>(right);
    if (op == Op::Add && has_text) return to_text(left) + to_text(right);

    double l = need_number(op, left, line);
    double r = need_number(op, right, line);
    if ((op == Op::Divide || op == Op::Remainder) && r == 0) {
        throw Mistake(line, "can't divide by zero");
    }
    switch (op) {
    case Op::Add: return l + r;
    case Op::Subtract: return l - r;
    case Op::Multiply: return l * r;
    case Op::Divide: return l / r;
    case Op::Remainder: return std::fmod(l, r);
    case Op::Less: return l < r;
    case Op::LessEqual: return l <= r;
    case Op::More: return l > r;
    case Op::MoreEqual: return l >= r;
    case Op::Or:
    case Op::And:
    case Op::Equal:
    case Op::NotEqual:
    case Op::Not: break; // done before we get here
    }
    return {};
}

/// Works out the value of each kind of expression.
struct Eval {
    Scope& scope;
    int line;

    Value operator()(const Nil&) const { return {}; }
    Value operator()(const Truth& truth) const { return truth.value; }
    Value operator()(const Number& number) const { return number.value; }
    Value operator()(const Text& text) const { return std::string(text.chars); }
    Value operator()(const Name& name) const { return scope.find(name.chars, line); }
    Value operator()(const Assign& assign) const {
        Value value = eval(*assign.value, scope);
        scope.find(assign.name.chars, line) = value;
        return value;
    }
    Value operator()(const Unary& unary) const {
        Value right = eval(*unary.right, scope);
        if (unary.op == Op::Not) return !truthy(right);
        return -need_number(unary.op, right, line);
    }
    Value operator()(const Binary& binary) const {
        Value left = eval(*binary.left, scope);
        // "and" and "or" may finish without looking at the right side.
        if (binary.op == Op::And) return truthy(left) ? eval(*binary.right, scope) : left;
        if (binary.op == Op::Or) return truthy(left) ? left : eval(*binary.right, scope);
        return calculate(binary.op, left, eval(*binary.right, scope), line);
    }
};

/// Does each kind of statement.
struct Exec {
    Scope& scope;
    int line;

    void operator()(const Let& let) const {
        scope.define(let.name.chars, eval(let.value, scope), line);
    }
    void operator()(const Print& print) const {
        std::cout << to_text(eval(print.value, scope)) << '\n';
    }
    void operator()(const Just& just) const { eval(just.value, scope); }
    void operator()(const Block& block) const {
        Scope inner(&scope);
        for (const Stmt& stmt : block.body) exec(stmt, inner);
    } // inner is freed here, and so is everything in it
    void operator()(const If& choice) const {
        if (truthy(eval(choice.cond, scope))) {
            (*this)(choice.then);
        } else if (choice.otherwise) {
            exec(*choice.otherwise, scope);
        }
    }
    void operator()(const While& loop) const {
        while (truthy(eval(loop.cond, scope))) (*this)(loop.body);
    }
};

void exec(const Stmt& stmt, Scope& scope) { std::visit(Exec{scope, stmt.line}, stmt.kind); }
Value eval(const Expr& expr, Scope& scope) { return std::visit(Eval{scope, expr.line}, expr.kind); }

} // namespace

void run(const std::vector<Stmt>& program) {
    Scope outermost(nullptr);
    for (const Stmt& stmt : program) exec(stmt, outermost);
}
