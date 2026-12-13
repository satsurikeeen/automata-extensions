"""Opérations sur les langages rationnels."""

from typing import Self

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class OperationsMixin:
    """Opérations sur les langages des automates déterministes."""

    def language_union(self, other: DFA) -> Self:
        """Construire un automate reconnaissant l'union."""
        result = self.union(other)
        return type(self)(**result.input_parameters)

    def language_intersection(self, other: DFA) -> Self:
        """Construire un automate reconnaissant l'intersection."""
        result = self.intersection(other)
        return type(self)(**result.input_parameters)

    def language_difference(self, other: DFA) -> Self:
        """Construire un automate reconnaissant la différence."""
        result = self.difference(other)
        return type(self)(**result.input_parameters)

    def concatenate(self, other: DFA):
        """Construire un NFA reconnaissant la concaténation."""
        from ..nfa import ExtendedNFA

        left = NFA.from_dfa(self)
        right = NFA.from_dfa(other)

        result = left.concatenate(right)

        return ExtendedNFA(**result.input_parameters)

    def star(self):
        """Construire un NFA reconnaissant l'étoile de Kleene."""
        from ..nfa import ExtendedNFA

        automaton = NFA.from_dfa(self)
        result = automaton.kleene_star()

        return ExtendedNFA(**result.input_parameters)

    def left_quotient_word(self, word: str) -> Self:
        """Calculer le quotient à gauche par un mot."""
        automaton = self.to_complete()
        state = automaton.initial_state

        if any(symbol not in self.input_symbols for symbol in word):
            return type(self)(
                states={state},
                input_symbols=self.input_symbols,
                transitions={state: {}},
                initial_state=state,
                final_states=set(),
                allow_partial=True,
            )

        for symbol in word:
            state = automaton.transitions[state][symbol]

        parameters = dict(automaton.input_parameters)
        parameters["initial_state"] = state

        return type(self)(**parameters)

    def right_quotient_word(self, word: str) -> Self:
        """Calculer le quotient à droite par un mot."""
        automaton = self.to_complete()
        finals = set()

        if all(symbol in self.input_symbols for symbol in word):
            for state in automaton.states:
                target = state

                for symbol in word:
                    target = automaton.transitions[target][symbol]

                if target in automaton.final_states:
                    finals.add(state)

        parameters = dict(automaton.input_parameters)
        parameters["final_states"] = finals

        return type(self)(**parameters)
