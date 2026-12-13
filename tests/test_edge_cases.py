"""Tests des cas limites des automates finis."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def dfa():
    """Automate contenant un état inaccessible."""
    return ExtendedDFA(
        states={"a", "b", "c"},
        input_symbols={"0"},
        transitions={
            "a": {"0": "b"},
            "b": {"0": "b"},
            "c": {"0": "c"},
        },
        initial_state="a",
        final_states={"b"},
    )


@pytest.fixture
def empty_dfa():
    """Automate reconnaissant le langage vide."""
    return ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states=set(),
    )


@pytest.fixture
def universal_dfa():
    """Automate reconnaissant tous les mots."""
    return ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states={0},
    )


def test_accessibility(dfa):
    assert not dfa.is_accessible()
    assert not dfa.is_coaccessible()
    assert not dfa.is_trim()


def test_reachable_states(dfa):
    assert dfa.reachable_states("a") == frozenset({"a", "b"})
    assert dfa.reachable_states("c") == frozenset({"c"})


def test_predecessors(dfa):
    assert dfa.predecessors_of("a") == frozenset()
    assert dfa.predecessors_of("b") == frozenset({"a", "b"})


def test_strongly_connected_components(dfa):
    assert dfa.strongly_connected_components() == frozenset(
        {
            frozenset({"a"}),
            frozenset({"b"}),
            frozenset({"c"}),
        }
    )


def test_cycle_from_state(dfa):
    assert dfa.has_cycle("a")
    assert dfa.has_cycle("c")


def test_trace(dfa):
    assert dfa.trace("00") == ("a", "b", "b")


def test_invalid_subautomaton(dfa):
    with pytest.raises(ValueError):
        dfa.subautomaton({"b"})

    with pytest.raises(ValueError):
        dfa.subautomaton({"a", "unknown"})


def test_empty_language(empty_dfa):
    assert empty_dfa.is_empty()
    assert not empty_dfa.is_infinite()
    assert not empty_dfa.is_universal()
    assert empty_dfa.is_prefix_closed()
    assert empty_dfa.trim().is_empty()


def test_universal_language(universal_dfa):
    assert universal_dfa.is_universal()
    assert universal_dfa.is_infinite()
    assert universal_dfa.is_minimal()
    assert universal_dfa.is_prefix_closed()


def test_minimality(dfa):
    assert not dfa.is_minimal()


def test_prefix_closed(dfa):
    assert not dfa.is_prefix_closed()


def test_incomplete_dfa():
    automaton = ExtendedDFA(
        states={0, 1},
        input_symbols={"a", "b"},
        transitions={
            0: {"a": 1},
            1: {},
        },
        initial_state=0,
        final_states={1},
        allow_partial=True,
    )

    assert not automaton.is_complete()

    completed = automaton.complete()

    assert completed.is_complete()
    assert completed == automaton
    assert not automaton.is_complete()
    assert not automaton.is_infinite()
    assert not automaton.has_cycle()


def test_dfa_to_nfa(dfa):
    nfa = dfa.to_nfa()

    assert isinstance(nfa, ExtendedNFA)
    assert nfa.is_deterministic()
    assert nfa.run("0")
    assert not nfa.run("")


def test_nfa_subautomaton():
    nfa = ExtendedNFA(
        states={0, 1, 2},
        input_symbols={"a"},
        transitions={
            0: {"": {1}},
            1: {"a": {1}},
            2: {},
        },
        initial_state=0,
        final_states={1},
    )

    trimmed = nfa.trim()

    assert trimmed.states == frozenset({0, 1})
    assert nfa.states == frozenset({0, 1, 2})
    assert trimmed.is_infinite()

    with pytest.raises(ValueError):
        nfa.subautomaton({1})


def test_epsilon_cycle():
    nfa = ExtendedNFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"": {1}},
            1: {"": {0}},
        },
        initial_state=0,
        final_states={1},
    )

    assert nfa.epsilon_closure({0}) == frozenset({0, 1})
    assert nfa.run("")
    assert nfa.has_cycle()
    assert not nfa.is_infinite()


def test_immutability(dfa):
    original_states = dfa.states
    original_transitions = dfa.transitions

    dfa.trim()
    dfa.minimize()
    dfa.complete()

    assert dfa.states == original_states
    assert dfa.transitions == original_transitions

    with pytest.raises(AttributeError):
        dfa.states = frozenset({"new"})
