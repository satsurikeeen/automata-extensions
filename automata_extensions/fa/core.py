"""Algorithmes communs aux automates finis, sans mutation."""

from collections import deque
from collections.abc import Hashable
from typing import FrozenSet

import networkx as nx


class GraphMixin:
    """Vue orientée des transitions, y compris epsilon."""

    def graph(self) -> nx.DiGraph:
        """Construire le graphe des états en O(V+E)."""
        g = nx.DiGraph()
        g.add_nodes_from(self.states)
        g.add_edges_from((u, v) for u, v, _ in self.iter_transitions())
        return g

    def dfs(self, start: Hashable = None) -> FrozenSet[Hashable]:
        """Parcours en profondeur itératif."""
        g = self.graph()
        stack = [self.initial_state if start is None else start]
        seen = set()
        while stack:
            u = stack.pop()
            if u not in seen:
                seen.add(u)
                stack.extend(g[u])
        return frozenset(seen)

    def dfs_recursive(self, start=None):
        """Parcours en profondeur récursif."""
        g, seen = self.graph(), set()

        def visit(u):
            if u not in seen:
                seen.add(u)
                for v in g[u]:
                    visit(v)

        visit(self.initial_state if start is None else start)
        return frozenset(seen)

    def bfs(self, start=None):
        """Parcours en largeur avec une file."""
        g = self.graph()
        q = deque([self.initial_state if start is None else start])
        seen = set(q)
        while q:
            for v in g[q.popleft()]:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        return frozenset(seen)

    def accessible_states(self):
        """États atteignables depuis l'état initial."""
        return self.dfs()

    def coaccessible_states(self):
        """États depuis lesquels un état final est atteignable."""
        g = self.graph().reverse()
        seen = set(self.final_states)
        q = list(seen)
        while q:
            for v in g[q.pop()]:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        return frozenset(seen)

    def useful_states(self):
        """Intersection des états accessibles et coaccessibles."""
        return self.accessible_states() & self.coaccessible_states()

    def is_accessible(self, state: Hashable | None = None) -> bool:
        """Tester l'accessibilité d'un état ou de tout l'automate."""
        accessible = self.accessible_states()

        if state is None:
            return accessible == self.states

        return state in accessible

    def is_coaccessible(self, state: Hashable | None = None) -> bool:
        """Tester la coaccessibilité d'un état ou de tout l'automate."""
        coaccessible = self.coaccessible_states()

        if state is None:
            return coaccessible == self.states

        return state in coaccessible

    def is_trim(self):
        """Tous les états sont-ils utiles ?"""
        return self.useful_states() == self.states

    def reachable_states(self, state):
        """États atteignables depuis state."""
        return self.dfs(state)

    def predecessors_of(self, state):
        """Prédécesseurs directs de state."""
        return frozenset(self.graph().predecessors(state))

    def strongly_connected_components(self):
        """Composantes fortement connexes via NetworkX."""
        return frozenset(map(frozenset, nx.strongly_connected_components(self.graph())))

    def has_cycle(self, start=None):
        """Détecter un cycle, éventuellement depuis start."""
        g = self.graph()
        if start is not None:
            g = g.subgraph(self.dfs(start))
        return not nx.is_directed_acyclic_graph(g)

    def is_empty(self):
        """Décider si le langage est vide."""
        return not bool(self.accessible_states() & self.final_states)

    def run(self, word: str):
        """Reconnaître un mot."""
        return self.accepts_input(word)

    def trace(self, word: str):
        """Trace de lecture ; lève une exception si le mot est rejeté."""
        return tuple(self.read_input_stepwise(word))

    def trim(self):
        """Émonder l'automate en conservant son langage."""
        useful = self.useful_states()

        if useful:
            return self.subautomaton(useful)

        parameters = dict(self.input_parameters)

        parameters.update(
            states={self.initial_state},
            transitions={self.initial_state: {}},
            final_states=set(),
        )

        if "allow_partial" in parameters:
            parameters["allow_partial"] = True

        return type(self)(**parameters)
