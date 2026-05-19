from __future__ import annotations

import ast
import operator
from decimal import Decimal, DivisionByZero, InvalidOperation
from typing import Mapping


SUPPORTED_VARIABLES = {
    "X",
    "BASE",
    "OT",
    "BONUS",
    "NIGHT",
    "LOAN",
    "LATE",
    "HOLIDAY",
    "RATE",
    "EXTRA",
}

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class FormulaError(ValueError):
    pass


def calculate_formula(formula: str, variables: Mapping[str, Decimal | int | float | str]) -> Decimal:
    try:
        tree = ast.parse(formula, mode="eval")
    except SyntaxError as exc:
        raise FormulaError("Invalid formula syntax") from exc

    normalized_variables = {
        key: _to_decimal(value)
        for key, value in variables.items()
        if key in SUPPORTED_VARIABLES
    }

    return _evaluate_node(tree.body, normalized_variables)


def _evaluate_node(node: ast.AST, variables: Mapping[str, Decimal]) -> Decimal:
    if isinstance(node, ast.Constant):
        return _evaluate_constant(node.value)

    if isinstance(node, ast.Name):
        if node.id not in SUPPORTED_VARIABLES:
            raise FormulaError(f"Unsupported variable: {node.id}")
        if node.id not in variables:
            raise FormulaError(f"Missing variable: {node.id}")
        return variables[node.id]

    if isinstance(node, ast.BinOp):
        operator_type = type(node.op)
        if operator_type not in _BINARY_OPERATORS:
            raise FormulaError("Unsupported operator")
        left = _evaluate_node(node.left, variables)
        right = _evaluate_node(node.right, variables)
        try:
            return _BINARY_OPERATORS[operator_type](left, right)
        except (DivisionByZero, InvalidOperation) as exc:
            raise FormulaError("Invalid arithmetic operation") from exc

    if isinstance(node, ast.UnaryOp):
        operator_type = type(node.op)
        if operator_type not in _UNARY_OPERATORS:
            raise FormulaError("Unsupported unary operator")
        value = _evaluate_node(node.operand, variables)
        return _UNARY_OPERATORS[operator_type](value)

    raise FormulaError("Unsupported formula expression")


def _evaluate_constant(value: object) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise FormulaError("Only numeric constants are allowed")
    return _to_decimal(value)


def _to_decimal(value: Decimal | int | float | str) -> Decimal:
    try:
        return Decimal(str(value))
    except InvalidOperation as exc:
        raise FormulaError(f"Invalid number: {value}") from exc

