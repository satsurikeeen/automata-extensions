"""Grammaires rationnelles et arbres de dérivation."""

from __future__ import annotations

import json
from collections import deque
from collections.abc import Hashable
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Production:
    """Production d'une grammaire linéaire à droite."""

    source: Hashable
    terminal: str = ""
    target: Hashable | None = None


@dataclass(frozen=True)
class DerivationTree:
    """Arbre immuable associé à une dérivation."""

    label: str
    children: tuple[DerivationTree, ...] = ()

    def to_dot(self) -> str:
        """Produire une représentation DOT de l'arbre."""
        lines = ["digraph DerivationTree {"]
        counter = 0

        def visit(node: DerivationTree) -> int:
            nonlocal counter

            index = counter
            counter += 1

            label = json.dumps(node.label, ensure_ascii=False)
            lines.append(f"    n{index} [label={label}];")

            for child in node.children:
                child_index = visit(child)
                lines.append(f"    n{index} -> n{child_index};")

            return index

        visit(self)
        lines.append("}")

        return "\n".join(lines)


@dataclass(frozen=True)
class RegularGrammar:
    """Grammaire rationnelle linéaire à droite."""

    nonterminals: frozenset[Hashable]
    terminals: frozenset[str]
    start_symbol: Hashable
    productions: frozenset[Production]

    def __post_init__(self) -> None:
        """Normaliser et vérifier les éléments de la grammaire."""
        for name in ("nonterminals", "terminals", "productions"):
            object.__setattr__(self, name, frozenset(getattr(self, name)))

        if self.start_symbol not in self.nonterminals:
            raise ValueError("Axiome invalide.")

        if None in self.nonterminals:
            raise ValueError("Non-terminal None interdit.")

        if any(len(s) != 1 for s in self.terminals):
            raise ValueError("Terminal invalide.")

        for rule in self.productions:
            if rule.source not in self.nonterminals:
                raise ValueError("Source invalide.")

            if rule.target is not None and rule.target not in self.nonterminals:
                raise ValueError("Cible invalide.")

            if rule.terminal and rule.terminal not in self.terminals:
                raise ValueError("Terminal inconnu.")

    @classmethod
    def from_automaton(cls, automaton) -> Self:
        """Construire une grammaire à partir d'un automate."""
        productions = {
            Production(source, symbol, target)
            for source, target, symbol in automaton.iter_transitions()
        }

        productions.update(Production(state) for state in automaton.final_states)

        return cls(
            nonterminals=frozenset(automaton.states),
            terminals=frozenset(automaton.input_symbols),
            start_symbol=automaton.initial_state,
            productions=frozenset(productions),
        )

    def to_nfa(self):
        """Construire un NFA équivalent à la grammaire."""
        from ..fa.nfa import ExtendedNFA

        states = set(self.nonterminals)
        final_states = set()

        sink = "__grammar_final__"

        while sink in states:
            sink += "_"

        transitions = {state: {} for state in states}

        for rule in self.productions:
            if rule.target is None:
                if not rule.terminal:
                    final_states.add(rule.source)
                    continue

                states.add(sink)
                transitions.setdefault(sink, {})
                final_states.add(sink)
                target = sink
            else:
                target = rule.target

            transitions[rule.source].setdefault(rule.terminal, set()).add(target)

        return ExtendedNFA(
            states=states,
            input_symbols=self.terminals,
            transitions=transitions,
            initial_state=self.start_symbol,
            final_states=final_states,
        )

    def to_dfa(self):
        """Construire un DFA équivalent à la grammaire."""
        return self.to_nfa().to_dfa()

    def derive(self, word: str) -> tuple[Production, ...]:
        """Trouver une dérivation produisant le mot demandé."""
        queue = deque([(self.start_symbol, 0, ())])

        visited = set()

        rules = {state: [] for state in self.nonterminals}

        for rule in sorted(self.productions, key=repr):
            rules[rule.source].append(rule)

        while queue:
            state, position, path = queue.popleft()

            if (state, position) in visited:
                continue

            visited.add((state, position))

            for rule in rules[state]:
                if not word.startswith(rule.terminal, position):
                    continue

                next_position = position + len(rule.terminal)

                next_path = path + (rule,)

                if rule.target is None:
                    if next_position == len(word):
                        return next_path
                else:
                    queue.append(
                        (
                            rule.target,
                            next_position,
                            next_path,
                        )
                    )

        raise ValueError("Le mot ne peut pas être dérivé.")

    def derivation_tree(self, word: str) -> DerivationTree:
        """Construire l'arbre d'une dérivation du mot."""
        path = self.derive(word)
        tree = None

        for rule in reversed(path):
            children = []

            if rule.terminal:
                children.append(DerivationTree(rule.terminal))

            if tree is not None:
                children.append(tree)

            if not children:
                children.append(DerivationTree("ε"))

            tree = DerivationTree(str(rule.source), tuple(children))

        assert tree is not None

        return tree
