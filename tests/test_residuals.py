"""Tests des quotients et classes de Myhill-Nerode."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def automaton():
    """Construire un automate reconnaissant ab*."""
    return ExtendedNFA.from_regex("ab*", input_symbols={"a", "b"}).to_dfa()


def test_residual_automaton(automaton):
    result = automaton.residual_automaton()

    assert isinstance(result, ExtendedDFA)
    assert result.language_equals(automaton)
    assert result.is_complete()
    assert result.initial_state == ""


def test_residual_states(automaton):
    result = automaton.residual_automaton()

    assert result.states == frozenset({"", "a", "b"})


def test_myhill_nerode_index(automaton):
    assert automaton.myhill_nerode_index() == 3


def test_myhill_nerode_class(automaton):
    assert automaton.myhill_nerode_class("") == ""
    assert automaton.myhill_nerode_class("a") == "a"
    assert automaton.myhill_nerode_class("abb") == "a"
    assert automaton.myhill_nerode_class("ba") == "b"


def test_equivalent_words(automaton):
    assert automaton.myhill_nerode_equivalent("a", "abbb")

    assert automaton.myhill_nerode_equivalent("b", "ba")


def test_distinct_words(automaton):
    assert not automaton.myhill_nerode_equivalent("", "a")

    assert not automaton.myhill_nerode_equivalent("a", "b")


def test_unknown_symbol(automaton):
    with pytest.raises(ValueError):
        automaton.myhill_nerode_class("c")


def test_language_quotients(automaton):
    quotients = dict(automaton.language_quotients())

    assert len(quotients) == 3

    assert quotients[""].language_equals(automaton)

    assert quotients["a"].run("")
    assert quotients["a"].run("bbb")
    assert not quotients["a"].run("a")

    assert quotients["b"].is_empty()


def test_distinct_quotients(automaton):
    quotients = automaton.language_quotients()

    for i, (_, first) in enumerate(quotients):
        for _, second in quotients[i + 1 :]:
            assert not first.language_equals(second)


def test_empty_language():
    automaton = ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states=set(),
    )

    assert automaton.myhill_nerode_index() == 1
    assert automaton.residual_automaton().is_empty()


def test_universal_language():
    automaton = ExtendedNFA.from_regex("(a|b)*").to_dfa()

    assert automaton.myhill_nerode_index() == 1
    assert automaton.residual_automaton().is_universal()


def test_immutability(automaton):
    states = automaton.states
    transitions = automaton.transitions

    automaton.residual_automaton()
    automaton.language_quotients()

    assert automaton.states == states
    assert automaton.transitions == transitions
