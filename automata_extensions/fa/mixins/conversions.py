"""Conversions et transformations des automates finis."""

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA


class ConversionMixin:
    """Conversions communes aux automates finis."""

    def reverse(self):
        """Construire un NFA reconnaissant le langage miroir."""
        from ..nfa import ExtendedNFA

        if isinstance(self, DFA):
            automaton = ExtendedNFA.from_dfa(self)
        else:
            automaton = self

        reversed_automaton = super(ConversionMixin, automaton).reverse()

        return ExtendedNFA(**reversed_automaton.input_parameters)

    def to_regex(self) -> str | None:
        """Convertir en expression rationnelle par élimination d'états.

        Retourner None lorsque le langage est vide.
        """
        if isinstance(self, DFA):
            gnfa = GNFA.from_dfa(self)
        else:
            gnfa = GNFA.from_nfa(self)

        return gnfa.to_regex()

    def to_gnfa(self) -> GNFA:
        """Convertir en automate fini non déterministe généralisé."""
        if isinstance(self, DFA):
            return GNFA.from_dfa(self)

        return GNFA.from_nfa(self)

    def brzozowski_minimize(self):
        """Minimiser par deux renversements et déterminisations."""
        first_reverse = self.reverse()
        first_dfa = first_reverse.to_dfa()

        second_reverse = first_dfa.reverse()

        return second_reverse.to_dfa()
