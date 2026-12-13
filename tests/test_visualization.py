"""Tests de visualisation et d'export."""

import shutil

import pytest

from automata_extensions.fa import ExtendedNFA


@pytest.fixture
def automaton():
    """Construire un automate reconnaissant ab."""
    return ExtendedNFA.from_regex("ab").to_dfa()


def test_to_dot(automaton):
    result = automaton.to_dot()

    assert "digraph Automaton" in result
    assert "rankdir=LR" in result
    assert "doublecircle" in result
    assert "start ->" in result
    assert 'label="a"' in result
    assert 'label="b"' in result


def test_export_dot(automaton, tmp_path):
    path = tmp_path / "automaton.dot"

    assert automaton.export_dot(path) == path
    assert path.read_text(encoding="utf-8") == automaton.to_dot()


@pytest.mark.skipif(
    shutil.which("dot") is None,
    reason="Graphviz non installé",
)
def test_export_svg(automaton, tmp_path):
    path = tmp_path / "automaton.svg"

    assert automaton.export_svg(path) == path
    assert "<svg" in path.read_text(encoding="utf-8")


@pytest.mark.skipif(
    shutil.which("dot") is None,
    reason="Graphviz non installé",
)
def test_export_pdf(automaton, tmp_path):
    path = tmp_path / "automaton.pdf"

    assert automaton.export_pdf(path) == path
    assert path.read_bytes().startswith(b"%PDF")


def test_to_tikz(automaton):
    result = automaton.to_tikz()

    assert r"\begin{tikzpicture}" in result
    assert r"\end{tikzpicture}" in result
    assert "initial" in result
    assert "accepting" in result


def test_export_tikz(automaton, tmp_path):
    path = tmp_path / "automaton.tex"

    assert automaton.export_tikz(path) == path
    assert path.read_text(encoding="utf-8") == automaton.to_tikz()


def test_epsilon_visualization():
    automaton = ExtendedNFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"": {1}},
            1: {"a": {1}},
        },
        initial_state=0,
        final_states={1},
    )

    assert "ε" in automaton.to_dot()
    assert r"\varepsilon" in automaton.to_tikz()
    assert "loop above" in automaton.to_tikz()


def test_escape_latex(automaton):
    assert automaton._escape_latex("q_1") == r"q\_1"
    assert automaton._escape_latex("50%") == r"50\%"


def test_missing_graphviz(automaton, tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda _: None)

    with pytest.raises(RuntimeError, match="Graphviz"):
        automaton.export_svg(tmp_path / "automaton.svg")
