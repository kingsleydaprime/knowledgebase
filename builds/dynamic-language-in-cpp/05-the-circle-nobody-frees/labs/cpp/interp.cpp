#include "interp.h"

#include <cmath>
#include <iostream>
#include <optional>
#include <utility>

#include "error.h"
#include "scope.h"

namespace {

constexpr int MAX_DEPTH = 1000;

int depth = 0; // how many Suya calls we are inside

/// Empty means "carry on". A value means "we are leaving the function with this".
using Flow = std::optional<Value>;

Flow exec(const Stmt& stmt, Scope& scope);
Value eval(const Expr& expr, Scope& scope);

/// Does statements in order, and stops early at a return.
Flow exec_all(const std::vector<Stmt>& stmts, Scope& scope) {
    for (const Stmt& stmt : stmts) {
        if (Flow flow = exec(stmt, scope)) return flow;
    }
    return {};
}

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
    Value operator()(const Call& call) const;
};

Value Eval::operator()(const Call& call) const {
    Value callee = eval(*call.callee, scope);
    auto* held = std::get_if<std::shared_ptr<Function>>(&callee);
    if (held == nullptr) throw Mistake(line, "only functions can be called");
    const Function& function = **held;
    const Fn& code = *function.code;
    if (call.args.size() != code.params.size()) {
        throw Mistake(line, std::format("{} needs {} values, but got {}", code.name.chars,
                                        code.params.size(), call.args.size()));
    }

    auto inner = std::make_shared<Scope>(function.home);
    for (std::size_t i = 0; i < call.args.size(); i++) {
        inner->define(code.params[i].chars, eval(call.args[i], scope), line);
    }

    if (depth == MAX_DEPTH) {
        throw Mistake(line, std::format("{} called itself too many times", code.name.chars));
    }
    depth++;
    Flow flow = exec_all(code.body.body, *inner);
    depth--;
    return flow.value_or(Value{});
}

/// Does each kind of statement.
struct Exec {
    Scope& scope;
    int line;

    Flow operator()(const Let& let) const {
        scope.define(let.name.chars, eval(let.value, scope), line);
        return {};
    }
    Flow operator()(const Print& print) const {
        std::cout << to_text(eval(print.value, scope)) << '\n';
        return {};
    }
    Flow operator()(const Just& just) const {
        eval(just.value, scope);
        return {};
    }
    Flow operator()(const Block& block) const {
        auto inner = std::make_shared<Scope>(scope.shared_from_this());
        return exec_all(block.body, *inner);
    }
    Flow operator()(const If& choice) const {
        if (truthy(eval(choice.cond, scope))) return (*this)(choice.then);
        if (choice.otherwise) return exec(*choice.otherwise, scope);
        return {};
    }
    Flow operator()(const While& loop) const {
        while (truthy(eval(loop.cond, scope))) {
            if (Flow flow = (*this)(loop.body)) return flow;
        }
        return {};
    }
    Flow operator()(const Fn& fn) const {
        auto function = std::make_shared<Function>(&fn, scope.shared_from_this());
        scope.define(fn.name.chars, function, line);
        return {};
    }
    Flow operator()(const Return& result) const { return eval(result.value, scope); }
};

Flow exec(const Stmt& stmt, Scope& scope) { return std::visit(Exec{scope, stmt.line}, stmt.kind); }
Value eval(const Expr& expr, Scope& scope) { return std::visit(Eval{scope, expr.line}, expr.kind); }

/// Empties the scopes when it goes, even if a mistake is on its way out.
struct Cleaner {
    ~Cleaner() { Scope::empty_all(); }
};

} // namespace

void run(const std::vector<Stmt>& program) {
    Cleaner cleaner;
    auto outermost = std::make_shared<Scope>(nullptr);
    exec_all(program, *outermost);
}
