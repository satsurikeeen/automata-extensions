import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def d():
    return ExtendedDFA(
        states={"a", "b", "c"},
        input_symbols={"0"},
        transitions={"a": {"0": "b"}, "b": {"0": "b"}, "c": {"0": "c"}},
        initial_state="a",
        final_states={"b"},
    )


@pytest.mark.parametrize(
    "method",
    [
        "dfs",
        "dfs_recursive",
        "bfs",
        "accessible_states",
        "coaccessible_states",
        "useful_states",
    ],
)
def test_states(d, method):
    assert getattr(d, method)() == {"a", "b"}


def test_trim(d):
    assert d.trim().states == {"a", "b"}
    assert len(d.states) == 3
    assert d.trim().is_trim()


def test_language(d):
    assert d.run("0") and not d.run("")
    assert d.has_cycle() and d.is_infinite() and not d.is_empty()
    assert d.is_complete() and not d.is_universal()
    assert d.minimize() == d


def test_nfa():
    n = ExtendedNFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={0: {"": {1}}, 1: {"a": {1}}},
        initial_state=0,
        final_states={1},
    )
    assert n.epsilon_closure({0}) == {0, 1}
    assert n.dfs() == {0, 1}
    assert n.to_dfa().accepts_input("aaa")
    assert not n.is_deterministic()
