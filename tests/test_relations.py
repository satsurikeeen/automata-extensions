"""Tests des relations entre automates."""

import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def automata():
    """Construire trois automates sur le même alphabet."""
    a = ExtendedDFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={0: {"a": 1}, 1: {"a": 1}},
        initial_state=0,
        final_states={1},
    )

    b = ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={"x": {"a": "y"}, "y": {"a": "y"}},
        initial_state="x",
        final_states={"y"},
    )

    c = ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states={0},
    )

    return a, b, c


def test_language_subset(automata):
    a, _, c = automata

    assert a.language_subset(c)
    assert not c.language_subset(a)


def test_language_equals(automata):
    a, b, c = automata

    assert a.language_equals(b)
    assert not a.language_equals(c)


def test_equivalence(automata):
    a, b, c = automata

    assert a.is_equivalent(b)
    assert not a.is_equivalent(c)


def test_isomorphism(automata):
    a, b, c = automata

    assert a.is_isomorphic(b)
    assert b.is_isomorphic(a)
    assert not a.is_isomorphic(c)


def test_disjoint(automata):
    a, _, c = automata

    empty = ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states=set(),
    )

    assert a.language_disjoint(empty)
    assert not a.language_disjoint(c)


def test_product(automata):
    a, _, c = automata

    result = a.product(c)

    assert isinstance(result, ExtendedDFA)
    assert result.language_equals(a)
    assert result.states == {(0, 0), (1, 0)}
    assert result.is_complete()


def test_product_different_alphabets(automata):
    a, _, _ = automata

    b = ExtendedDFA(
        states={0},
        input_symbols={"b"},
        transitions={0: {"b": 0}},
        initial_state=0,
        final_states={0},
    )

    with pytest.raises(ValueError):
        a.product(b)


def test_prefix_closed_empty(automata):
    a, _, _ = automata

    result = a.prefix_closed_sublanguage()

    assert result.is_empty()
    assert result.is_prefix_closed()


def test_prefix_closed_universal(automata):
    _, _, c = automata

    result = c.prefix_closed_sublanguage()

    assert result.is_universal()
    assert result.is_prefix_closed()


def test_prefix_closed_sublanguage():
    a = ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {"a": 2},
            2: {"a": 2},
        },
        initial_state=0,
        final_states={0, 2},
    )

    result = a.prefix_closed_sublanguage()

    assert result.run("")
    assert not result.run("a")
    assert not result.run("aa")
    assert result.is_prefix_closed()
    assert result.language_subset(a)
