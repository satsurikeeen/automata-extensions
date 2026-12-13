"""Tests des grammaires et des arbres de dérivation."""

from dataclasses import FrozenInstanceError

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import (
    DerivationTree,
    Production,
    RegularGrammar,
)


@pytest.fixture
def grammar():
    """Construire une grammaire reconnaissant ab*."""
    return RegularGrammar(
        nonterminals=frozenset({"S", "A"}),
        terminals=frozenset({"a", "b"}),
        start_symbol="S",
        productions=frozenset(
            {
                Production("S", "a", "A"),
                Production("A", "b", "A"),
                Production("A"),
            }
        ),
    )


def test_grammar_to_nfa(grammar):
    result = grammar.to_nfa()

    assert isinstance(result, ExtendedNFA)
    assert result.run("a")
    assert result.run("abb")
    assert not result.run("")
    assert not result.run("ba")


def test_grammar_to_dfa(grammar):
    result = grammar.to_dfa()

    assert isinstance(result, ExtendedDFA)
    assert result.run("abbb")
    assert not result.run("b")


@pytest.mark.parametrize("regex", ["ab", "a*", "(ab)*", "a(b|a)*", ""])
def test_dfa_roundtrip(regex):
    original = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"}).to_dfa()

    result = original.to_grammar().to_dfa()

    assert result.language_equals(original)


def test_nfa_roundtrip():
    original = ExtendedNFA.from_regex("a(b|a)*")

    result = original.to_grammar().to_nfa()

    assert result.to_dfa().language_equals(original.to_dfa())


def test_terminal_production():
    grammar = RegularGrammar(
        nonterminals=frozenset({"S"}),
        terminals=frozenset({"a"}),
        start_symbol="S",
        productions=frozenset(
            {
                Production("S", "a"),
            }
        ),
    )

    result = grammar.to_nfa()

    assert result.run("a")
    assert not result.run("")
    assert not result.run("aa")


def test_derivation(grammar):
    result = grammar.derive("abb")

    assert result == (
        Production("S", "a", "A"),
        Production("A", "b", "A"),
        Production("A", "b", "A"),
        Production("A"),
    )


def test_rejected_word(grammar):
    with pytest.raises(ValueError):
        grammar.derive("ba")


def test_derivation_tree(grammar):
    tree = grammar.derivation_tree("abb")

    assert isinstance(tree, DerivationTree)
    assert tree.label == "S"
    assert tree.children[0].label == "a"
    assert tree.children[1].label == "A"


def test_tree_dot(grammar):
    result = grammar.derivation_tree("abb").to_dot()

    assert "digraph DerivationTree" in result
    assert 'label="S"' in result
    assert 'label="ε"' in result
    assert "->" in result


def test_automaton_tree():
    automaton = ExtendedNFA.from_regex("ab").to_dfa()

    assert isinstance(
        automaton.derivation_tree("ab"),
        DerivationTree,
    )


def test_epsilon_cycle():
    grammar = RegularGrammar(
        nonterminals=frozenset({"S"}),
        terminals=frozenset({"a"}),
        start_symbol="S",
        productions=frozenset(
            {
                Production("S", "", "S"),
                Production("S", "a"),
            }
        ),
    )

    assert grammar.derive("a")

    with pytest.raises(ValueError):
        grammar.derive("aa")


def test_invalid_start():
    with pytest.raises(ValueError):
        RegularGrammar(
            nonterminals=frozenset({"S"}),
            terminals=frozenset({"a"}),
            start_symbol="X",
            productions=frozenset(),
        )


def test_immutability(grammar):
    with pytest.raises(FrozenInstanceError):
        grammar.start_symbol = "X"


def test_empty_word():
    grammar = RegularGrammar(
        nonterminals=frozenset({"S"}),
        terminals=frozenset({"a"}),
        start_symbol="S",
        productions=frozenset({Production("S")}),
    )

    assert grammar.to_nfa().run("")
    assert grammar.derivation_tree("").children[0].label == "ε"
