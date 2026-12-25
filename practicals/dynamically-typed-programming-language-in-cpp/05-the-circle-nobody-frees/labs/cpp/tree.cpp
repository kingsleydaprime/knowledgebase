#include "tree.h"

namespace {

/// Writes each kind of piece with brackets around it: (+ 1 (* 2 3))
struct Show {
    std::ostream& out;

    void operator()(const Nil&) const { out << "nil"; }
    void operator()(const Truth& truth) const { out << (truth.value ? "true" : "false"); }
    void operator()(const Number& number) const { out << write_number(number.value); }
    void operator()(const Text& text) const { out << '"' << text.chars << '"'; }
    void operator()(const Name& name) const { out << name.chars; }
    void operator()(const Assign& assign) const {
        out << "(= " << assign.name.chars << ' ' << *assign.value << ')';
    }
    void operator()(const Unary& unary) const {
        out << '(' << text_of(unary.op) << ' ' << *unary.right << ')';
    }
    void operator()(const Binary& binary) const {
        out << '(' << text_of(binary.op) << ' ' << *binary.left << ' ' << *binary.right << ')';
    }
    void operator()(const Call& call) const {
        out << "(call " << *call.callee;
        for (const Expr& arg : call.args) out << ' ' << arg;
        out << ')';
    }

    void operator()(const Let& let) const {
        out << "(let " << let.name.chars << ' ' << let.value << ')';
    }
    void operator()(const Print& print) const { out << "(print " << print.value << ')'; }
    void operator()(const Just& just) const { out << just.value; }
    void operator()(const Block& block) const {
        out << "(block";
        for (const Stmt& stmt : block.body) out << ' ' << stmt;
        out << ')';
    }
    void operator()(const If& choice) const {
        out << "(if " << choice.cond << ' ';
        (*this)(choice.then);
        if (choice.otherwise) out << ' ' << *choice.otherwise;
        out << ')';
    }
    void operator()(const While& loop) const {
        out << "(while " << loop.cond << ' ';
        (*this)(loop.body);
        out << ')';
    }
    void operator()(const Fn& fn) const {
        out << "(fn " << fn.name.chars;
        for (const Name& param : fn.params) out << ' ' << param.chars;
        out << ' ';
        (*this)(fn.body);
        out << ')';
    }
    void operator()(const Return& result) const { out << "(return " << result.value << ')'; }
};

} // namespace

std::ostream& operator<<(std::ostream& out, const Expr& expr) {
    std::visit(Show{out}, expr.kind);
    return out;
}

std::ostream& operator<<(std::ostream& out, const Stmt& stmt) {
    std::visit(Show{out}, stmt.kind);
    return out;
}
