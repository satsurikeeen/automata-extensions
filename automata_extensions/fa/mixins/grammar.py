"""Conversions entre automates et grammaires rationnelles."""

from ...grammar import DerivationTree, RegularGrammar


class GrammarMixin:
    """Fonctionnalités relatives aux grammaires."""

    def to_grammar(self) -> RegularGrammar:
        """Construire une grammaire rationnelle équivalente."""
        return RegularGrammar.from_automaton(self)

    def derivation_tree(self, word: str) -> DerivationTree:
        """Construire l'arbre de dérivation d'un mot accepté."""
        return self.to_grammar().derivation_tree(word)
