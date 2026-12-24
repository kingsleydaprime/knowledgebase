#include "parser.h"

#include <utility>

#include "error.h"

namespace {

/// How tightly each operator holds the values beside it, in the same order as Op.
constexpr std::array<int, 13> STRENGTH = {1, 2, 3, 3, 4, 4, 4, 4, 5, 5, 6, 6, 6};

ExprPtr box(Expr expr) { return std::make_unique<Expr>(std::move(expr)); }

/// Walks along the tokens, and builds the tree.
class Parser {
public:
    explicit Parser(std::string_view source) : lexer(source), token(lexer.next()) {}

    std::vector<Stmt> program() {
        std::vector<Stmt> stmts;
        while (!at_end()) stmts.push_back(statement());
        return stmts;
    }

private:
    Lexer lexer;
    Token token; // the one we are looking at

    // Small helpers do all the walking.

    Token next() { return std::exchange(token, lexer.next()); }

    bool at_end() const { return std::holds_alternative<End>(token.kind); }

    bool sees(std::string_view chars) const {
        const Word* word = std::get_if<Word>(&token.kind);
        return word != nullptr && word->chars == chars;
    }

    bool match(std::string_view chars) {
        bool found = sees(chars);
        if (found) next();
        return found;
    }

    Mistake wanted(std::string_view what) const {
        return Mistake(token.line, std::format("expected {} but found {}", what, spelling(token)));
    }

    void expect(std::string_view chars) {
        if (!match(chars)) throw wanted(chars);
    }

    Name name() {
        const Name* found = std::get_if<Name>(&token.kind);
        if (found == nullptr) throw wanted("a name");
        Name copy = *found; // next() is about to replace the token
        next();
        return copy;
    }

    // Statements.

    Block block() {
        Block block;
        expect("{");
        while (!sees("}") && !at_end()) block.body.push_back(statement());
        expect("}");
        return block;
    }

    Fn function() {
        Fn fn{name(), {}, {}};
        expect("(");
        while (!sees(")")) {
            if (!fn.params.empty()) expect(",");
            fn.params.push_back(name());
        }
        expect(")");
        fn.body = block();
        return fn;
    }

    If choice() {
        If choice{expression(), block(), nullptr};
        if (match("else")) {
            int line = token.line;
            choice.otherwise = std::make_unique<Stmt>(
                match("if") ? Stmt{this->choice(), line} : Stmt{block(), line});
        }
        return choice;
    }

    Stmt statement() {
        int line = token.line;
        if (sees("{")) return {block(), line};
        if (match("fn")) return {function(), line};
        if (match("if")) return {choice(), line};
        if (match("while")) return {While{expression(), block()}, line};

        // The rest end with a semicolon.
        Stmt stmt = simple(line);
        expect(";");
        return stmt;
    }

    Stmt simple(int line) {
        if (match("let")) {
            Name chosen = name();
            expect("=");
            return {Let{chosen, expression()}, line};
        }
        if (match("print")) return {Print{expression()}, line};
        if (match("return")) {
            if (sees(";")) return {Return{Expr{Nil{}, line}}, line};
            return {Return{expression()}, line};
        }
        return {Just{expression()}, line};
    }

    // Expressions.

    Expr primary() {
        if (match("(")) {
            Expr inside = expression();
            expect(")");
            return inside;
        }
        int line = token.line;
        if (match("nil")) return {Nil{}, line};
        if (match("true")) return {Truth{true}, line};
        if (match("false")) return {Truth{false}, line};
        if (at_end()) throw Mistake(line, "the program stopped where I expected a value");
        if (std::holds_alternative<Word>(token.kind)) throw wanted("a value");

        Token value = next();
        if (auto* number = std::get_if<Number>(&value.kind)) return {*number, line};
        if (auto* text = std::get_if<Text>(&value.kind)) return {*text, line};
        return {std::get<Name>(value.kind), line};
    }

    /// A value, then any calls after it: make("Table 1")()
    Expr call() {
        Expr left = primary();
        while (sees("(")) {
            int line = next().line;
            Call call{box(std::move(left)), {}};
            while (!sees(")")) {
                if (!call.args.empty()) expect(",");
                call.args.push_back(expression());
            }
            expect(")");
            left = {std::move(call), line};
        }
        return left;
    }

    Expr unary() {
        int line = token.line;
        if (match("-")) return {Unary{Op::Subtract, box(unary())}, line};
        if (match("!")) return {Unary{Op::Not, box(unary())}, line};
        return call();
    }

    /// Reads operators that are at least as strong as min.
    Expr binary(int min) {
        Expr left = unary();
        for (;;) {
            std::size_t i = 0;
            while (i < STRENGTH.size() && !sees(OP_TEXT[i])) i++;
            if (i == STRENGTH.size() || STRENGTH[i] < min) return left;
            int line = next().line;
            Expr right = binary(STRENGTH[i] + 1);
            left = {Binary{static_cast<Op>(i), box(std::move(left)), box(std::move(right))}, line};
        }
    }

    Expr expression() {
        Expr left = binary(1);
        if (!sees("=")) return left;
        int line = next().line;
        const Name* name = std::get_if<Name>(&left.kind);
        if (name == nullptr) throw Mistake(line, "only a name can go on the left of =");
        return {Assign{*name, box(expression())}, line};
    }
};

} // namespace

std::vector<Stmt> parse(std::string_view source) { return Parser(source).program(); }
