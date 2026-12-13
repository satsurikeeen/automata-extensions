"""Tests complémentaires de conformité au cahier des charges."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def automaton():
    """Construire un automate avec un état inaccessible."""
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


def test_state_accessibility(automaton):
    assert automaton.is_accessible("q0")
    assert automaton.is_accessible("q1")
    assert not automaton.is_accessible("q2")


def test_state_coaccessibility(automaton):
    assert automaton.is_coaccessible("q0")
    assert automaton.is_coaccessible("q1")
    assert not automaton.is_coaccessible("q2")


def test_unknown_state(automaton):
    assert not automaton.is_accessible("unknown")
    assert not automaton.is_coaccessible("unknown")


def test_trim_empty_dfa():
    automaton = ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states=set(),
    )

    result = automaton.trim()

    assert result.states == frozenset({0})
    assert result.transitions[0] == {}
    assert result.is_empty()
    assert automaton.transitions[0] == {"a": 0}


def test_trim_empty_nfa():
    automaton = ExtendedNFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": {0}}},
        initial_state=0,
        final_states=set(),
    )

    result = automaton.trim()

    assert result.states == frozenset({0})
    assert result.transitions[0] == {}
    assert result.is_empty()


@pytest.fixture
def nfa():
    """Construire un NFA avec des transitions epsilon."""
    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q2"}},
            "q2": {"a": {"q2"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_epsilon_single_state(nfa):
    assert nfa.epsilon_closure("q0") == frozenset({"q0", "q1", "q2"})


def test_epsilon_multiple_states(nfa):
    assert nfa.epsilon_closure({"q1", "q2"}) == frozenset({"q1", "q2"})


def test_epsilon_empty_set(nfa):
    assert nfa.epsilon_closure(set()) == frozenset()


def test_epsilon_unknown_state(nfa):
    with pytest.raises(ValueError):
        nfa.epsilon_closure("unknown")


def test_epsilon_invalid_set(nfa):
    with pytest.raises(ValueError):
        nfa.epsilon_closure({"q0", "unknown"})


def test_epsilon_integer_state():
    automaton = ExtendedNFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={0: {"": {1}}},
        initial_state=0,
        final_states={1},
    )

    assert automaton.epsilon_closure(0) == frozenset({0, 1})
