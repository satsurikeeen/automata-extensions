"""Extension des automates non déterministes."""

from collections.abc import Hashable, Iterable
from typing import Self

from automata.fa.nfa import NFA

from .core import GraphMixin
from .mixins.conversions import ConversionMixin
from .mixins.grammar import GrammarMixin
from .mixins.visualization import VisualizationMixin


class ExtendedNFA(
    GraphMixin,
    ConversionMixin,
    VisualizationMixin,
    GrammarMixin,
    NFA,
):
    """NFA enrichi par héritage."""

    def subautomaton(self, states):
        """Restriction induite avec conservation de l'état initial."""
        states = frozenset(states)
        if self.initial_state not in states or not states <= self.states:
            raise ValueError("Ensemble d’états invalide")
        return type(self)(
            states=states,
            input_symbols=self.input_symbols,
            transitions={
                u: {
                    a: vs & states
                    for a, vs in self.transitions.get(u, {}).items()
                    if vs & states
                }
                for u in states
            },
            initial_state=self.initial_state,
            final_states=self.final_states & states,
        )

    def epsilon_closure(
        self,
        states: Hashable | Iterable[Hashable],
    ) -> frozenset[Hashable]:
        """Calculer la fermeture epsilon d'un ou plusieurs états."""
        if isinstance(states, Hashable) and states in self.states:
            seen = {states}
        elif isinstance(states, (str, bytes)):
            raise ValueError("État inconnu.")
        elif isinstance(states, Iterable):
            seen = set(states)
        else:
            raise ValueError("État inconnu.")

        if not seen <= self.states:
            raise ValueError("Ensemble d'états invalide.")

        stack = list(seen)

        while stack:
            state = stack.pop()

            for target in self.transitions.get(state, {}).get("", ()):
                if target not in seen:
                    seen.add(target)
                    stack.append(target)

        return frozenset(seen)

    def is_deterministic(self):
        """Absence de transitions epsilon et de choix multiples."""
        return all(
            a != "" and len(vs) <= 1
            for ts in self.transitions.values()
            for a, vs in ts.items()
        )

    def to_dfa(self):
        """Déterminiser sans minimisation automatique."""
        from .dfa import ExtendedDFA

        return ExtendedDFA.from_nfa(self, minify=False)

    def is_infinite(self):
        """Décider via la déterminisation."""
        return self.to_dfa().is_infinite()

    def remove_epsilon(self) -> Self:
        """Supprimer les transitions epsilon sans modifier le langage."""
        automaton = self.eliminate_lambda()

        return type(self)(**automaton.input_parameters)

    @classmethod
    def from_regex(
        cls,
        regex: str,
        *,
        input_symbols: set[str] | None = None,
    ) -> Self:
        """Construire un NFA à partir d'une expression rationnelle."""
        automaton = NFA.from_regex(
            regex,
            input_symbols=input_symbols,
        )

        return cls(**automaton.input_parameters)
