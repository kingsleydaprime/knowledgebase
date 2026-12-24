import math

from mistake import Mistake
from scope import Scope
from tree import (Assign, Binary, Block, Expr, If, Let, Literal, Name, Print, Stmt, Unary,
                  While)
from value import Value, same, to_text, truthy


def run(program: list[Stmt]) -> None:
    """Does a whole program."""
    exec_all(program, Scope(None))


def exec_all(stmts: list[Stmt], scope: Scope) -> None:
    """Does statements in order."""
    for stmt in stmts:
        execute(stmt, scope)


def execute(stmt: Stmt, scope: Scope) -> None:
    """Does one statement."""
    match stmt:
        case Let(name, value, line):
            scope.define(name, evaluate(value, scope), line)
        case Print(value):
            print(to_text(evaluate(value, scope)))
        case Block(body):
            exec_all(body, Scope(scope))
        case If(cond, then, otherwise):
            if truthy(evaluate(cond, scope)):
                execute(then, scope)
            elif otherwise is not None:
                execute(otherwise, scope)
        case While(cond, body):
            while truthy(evaluate(cond, scope)):
                execute(body, scope)
        case _:
            evaluate(stmt, scope)  # an expression on its own, such as a = 2


def evaluate(expr: Expr, scope: Scope) -> Value:
    """Works out the value of an expression."""
    match expr:
        case Literal(value):
            return value
        case Name(name, line):
            return scope.find(name, line)[name]
        case Binary(op, left, right, line):
            first = evaluate(left, scope)
            # "and" and "or" may finish without looking at the right side.
            if op == "and":
                return evaluate(right, scope) if truthy(first) else first
            if op == "or":
                return first if truthy(first) else evaluate(right, scope)
            return calculate(op, first, evaluate(right, scope), line)
        case Assign(name, value, line):
            result = evaluate(value, scope)
            scope.find(name, line)[name] = result
            return result
        case Unary("!", right):
            return not truthy(evaluate(right, scope))
        case Unary(op, right, line):
            return -need_number(op, evaluate(right, scope), line)
        case _:
            raise TypeError(f"evaluate doesn't know {expr!r}")


def need_number(op: str, value: Value, line: int) -> float:
    """Checks that a value is a number before we do maths with it."""
    if isinstance(value, float):
        return value
    raise Mistake(line, f"{op} needs numbers, but got {to_text(value)}")


def calculate(op: str, left: Value, right: Value, line: int) -> Value:
    """Every operator except "and" and "or"."""
    if op == "==":
        return same(left, right)
    if op == "!=":
        return not same(left, right)
    if op == "+" and (isinstance(left, str) or isinstance(right, str)):
        return to_text(left) + to_text(right)

    l = need_number(op, left, line)
    r = need_number(op, right, line)
    if op in "/%" and r == 0:
        raise Mistake(line, "can't divide by zero")
    match op:
        case "+":
            return l + r
        case "-":
            return l - r
        case "*":
            return l * r
        case "/":
            return l / r
        case "%":
            return math.fmod(l, r) if math.isfinite(l) else math.nan
        case "<":
            return l < r
        case "<=":
            return l <= r
        case ">":
            return l > r
        case ">=":
            return l >= r
        case _:
            raise TypeError(f"calculate doesn't know {op}")
