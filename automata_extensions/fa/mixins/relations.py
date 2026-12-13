"""Relations entre automates finis déterministes."""

from collections import deque
from typing import Self

from automata.fa.dfa import DFA


class RelationsMixin:
    """Algorithmes de comparaison des automates déterministes."""

    def language_subset(self, other: DFA) -> bool:
        """Vérifier si le langage reconnu est inclus dans celui de other."""
        return self.issubset(other)

    def language_equals(self, other: DFA) -> bool:
        """Vérifier l'égalité des langages par double inclusion."""
        return self.language_subset(other) and other.issubset(self)

    def is_equivalent(self, other: DFA) -> bool:
        """Vérifier l'équivalence de deux automates."""
        return self.language_equals(other)

    def language_disjoint(self, other: DFA) -> bool:
        """Vérifier si les deux langages sont disjoints."""
        return self.isdisjoint(other)

    def is_isomorphic(self, other: DFA) -> bool:
        """Comparer deux automates modulo renommage des états."""
        if self.input_symbols != other.input_symbols:
            return False

        if len(self.states) != len(other.states):
            return False

        if len(self.final_states) != len(other.final_states):
            return False

        mapping = {}
        inverse = {}
        queue = deque([(self.initial_state, other.initial_state)])

        while queue:
            u, v = queue.popleft()

            if u in mapping:
                if mapping[u] != v:
                    return False
                continue

            if v in inverse:
                return False

            if (u in self.final_states) != (v in other.final_states):
                return False

            mapping[u] = v
            inverse[v] = u

            for symbol in self.input_symbols:
                left = self.transitions[u]
                right = other.transitions[v]

                if (symbol in left) != (symbol in right):
                    return False

                if symbol in left:
                    queue.append((left[symbol], right[symbol]))

        # Comparer également les états inaccessibles.
        if len(mapping) != len(self.states):
            import networkx as nx

            def labeled_graph(automaton):
                graph = nx.MultiDiGraph()

                for state in automaton.states:
                    graph.add_node(
                        state,
                        initial=state == automaton.initial_state,
                        final=state in automaton.final_states,
                    )

                for source, target, symbol in automaton.iter_transitions():
                    graph.add_edge(source, target, symbol=symbol)

                return graph

            return nx.is_isomorphic(
                labeled_graph(self),
                labeled_graph(other),
                node_match=nx.algorithms.isomorphism.categorical_node_match(
                    ["initial", "final"], [False, False]
                ),
                edge_match=nx.algorithms.isomorphism.categorical_multiedge_match(
                    "symbol", None
                ),
            )

        return True

    def product(self, other: DFA) -> Self:
        """Construire le produit accessible reconnaissant l'intersection.

        Complexité : O(n * m * k), avec n et m les nombres
        d'états et k la taille de l'alphabet.
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError("Les alphabets doivent être identiques.")

        left = self.to_complete()
        right = other.to_complete()

        initial = (left.initial_state, right.initial_state)
        states = {initial}
        queue = deque([initial])
        transitions = {}
        finals = set()

        while queue:
            u, v = queue.popleft()
            current = (u, v)
            transitions[current] = {}

            if u in left.final_states and v in right.final_states:
                finals.add(current)

            for symbol in left.input_symbols:
                target = (
                    left.transitions[u][symbol],
                    right.transitions[v][symbol],
                )

                transitions[current][symbol] = target

                if target not in states:
                    states.add(target)
                    queue.append(target)

        return type(self)(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=finals,
        )

    def prefix_closed_sublanguage(self) -> Self:
        """Construire le plus grand sous-langage préfixe clos.

        Complexité : O(V + E) pour un automate déterministe.
        """
        if self.initial_state not in self.final_states:
            return type(self)(
                states={self.initial_state},
                input_symbols=self.input_symbols,
                transitions={self.initial_state: {}},
                initial_state=self.initial_state,
                final_states=set(),
                allow_partial=True,
            )

        return self.subautomaton(self.final_states).trim()
