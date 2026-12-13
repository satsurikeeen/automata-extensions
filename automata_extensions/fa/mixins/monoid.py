"""Construction du monoïde syntaxique d'un langage."""

from collections import deque
from dataclasses import dataclass

Transformation = tuple[int, ...]


@dataclass(frozen=True)
class SyntacticMonoid:
    """Monoïde fini de transformations d'états."""

    elements: frozenset[Transformation]
    identity: Transformation
    generators: tuple[tuple[str, Transformation], ...]

    def multiply(
        self,
        first: Transformation,
        second: Transformation,
    ) -> Transformation:
        """Composer les transformations dans l'ordre de lecture."""
        if first not in self.elements:
            raise ValueError("Premier élément inconnu.")

        if second not in self.elements:
            raise ValueError("Second élément inconnu.")

        return tuple(second[index] for index in first)

    def transformation(self, word: str) -> Transformation:
        """Calculer la transformation induite par un mot."""
        generators = dict(self.generators)
        result = self.identity

        for symbol in word:
            if symbol not in generators:
                raise ValueError("Symbole extérieur à l'alphabet.")

            result = self.multiply(result, generators[symbol])

        return result

    def equivalent(self, first: str, second: str) -> bool:
        """Vérifier l'équivalence syntaxique de deux mots."""
        return self.transformation(first) == self.transformation(second)

    def multiplication_table(
        self,
    ) -> tuple[tuple[Transformation, ...], ...]:
        """Construire la table de multiplication."""
        elements = sorted(self.elements)

        return tuple(
            tuple(self.multiply(first, second) for second in elements)
            for first in elements
        )

    def __len__(self) -> int:
        """Retourner le cardinal du monoïde."""
        return len(self.elements)


class MonoidMixin:
    """Algorithmes relatifs au monoïde syntaxique."""

    def syntactic_monoid(self) -> SyntacticMonoid:
        """Construire le monoïde du langage reconnu."""
        automaton = self.residual_automaton()

        states = tuple(sorted(automaton.states))

        indices = {state: index for index, state in enumerate(states)}

        identity = tuple(range(len(states)))

        generators = tuple(
            (
                symbol,
                tuple(
                    indices[automaton.transitions[state][symbol]] for state in states
                ),
            )
            for symbol in sorted(automaton.input_symbols)
        )

        elements = {identity}
        queue = deque([identity])

        while queue:
            current = queue.popleft()

            for _, generator in generators:
                result = tuple(generator[index] for index in current)

                if result not in elements:
                    elements.add(result)
                    queue.append(result)

        return SyntacticMonoid(
            elements=frozenset(elements),
            identity=identity,
            generators=generators,
        )
