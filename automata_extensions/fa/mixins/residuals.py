"""Quotients de Myhill-Nerode et automates résiduels."""

from collections import deque
from typing import Self


class ResidualsMixin:
    """Construction des quotients distincts d'un langage."""

    def residual_automaton(self) -> Self:
        """Construire l'automate déterministe des quotients.

        Chaque état est représenté par un mot d'accès
        de longueur minimale.
        """
        minimal = self.complete().minimize().complete()

        representatives = {minimal.initial_state: ""}

        queue = deque([minimal.initial_state])

        while queue:
            state = queue.popleft()

            for symbol in sorted(minimal.input_symbols):
                target = minimal.transitions[state][symbol]

                if target not in representatives:
                    representatives[target] = representatives[state] + symbol
                    queue.append(target)

        transitions = {
            word: {
                symbol: representatives[target]
                for symbol, target in minimal.transitions[state].items()
            }
            for state, word in representatives.items()
        }

        final_states = {
            representatives[state]
            for state in minimal.final_states
            if state in representatives
        }

        return type(self)(
            states=frozenset(representatives.values()),
            input_symbols=minimal.input_symbols,
            transitions=transitions,
            initial_state="",
            final_states=final_states,
        )

    def language_quotients(
        self,
    ) -> tuple[tuple[str, Self], ...]:
        """Retourner les quotients distincts du langage.

        Chaque couple contient un mot représentant
        et un automate reconnaissant son quotient.
        """
        residual = self.residual_automaton()

        return tuple(
            (
                word,
                type(self)(
                    states=residual.states,
                    input_symbols=residual.input_symbols,
                    transitions=residual.transitions,
                    initial_state=word,
                    final_states=residual.final_states,
                ).minimize(),
            )
            for word in sorted(
                residual.states,
                key=lambda word: (len(word), word),
            )
        )

    def myhill_nerode_class(self, word: str) -> str:
        """Trouver le représentant de la classe d'un mot."""
        residual = self.residual_automaton()
        state = residual.initial_state

        for symbol in word:
            if symbol not in residual.input_symbols:
                raise ValueError("Symbole extérieur à l'alphabet.")

            state = residual.transitions[state][symbol]

        return state

    def myhill_nerode_equivalent(self, first: str, second: str) -> bool:
        """Tester si deux mots ont le même quotient."""
        return self.myhill_nerode_class(first) == self.myhill_nerode_class(second)

    def myhill_nerode_index(self) -> int:
        """Calculer le nombre de classes de Myhill-Nerode."""
        return len(self.residual_automaton().states)
