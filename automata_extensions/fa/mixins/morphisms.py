"""Morphismes et quotients d'automates déterministes."""

from collections.abc import Hashable, Mapping
from typing import Self

from automata.fa.dfa import DFA


class MorphismsMixin:
    """Vérification des morphismes et fusion des états."""

    def is_morphism_to(
        self,
        other: DFA,
        mapping: Mapping[Hashable, Hashable],
    ) -> bool:
        """Vérifier un morphisme préservant le langage."""
        if self.input_symbols != other.input_symbols:
            return False

        if set(mapping) != self.states:
            return False

        if not set(mapping.values()) <= other.states:
            return False

        if mapping[self.initial_state] != other.initial_state:
            return False

        for state in self.states:
            image = mapping[state]

            if (state in self.final_states) != (image in other.final_states):
                return False

            for symbol in self.input_symbols:
                left = self.transitions[state]
                right = other.transitions[image]

                if (symbol in left) != (symbol in right):
                    return False

                if symbol in left:
                    if mapping[left[symbol]] != right[symbol]:
                        return False

        return True

    def quotient_by(
        self,
        mapping: Mapping[Hashable, Hashable],
    ) -> Self:
        """Construire un quotient par fusion d'états compatibles."""
        if set(mapping) != self.states:
            raise ValueError("Application incomplète.")

        states = frozenset(mapping.values())

        groups = {state: [] for state in states}

        for state, image in mapping.items():
            groups[image].append(state)

        transitions = {}
        final_states = set()

        for image, members in groups.items():
            representative = members[0]

            expected_final = representative in self.final_states

            expected_transitions = {
                symbol: mapping[target]
                for symbol, target in self.transitions[representative].items()
            }

            for state in members:
                if (state in self.final_states) != expected_final:
                    raise ValueError("États finaux incompatibles.")

                projected = {
                    symbol: mapping[target]
                    for symbol, target in self.transitions[state].items()
                }

                if projected != expected_transitions:
                    raise ValueError("Transitions incompatibles.")

            transitions[image] = expected_transitions

            if expected_final:
                final_states.add(image)

        return type(self)(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=mapping[self.initial_state],
            final_states=final_states,
            allow_partial=True,
        )
