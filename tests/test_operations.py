"""Tests des opérations sur les langages rationnels."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def automata():
    """Construire deux automates reconnaissant a et b."""
    a = ExtendedNFA.from_regex("a", input_symbols={"a", "b"}).to_dfa()

    b = ExtendedNFA.from_regex("b", input_symbols={"a", "b"}).to_dfa()

    return a, b


def test_union(automata):
    a, b = automata
    result = a.language_union(b)

    assert isinstance(result, ExtendedDFA)
    assert result.run("a")
    assert result.run("b")
    assert not result.run("ab")
    assert not result.run("")


def test_intersection(automata):
    a, b = automata

    assert a.language_intersection(b).is_empty()
    assert a.language_intersection(a).language_equals(a)


def test_difference(automata):
    a, b = automata

    assert a.language_difference(b).language_equals(a)
    assert a.language_difference(a).is_empty()


def test_concatenation(automata):
    a, b = automata
    result = a.concatenate(b)

    assert isinstance(result, ExtendedNFA)
    assert result.run("ab")
    assert not result.run("ba")
    assert not result.run("a")
    assert not result.run("")


def test_star(automata):
    a, _ = automata
    result = a.star()

    assert isinstance(result, ExtendedNFA)
    assert result.run("")
    assert result.run("a")
    assert result.run("aaaa")
    assert not result.run("b")


def test_left_quotient():
    automaton = ExtendedNFA.from_regex("abc").to_dfa()
    result = automaton.left_quotient_word("a")

    assert result.run("bc")
    assert not result.run("abc")
    assert not result.run("")


def test_right_quotient():
    automaton = ExtendedNFA.from_regex("abc").to_dfa()
    result = automaton.right_quotient_word("c")

    assert result.run("ab")
    assert not result.run("abc")
    assert not result.run("")


def test_empty_word_quotients(automata):
    a, _ = automata

    assert a.left_quotient_word("").language_equals(a)
    assert a.right_quotient_word("").language_equals(a)


def test_unknown_symbol(automata):
    a, _ = automata

    assert a.left_quotient_word("z").is_empty()
    assert a.right_quotient_word("z").is_empty()


def test_rejected_quotients(automata):
    a, _ = automata

    assert a.left_quotient_word("b").is_empty()
    assert a.right_quotient_word("b").is_empty()


def test_immutability(automata):
    a, b = automata

    states = a.states
    transitions = a.transitions
    initial = a.initial_state
    finals = a.final_states

    a.language_union(b)
    a.language_intersection(b)
    a.language_difference(b)
    a.concatenate(b)
    a.star()
    a.left_quotient_word("a")
    a.right_quotient_word("a")

    assert a.states == states
    assert a.transitions == transitions
    assert a.initial_state == initial
    assert a.final_states == finals
