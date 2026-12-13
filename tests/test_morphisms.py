"""Tests des morphismes et des automates quotients."""

import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def automaton():
    """Construire un DFA avec deux états équivalents."""
    return ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {"a": 2},
            2: {"a": 1},
        },
        initial_state=0,
        final_states={1, 2},
    )


def test_quotient(automaton):
    mapping = {0: "S", 1: "A", 2: "A"}
    result = automaton.quotient_by(mapping)

    assert len(result.states) == 2
    assert result.language_equals(automaton)
    assert result.initial_state == "S"


def test_valid_morphism(automaton):
    mapping = {0: "S", 1: "A", 2: "A"}
    result = automaton.quotient_by(mapping)

    assert automaton.is_morphism_to(result, mapping)


def test_identity_morphism(automaton):
    mapping = {state: state for state in automaton.states}

    assert automaton.is_morphism_to(automaton, mapping)


def test_invalid_morphism(automaton):
    assert not automaton.is_morphism_to(automaton, {0: 0, 1: 1})

    assert not automaton.is_morphism_to(automaton, {0: 0, 1: 1, 2: 99})

    assert not automaton.is_morphism_to(automaton, {0: 1, 1: 1, 2: 2})


def test_incomplete_mapping(automaton):
    with pytest.raises(ValueError):
        automaton.quotient_by({0: "S"})


def test_incompatible_final_states(automaton):
    with pytest.raises(ValueError, match="finaux"):
        automaton.quotient_by(
            {
                0: "S",
                1: "S",
                2: "A",
            }
        )


def test_incompatible_transitions():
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

    with pytest.raises(ValueError, match="Transitions"):
        automaton.quotient_by(
            {
                0: "S",
                1: "S",
                2: "A",
            }
        )


def test_immutability(automaton):
    states = automaton.states
    transitions = automaton.transitions

    automaton.quotient_by({0: "S", 1: "A", 2: "A"})

    assert automaton.states == states
    assert automaton.transitions == transitions
