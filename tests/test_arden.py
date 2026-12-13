"""Tests du lemme d'Arden et des systèmes rationnels."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.fa.mixins.arden import (
    regex_concat,
    regex_star,
    regex_union,
    solve_arden,
    solve_system,
)


def test_regex_union():
    assert regex_union(None, "a") == "a"
    assert regex_union("a", None) == "a"
    assert regex_union("a", "a") == "a"
    assert regex_union("a", "b") == "(a|b)"


def test_regex_concat():
    assert regex_concat(None, "a") is None
    assert regex_concat("a", None) is None
    assert regex_concat("", "a") == "a"
    assert regex_concat("a", "") == "a"
    assert regex_concat("a", "b") == "(a)(b)"


def test_regex_star():
    assert regex_star(None) == ""
    assert regex_star("") == ""
    assert regex_star("a") == "(a)*"


def test_arden():
    regex = solve_arden("a", "b")

    result = ExtendedNFA.from_regex(regex)

    assert result.run("b")
    assert result.run("ab")
    assert result.run("aaab")
    assert not result.run("a")
    assert not result.run("")


def test_arden_empty():
    assert solve_arden(None, "b") == "b"
    assert solve_arden("a", None) is None


def test_arden_epsilon():
    assert solve_arden("", "b") == "b"


def test_solve_system():
    coefficients = [
        ["a", "b"],
        [None, "c"],
    ]

    constants = [None, ""]

    solutions = solve_system(coefficients, constants)

    result = ExtendedNFA.from_regex(solutions[0])

    assert result.run("b")
    assert result.run("aaab")
    assert result.run("abccc")
    assert not result.run("a")
    assert not result.run("")


def test_invalid_system():
    with pytest.raises(ValueError):
        solve_system([["a", "b"]], [""])


def test_empty_system():
    assert solve_system([], []) == ()


@pytest.mark.parametrize(
    "regex",
    [
        "ab",
        "a*",
        "a(b|a)*",
        "(ab)*",
        "(a|b)*abb",
        "",
    ],
)
def test_conversion_arden(regex):
    automaton = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"}).to_dfa()

    result = automaton.to_regex_arden()

    assert result is not None

    reconstructed = ExtendedNFA.from_regex(
        result,
        input_symbols={"a", "b"},
    ).to_dfa()

    assert reconstructed.language_equals(automaton)


def test_empty_language_arden():
    automaton = ExtendedDFA(
        states={0},
        input_symbols={"a"},
        transitions={0: {"a": 0}},
        initial_state=0,
        final_states=set(),
    )

    assert automaton.to_regex_arden() is None


def test_rational_system():
    automaton = ExtendedDFA(
        states={0, 1},
        input_symbols={"a", "b"},
        transitions={
            0: {"a": 0, "b": 1},
            1: {},
        },
        initial_state=0,
        final_states={1},
        allow_partial=True,
    )

    states, coefficients, constants = automaton.rational_system()

    assert states == (0, 1)
    assert coefficients == (
        ("a", "b"),
        (None, None),
    )
    assert constants == (None, "")


def test_system_immutability():
    coefficients = [["a"]]
    constants = ["b"]

    solve_system(coefficients, constants)

    assert coefficients == [["a"]]
    assert constants == ["b"]


def test_regex_union_epsilon():
    assert regex_union("", "a") == "(a)?"
    assert regex_union("a", "") == "(a)?"
    assert regex_union("", "") == ""

    result = ExtendedNFA.from_regex(regex_union("", "a"))

    assert result.run("")
    assert result.run("a")
    assert not result.run("aa")
