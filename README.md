# Automata Extensions

Extension pédagogique de automata-lib 9.2.0 pour les automates finis et les langages rationnels. Héritage multiple par mixins, sans modification de la bibliothèque originale. Les transformations construisent de nouveaux automates.

## Installation (Ubuntu, Python 3.12+)

Pour les exports SVG/PDF : `sudo apt install graphviz`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m pip install pytest pytest-cov ruff
python -m pytest
ruff check automata_extensions tests
```

## Exemple

```python
from automata_extensions.fa import ExtendedNFA
a = ExtendedNFA.from_regex("ab*", input_symbols={"a", "b"}).to_dfa()
assert a.run("abb")
assert not a.run("ba")
print(a.accessible_states())
print(a.minimize().to_regex_arden())
print(a.myhill_nerode_index())  # 3
a.export_svg("automate.svg")
```

![Automate minimal](docs/figures/exemple_minimal.svg)

## Architecture et objectifs

- **1–9 — `core.py`** : `dfs, dfs_recursive, bfs, accessible_states, is_accessible, coaccessible_states, is_coaccessible, useful_states, trim, is_trim`. Parcours de graphe et intersection ; O(n+e).
- **10–18 — `core.py, dfa.py, nfa.py`** : `strongly_connected_components, has_cycle, is_empty, is_infinite, run, trace, reachable_states, predecessors_of`. SCC et cycles O(n+e) ; lecture DFA O(m) ; NFA dépend des ensembles actifs ; infinitude NFA via déterminisation.
- **19–22 — `dfa.py, nfa.py`** : `subautomaton, is_complete, complete, complement (héritée)`. Restriction des arcs ; complétion O(nk).
- **23–28 — `relations.py`** : `product, language_subset, language_equals, is_isomorphic, is_prefix_closed, prefix_closed_sublanguage`. Produit accessible O(n1 n2 k) ; isomorphisme avec états inaccessibles via NetworkX, coût potentiellement exponentiel.
- **29–32 — `minimization.py, dfa.py`** : `distinguishable_states, equivalence_classes, is_minimal, minimize`. Raffinement itératif O(kn²) opérations de signature hors coût de hachage ; couples O(n²). Minimisation déléguée.
- **33–38 — `nfa.py, conversions.py, dfa.py`** : `is_deterministic, epsilon_closure, to_dfa, reverse, remove_epsilon, is_universal`. Fermeture O(n+e) ; déterminisation jusqu’à 2^n états ; renversement O(n+e).
- **39–41 — `conversions.py, visualization.py`** : `to_gnfa, to_regex, export_dot, export_svg, export_pdf, export_tikz`. Élimination : taille regex potentiellement exponentielle ; DOT O(n+e) hors échappement ; rendu Graphviz externe.
- **42–48 — `operations.py`** : `language_union, language_intersection, language_difference, concatenate, star, left_quotient_word, right_quotient_word`. Opérations de produit O(n1 n2 k) avant minimisation ; concaténation et étoile via NFA ; quotient gauche par lecture du mot.
- **49–54 — `derivatives.py, conversions.py, arden.py`** : `derivative, word_derivative, brzozowski_minimize, from_regex, to_dfa, to_regex, to_regex_arden`. Dérivées sémantiques par quotient (objectif 49 partiel) ; double déterminisation potentiellement exponentielle ; Arden O(n³) opérations rationnelles.
- **55–56 — `grammar/grammar.py`** : `to_grammar, to_nfa, derive, derivation_tree`. Correspondance états/règles O(n+e) ; recherche sur au plus n(m+1) configurations, avec copie des chemins.
- **57–58 — `arden.py`** : `solve_arden, solve_system`. X=AX+B : plus petite solution A*B, unique si epsilon absent de A ; élimination cubique hors taille des expressions.
- **59–60 — `residuals.py`** : `language_quotients, residual_automaton, myhill_nerode_class, myhill_nerode_index`. DFA minimal complet puis BFS O(nk) hors minimisation ; un représentant par quotient.
- **61–62 — `morphisms.py, monoid.py`** : `is_morphism_to, quotient_by, syntactic_monoid`. Projection O(nk) ; monoïde de M transformations : O(Mkn), M ≤ n^n ; table O(M²n).

## Validation

Dernier résultat communiqué : 164 tests réussis, couverture 96 %, Ruff sans erreur (Python 3.12.3).

## Limites

Les dérivées sont calculées par quotients, et non par récurrence syntaxique sur une expression. La trace d’un mot rejeté peut lever une exception. La compilation TikZ et certains symboles spéciaux des regex restent à vérifier. Le résiduel est déterministe complet. Le typage n’est pas exhaustif. Les tests ne constituent pas une preuve de conformité intégrale.

## Licence et attribution

Dépendance : [automata-lib](https://github.com/caleb531/automata), sous licence MIT. Voir `LICENSE-automata-lib.txt` pour sa notice originale.
