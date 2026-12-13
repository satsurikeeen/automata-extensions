"""Tests des conversions et transformations."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def automaton():
    """Automate reconnaissant uniquement le mot ab."""
    return ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a", "b"},
        transitions={
            0: {"a": 1},
            1: {"b": 2},
            2: {},
        },
        initial_state=0,
        final_states={2},
        allow_partial=True,
    )


def test_reverse_dfa(automaton):
    result = automaton.reverse()

    assert isinstance(result, ExtendedNFA)
    assert result.run("ba")
    assert not result.run("ab")
    assert not result.run("")


def test_double_reverse(automaton):
    result = automaton.reverse().reverse()

    assert result.to_dfa().language_equals(automaton)


def test_remove_epsilon():
    nfa = ExtendedNFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"": {1}},
            1: {"a": {1}},
        },
        initial_state=0,
        final_states={1},
    )

    result = nfa.remove_epsilon()

    assert isinstance(result, ExtendedNFA)

    assert all("" not in transitions for transitions in result.transitions.values())

    assert result.to_dfa().language_equals(nfa.to_dfa())
    assert "" in nfa.transitions[0]


def test_from_regex():
    result = ExtendedNFA.from_regex("a(b|a)*")

    assert isinstance(result, ExtendedNFA)
    assert result.run("a")
    assert result.run("aba")
    assert result.run("abb")
    assert not result.run("")
    assert not result.run("ba")


def test_to_regex(automaton):
    regex = automaton.to_regex()

    assert isinstance(regex, str)

    reconstructed = ExtendedNFA.from_regex(
        regex,
        input_symbols=set(automaton.input_symbols),
    )

    assert reconstructed.to_dfa().language_equals(automaton)


def test_nfa_to_regex():
    nfa = ExtendedNFA.from_regex("a*")

    regex = nfa.to_regex()

    reconstructed = ExtendedNFA.from_regex(regex)

    assert reconstructed.to_dfa().language_equals(nfa.to_dfa())


def test_to_gnfa(automaton):
    gnfa = automaton.to_gnfa()

    assert gnfa.to_regex() == automaton.to_regex()


def test_nfa_to_gnfa():
    nfa = ExtendedNFA.from_regex("ab")

    assert nfa.to_gnfa().to_regex() is not None


def test_brzozowski_minimize(automaton):
    result = automaton.brzozowski_minimize()

    assert isinstance(result, ExtendedDFA)
    assert result.language_equals(automaton)
    assert len(result.states) == len(automaton.minimize().states)


def test_empty_language_regex():
    automaton = ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states=set(),
    )

    assert automaton.to_regex() is None
