"""Вычисление констант и сборка итогового значения."""

from copy import deepcopy
from operator import add, mul, sub

from .parser import ConfigError


arithmetic = {"+": add, "-": sub, "*": mul}


def error_at(token, message):
    """Добавить к сообщению строку и столбец."""
    return ConfigError(f"{token.line}:{token.column}: {message}")


def evaluate(tree):
    """Вычислить объявления по порядку и вернуть результат."""
    constants = {}
    for declaration in tree.children[:-1]:
        name, value = declaration.children
        if name in constants:
            raise error_at(name, f"константа «{name}» уже объявлена")
        constants[str(name)] = evaluate_value(value, constants)
    return evaluate_value(tree.children[-1], constants)


def evaluate_value(node, constants):
    """Преобразовать узел дерева в число, список или словарь."""
    children = node.children
    if node.data == "number":
        token = children[0]
        try:
            return int(token)
        except ValueError as error:
            raise error_at(token, "слишком длинное целое число") from error
    if node.data == "array":
        return [evaluate_value(item, constants) for item in children]
    if node.data == "mapping":
        return evaluate_mapping(children, constants)
    if node.data == "expression":
        return evaluate_value(children[0], constants)
    if node.data == "reference":
        name = children[0]
        if name not in constants:
            raise error_at(name, f"константа «{name}» не объявлена")
        return deepcopy(constants[name])
    operation, *operands = children
    values = [evaluate_value(operand, constants) for operand in operands]
    return calculate(operation, values)


def evaluate_mapping(pairs, constants):
    """Собрать словарь и найти повторные ключи."""
    result = {}
    for pair in pairs:
        name, value = pair.children
        if name in result:
            raise error_at(name, f"ключ «{name}» уже задан")
        result[str(name)] = evaluate_value(value, constants)
    return result


def calculate(operation, values):
    """Выполнить операцию над значениями подходящего типа."""
    if operation in arithmetic:
        if not all(isinstance(value, int) for value in values):
            raise error_at(operation, "нужны два целых числа")
        return arithmetic[operation](*values)
    if operation == "concat":
        if not all(isinstance(value, list) for value in values):
            raise error_at(operation, "concat принимает два массива")
        return values[0] + values[1]
    array = values[0]
    if not isinstance(array, list) or not all(
        isinstance(item, int) for item in array
    ):
        raise error_at(operation, "sort принимает массив целых чисел")
    return sorted(array)
