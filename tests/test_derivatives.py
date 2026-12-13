"""Tests des dérivées de Brzozowski."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def automaton():
    """Construire un automate reconnaissant ab*."""
    return ExtendedNFA.from_regex("ab*", input_symbols={"a", "b"}).to_dfa()


def test_derivative(automaton):
    result = automaton.derivative("a")

    assert isinstance(result, ExtendedDFA)
    assert result.run("")
    assert result.run("b")
    assert result.run("bbbb")
    assert not result.run("a")


def test_empty_derivative(automaton):
    assert automaton.derivative("b").is_empty()


def test_unknown_symbol(automaton):
    assert automaton.derivative("z").is_empty()


def test_invalid_symbol(automaton):
    with pytest.raises(ValueError):
        automaton.derivative("ab")

    with pytest.raises(ValueError):
        automaton.derivative("")


def test_word_derivative(automaton):
    result = automaton.word_derivative("abb")

    assert result.run("")
    assert result.run("bbb")
    assert not result.run("a")


def test_empty_word_derivative(automaton):
    result = automaton.word_derivative("")

    assert result.language_equals(automaton)


def test_successive_derivatives(automaton):
    result = automaton.derivative("a").derivative("b")

    assert result.language_equals(automaton.word_derivative("ab"))


def test_regex_derivative(automaton):
    regex = automaton.regex_derivative("a")

    assert regex is not None

    result = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"}).to_dfa()

    assert result.language_equals(automaton.derivative("a"))


def test_regex_word_derivative(automaton):
    regex = automaton.regex_word_derivative("abb")

    assert regex is not None

    result = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"}).to_dfa()

    assert result.language_equals(automaton.word_derivative("abb"))


def test_empty_regex_derivative(automaton):
    assert automaton.regex_derivative("b") is None


def test_nullable(automaton):
    assert not automaton.is_nullable()
    assert automaton.derivative("a").is_nullable()


def test_immutability(automaton):
    initial = automaton.initial_state
    states = automaton.states
    transitions = automaton.transitions

    automaton.derivative("a")
    automaton.word_derivative("abb")

    assert automaton.initial_state == initial
    assert automaton.states == states
    assert automaton.transitions == transitions
