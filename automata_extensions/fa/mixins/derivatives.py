"""Dérivées de Brzozowski des langages rationnels."""

from typing import Self


class DerivativesMixin:
    """Calcul des dérivées et des langages résiduels."""

    def derivative(self, symbol: str) -> Self:
        """Calculer la dérivée du langage par une lettre."""
        if len(symbol) != 1:
            raise ValueError("Une seule lettre est attendue.")

        return self.left_quotient_word(symbol)

    def word_derivative(self, word: str) -> Self:
        """Calculer la dérivée du langage par un mot."""
        return self.left_quotient_word(word)

    def regex_derivative(self, symbol: str) -> str | None:
        """Retourner la dérivée sous forme d'expression rationnelle."""
        derived = self.derivative(symbol)

        return derived.to_regex()

    def regex_word_derivative(self, word: str) -> str | None:
        """Retourner la dérivée par un mot sous forme rationnelle."""
        derived = self.word_derivative(word)

        return derived.to_regex()

    def is_nullable(self) -> bool:
        """Vérifier si le langage contient le mot vide."""
        return self.initial_state in self.final_states
