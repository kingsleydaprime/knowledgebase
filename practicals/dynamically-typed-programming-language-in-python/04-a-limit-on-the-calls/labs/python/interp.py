import math
from dataclasses import dataclass

from mistake import Mistake
from scope import Scope
from tree import (Assign, Binary, Block, Call, Expr, Fn, If, Let, Literal, Name, Print,
                  Return, Stmt, Unary, While)
from value import Function, Value, same, to_text, truthy

MAX_DEPTH = 1000

depth = 0  # how many Suya calls we are inside


@dataclass(slots=True)
class Leaving:
    """We are leaving a function with this value. None means "carry on"."""

    value: Value


def run(program: list[Stmt]) -> None:
    """Does a whole program."""
    exec_all(program, Scope(None))


def exec_all(stmts: list[Stmt], scope: Scope) -> Leaving | None:
    """Does statements in order, and stops early at a return."""
    for stmt in stmts:
        leaving = execute(stmt, scope)
        if leaving is not None:
            return leaving
    return None


def execute(stmt: Stmt, scope: Scope) -> Leaving | None:
    """Does one statement."""
    match stmt:
        case Let(name, value, line):
            scope.define(name, evaluate(value, scope), line)
        case Print(value):
            print(to_text(evaluate(value, scope)))
        case Block(body):
            return exec_all(body, Scope(scope))
        case If(cond, then, otherwise):
            if truthy(evaluate(cond, scope)):
                return execute(then, scope)
            if otherwise is not None:
                return execute(otherwise, scope)
        case While(cond, body):
            while truthy(evaluate(cond, scope)):
                leaving = execute(body, scope)
                if leaving is not None:
                    return leaving
        case Fn(name, _, _, line):
            scope.define(name, Function(stmt, scope), line)
        case Return(value):
            return Leaving(evaluate(value, scope))
        case _:
            evaluate(stmt, scope)  # an expression on its own, such as a call
    return None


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
        case Call(callee, args, line):
            return call(evaluate(callee, scope), args, scope, line)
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


def call(function: Value, args: list[Expr], scope: Scope, line: int) -> Value:
    """Calls a Suya function, in a new scope inside the function's home."""
    global depth
    if not isinstance(function, Function):
        raise Mistake(line, "only functions can be called")
    code = function.code
    if len(args) != len(code.params):
        raise Mistake(line, f"{code.name} needs {len(code.params)} values, but got {len(args)}")

    inner = Scope(function.home)
    for param, arg in zip(code.params, args):
        inner.define(param, evaluate(arg, scope), line)

    if depth == MAX_DEPTH:
        raise Mistake(line, f"{code.name} called itself too many times")
    depth += 1
    leaving = exec_all(code.body.body, inner)
    depth -= 1
    return leaving.value if leaving is not None else None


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
