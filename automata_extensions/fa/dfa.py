"""Extension des automates déterministes."""

from automata.fa.dfa import DFA

from .core import GraphMixin
from .mixins.arden import ArdenMixin
from .mixins.conversions import ConversionMixin
from .mixins.derivatives import DerivativesMixin
from .mixins.grammar import GrammarMixin
from .mixins.minimization import MinimizationMixin
from .mixins.monoid import MonoidMixin
from .mixins.morphisms import MorphismsMixin
from .mixins.operations import OperationsMixin
from .mixins.relations import RelationsMixin
from .mixins.residuals import ResidualsMixin
from .mixins.visualization import VisualizationMixin


class ExtendedDFA(
    GraphMixin,
    RelationsMixin,
    MinimizationMixin,
    ConversionMixin,
    OperationsMixin,
    VisualizationMixin,
    DerivativesMixin,
    ArdenMixin,
    GrammarMixin,
    ResidualsMixin,
    MorphismsMixin,
    MonoidMixin,
    DFA,
):
    """DFA enrichi par héritage."""

    def subautomaton(self, states):
        """Restriction induite, avec état initial obligatoire."""
        states = frozenset(states)
        if self.initial_state not in states or not states <= self.states:
            raise ValueError("Ensemble d’états invalide")
        return type(self)(
            states=states,
            input_symbols=self.input_symbols,
            transitions={
                u: {a: v for a, v in self.transitions[u].items() if v in states}
                for u in states
            },
            initial_state=self.initial_state,
            final_states=self.final_states & states,
            allow_partial=True,
        )

    def is_complete(self):
        """Vérifier la totalité des transitions."""
        return all(set(self.transitions[u]) == self.input_symbols for u in self.states)

    def complete(self):
        """Compléter via la bibliothèque originale."""
        return type(self)(**self.to_complete().input_parameters)

    def minimize(self):
        """Minimiser via la bibliothèque originale."""
        return type(self)(**self.minify().input_parameters)

    def is_minimal(self):
        """Comparer le nombre d'états à celui du DFA minimal."""
        return len(self.states) == len(self.minimize().states)

    def is_infinite(self):
        """Décider si le langage est infini."""
        return not self.isfinite()

    def is_universal(self) -> bool:
        """Vérifie si le langage reconnu est universel."""
        complement = self.complement()
        return complement.isempty()

    def is_prefix_closed(self):
        """Tester si chaque état utile est final."""
        return self.useful_states() <= self.final_states

    def to_nfa(self):
        """Convertir en NFA enrichi."""
        from .nfa import ExtendedNFA

        return ExtendedNFA(**ExtendedNFA.from_dfa(self).input_parameters)
