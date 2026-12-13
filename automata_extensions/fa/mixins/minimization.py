"""Équivalence et distinction des états d'un automate."""

from collections.abc import Hashable
from itertools import combinations


class MinimizationMixin:
    """Algorithmes liés à l'équivalence de Myhill–Nerode."""

    def equivalence_classes(
        self,
    ) -> frozenset[frozenset[Hashable]]:
        """Calculer les classes d'équivalence par raffinement.

        Compléter l'automate avant de comparer les états.
        Les états artificiels ne figurent pas dans le résultat.

        Complexité maximale : O(k * n²), où n est le nombre
        d'états après complétion et k la taille de l'alphabet.
        """
        automaton = self.to_complete()

        partition = {
            frozenset(automaton.final_states),
            frozenset(automaton.states - automaton.final_states),
        }

        partition.discard(frozenset())

        while True:
            state_classes = {state: block for block in partition for state in block}

            refined = set()

            for block in partition:
                groups = {}

                for state in block:
                    signature = frozenset(
                        (
                            symbol,
                            state_classes[automaton.transitions[state][symbol]],
                        )
                        for symbol in automaton.input_symbols
                    )

                    groups.setdefault(signature, set()).add(state)

                refined.update(frozenset(group) for group in groups.values())

            if refined == partition:
                break

            partition = refined

        return frozenset(
            block & self.states for block in partition if block & self.states
        )

    def distinguishable_states(
        self,
    ) -> frozenset[frozenset[Hashable]]:
        """Calculer les couples non ordonnés d'états distinguables."""
        classes = self.equivalence_classes()

        state_classes = {state: block for block in classes for state in block}

        return frozenset(
            frozenset({left, right})
            for left, right in combinations(self.states, 2)
            if state_classes[left] != state_classes[right]
        )
