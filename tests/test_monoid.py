"""Tests du monoïde syntaxique."""

from dataclasses import FrozenInstanceError

import pytest

from automata_extensions.fa import ExtendedNFA


@pytest.fixture
def monoid():
    """Construire le monoïde du langage (aa)*."""
    automaton = ExtendedNFA.from_regex("(aa)*").to_dfa()

    return automaton.syntactic_monoid()


def test_cardinality(monoid):
    assert len(monoid) == 2


def test_identity(monoid):
    assert monoid.transformation("") == monoid.identity

    for element in monoid.elements:
        assert monoid.multiply(element, monoid.identity) == element

        assert monoid.multiply(monoid.identity, element) == element


def test_transformations(monoid):
    assert monoid.transformation("aa") == monoid.identity

    assert monoid.transformation("a") != monoid.identity


def test_equivalence(monoid):
    assert monoid.equivalent("a", "aaa")
    assert monoid.equivalent("", "aaaa")
    assert not monoid.equivalent("a", "aa")


def test_closure(monoid):
    for first in monoid.elements:
        for second in monoid.elements:
            assert monoid.multiply(first, second) in monoid.elements


def test_associativity(monoid):
    for a in monoid.elements:
        for b in monoid.elements:
            for c in monoid.elements:
                assert monoid.multiply(monoid.multiply(a, b), c) == monoid.multiply(
                    a, monoid.multiply(b, c)
                )


def test_multiplication_table(monoid):
    table = monoid.multiplication_table()

    assert len(table) == 2
    assert all(len(row) == 2 for row in table)


def test_invalid_symbol(monoid):
    with pytest.raises(ValueError):
        monoid.transformation("b")


def test_invalid_element(monoid):
    with pytest.raises(ValueError):
        monoid.multiply((99,), monoid.identity)

    with pytest.raises(ValueError):
        monoid.multiply(monoid.identity, (99,))


def test_universal_language():
    automaton = ExtendedNFA.from_regex("a*").to_dfa()

    assert len(automaton.syntactic_monoid()) == 1


def test_noncommutative_monoid():
    automaton = ExtendedNFA.from_regex("ab", input_symbols={"a", "b"}).to_dfa()

    monoid = automaton.syntactic_monoid()

    assert not monoid.equivalent("ab", "ba")

    assert monoid.multiply(
        monoid.transformation("a"),
        monoid.transformation("b"),
    ) == monoid.transformation("ab")


def test_immutability(monoid):
    with pytest.raises(FrozenInstanceError):
        monoid.elements = frozenset()
