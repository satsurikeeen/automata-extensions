"""Lemme d'Arden et systèmes d'équations rationnelles."""

from collections.abc import Hashable, Sequence

Regex = str | None


def regex_union(left: Regex, right: Regex) -> Regex:
    """Construire l'union de deux expressions rationnelles."""
    if left is None:
        return right

    if right is None or left == right:
        return left

    if left == "":
        return f"({right})?"

    if right == "":
        return f"({left})?"

    return f"({left}|{right})"


def regex_concat(left: Regex, right: Regex) -> Regex:
    """Construire la concaténation de deux expressions."""
    if left is None or right is None:
        return None

    if left == "":
        return right

    if right == "":
        return left

    return f"({left})({right})"


def regex_star(expression: Regex) -> str:
    """Construire l'étoile de Kleene."""
    if expression is None or expression == "":
        return ""

    return f"({expression})*"


def solve_arden(a: Regex, b: Regex) -> Regex:
    """Calculer la plus petite solution de X = AX + B.

    La solution est unique si epsilon n'appartient pas à A.
    """
    return regex_concat(regex_star(a), b)


def solve_system(
    coefficients: Sequence[Sequence[Regex]],
    constants: Sequence[Regex],
) -> tuple[Regex, ...]:
    """Résoudre un système X = AX + B par élimination.

    None représente le langage vide.
    La chaîne vide représente epsilon.

    Les expressions fournies ne sont pas modifiées.
    """
    size = len(constants)

    if len(coefficients) != size or any(len(row) != size for row in coefficients):
        raise ValueError("Dimensions incompatibles.")

    matrix = [list(row) for row in coefficients]
    values = list(constants)

    for k in range(size):
        factor = regex_star(matrix[k][k])

        values[k] = regex_concat(factor, values[k])

        for j in range(size):
            if j != k:
                matrix[k][j] = regex_concat(factor, matrix[k][j])

        matrix[k][k] = None

        for i in range(size):
            if i == k:
                continue

            coefficient = matrix[i][k]

            if coefficient is None:
                continue

            values[i] = regex_union(
                values[i],
                regex_concat(coefficient, values[k]),
            )

            for j in range(size):
                if j != k:
                    matrix[i][j] = regex_union(
                        matrix[i][j],
                        regex_concat(coefficient, matrix[k][j]),
                    )

            matrix[i][k] = None

    return tuple(values)


class ArdenMixin:
    """Conversion des DFA par résolution d'équations."""

    def rational_system(
        self,
    ) -> tuple[
        tuple[Hashable, ...],
        tuple[tuple[Regex, ...], ...],
        tuple[Regex, ...],
    ]:
        """Construire le système rationnel associé au DFA."""
        states = tuple(sorted(self.states, key=repr))

        indices = {state: index for index, state in enumerate(states)}

        size = len(states)

        coefficients: list[list[Regex]] = [
            [None for _ in range(size)] for _ in range(size)
        ]

        constants: list[Regex] = [
            "" if state in self.final_states else None for state in states
        ]

        for source, target, symbol in self.iter_transitions():
            i = indices[source]
            j = indices[target]

            coefficients[i][j] = regex_union(
                coefficients[i][j],
                symbol,
            )

        return (
            states,
            tuple(tuple(row) for row in coefficients),
            tuple(constants),
        )

    def to_regex_arden(self) -> Regex:
        """Convertir le DFA en expression par le lemme d'Arden."""
        states, coefficients, constants = self.rational_system()

        solutions = solve_system(coefficients, constants)

        return solutions[states.index(self.initial_state)]
