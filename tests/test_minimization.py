"""Tests des classes d'équivalence et des états distinguables."""

import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def automaton():
    """Automate possédant deux états équivalents."""
    return ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a", "b"},
        transitions={
            0: {"a": 1, "b": 2},
            1: {"a": 1, "b": 1},
            2: {"a": 2, "b": 2},
        },
        initial_state=0,
        final_states={1, 2},
    )


def test_equivalence_classes(automaton):
    assert automaton.equivalence_classes() == frozenset(
        {
            frozenset({0}),
            frozenset({1, 2}),
        }
    )


def test_distinguishable_states(automaton):
    assert automaton.distinguishable_states() == frozenset(
        {
            frozenset({0, 1}),
            frozenset({0, 2}),
        }
    )


def test_minimal_automaton(automaton):
    minimal = automaton.minimize()

    assert len(minimal.states) == 2
    assert len(minimal.equivalence_classes()) == 2
    assert len(minimal.distinguishable_states()) == 1


def test_empty_language():
    automaton = ExtendedDFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {"a": 0},
        },
        initial_state=0,
        final_states=set(),
    )

    assert automaton.equivalence_classes() == frozenset({frozenset({0, 1})})

    assert not automaton.distinguishable_states()


def test_partial_automaton():
    automaton = ExtendedDFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {},
        },
        initial_state=0,
        final_states={1},
        allow_partial=True,
    )

    assert automaton.equivalence_classes() == frozenset(
        {
            frozenset({0}),
            frozenset({1}),
        }
    )


def test_partition_refinement():
    automaton = ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {"a": 2},
            2: {"a": 2},
        },
        initial_state=0,
        final_states={2},
    )

    assert len(automaton.equivalence_classes()) == 3
    assert len(automaton.distinguishable_states()) == 3


def test_immutability(automaton):
    states = automaton.states
    transitions = automaton.transitions

    automaton.equivalence_classes()
    automaton.distinguishable_states()

    assert automaton.states == states
    assert automaton.transitions == transitions
