"""Visualisation et export des automates finis."""

import json
import shutil
import subprocess
from pathlib import Path


class VisualizationMixin:
    """Représentation graphique des automates."""

    def to_dot(self) -> str:
        """Produire une représentation au format DOT."""
        states = sorted(self.states, key=repr)

        identifiers = {state: f"q{index}" for index, state in enumerate(states)}

        lines = [
            "digraph Automaton {",
            "    rankdir=LR;",
            '    start [shape=point, label=""];',
        ]

        for state in states:
            identifier = identifiers[state]
            label = json.dumps(str(state), ensure_ascii=False)

            shape = "doublecircle" if state in self.final_states else "circle"

            lines.append(f"    {identifier} [label={label}, shape={shape}];")

        initial = identifiers[self.initial_state]
        lines.append(f"    start -> {initial};")

        edges = {}

        for source, target, symbol in self.iter_transitions():
            pair = (identifiers[source], identifiers[target])
            edges.setdefault(pair, set()).add(symbol or "ε")

        for (source, target), symbols in sorted(edges.items()):
            label = json.dumps(
                ", ".join(sorted(symbols)),
                ensure_ascii=False,
            )

            lines.append(f"    {source} -> {target} [label={label}];")

        lines.append("}")

        return "\n".join(lines)

    def export_dot(self, path: str | Path) -> Path:
        """Enregistrer la représentation DOT dans un fichier."""
        destination = Path(path)
        destination.write_text(self.to_dot(), encoding="utf-8")

        return destination

    def _export_graphviz(
        self,
        path: str | Path,
        output_format: str,
    ) -> Path:
        """Exporter un graphe avec Graphviz."""
        executable = shutil.which("dot")

        if executable is None:
            raise RuntimeError("Graphviz doit être installé.")

        destination = Path(path)

        subprocess.run(
            [
                executable,
                f"-T{output_format}",
                "-o",
                str(destination),
            ],
            input=self.to_dot(),
            text=True,
            encoding="utf-8",
            check=True,
            capture_output=True,
        )

        return destination

    def export_svg(self, path: str | Path) -> Path:
        """Exporter l'automate au format SVG."""
        return self._export_graphviz(path, "svg")

    def export_pdf(self, path: str | Path) -> Path:
        """Exporter l'automate au format PDF."""
        return self._export_graphviz(path, "pdf")

    @staticmethod
    def _escape_latex(value: str) -> str:
        """Protéger les caractères spéciaux de LaTeX."""
        replacements = {
            "\\": r"\textbackslash{}",
            "_": r"\_",
            "%": r"\%",
            "&": r"\&",
            "#": r"\#",
            "$": r"\$",
            "{": r"\{",
            "}": r"\}",
            "^": r"\textasciicircum{}",
            "~": r"\textasciitilde{}",
        }

        return "".join(replacements.get(char, char) for char in value)

    def to_tikz(self) -> str:
        """Produire une représentation TikZ compatible LaTeX."""
        states = sorted(self.states, key=repr)

        identifiers = {state: f"q{index}" for index, state in enumerate(states)}

        lines = [
            r"\begin{tikzpicture}[->,>=stealth,auto]",
        ]

        for index, state in enumerate(states):
            options = ["state"]

            if state == self.initial_state:
                options.append("initial")

            if state in self.final_states:
                options.append("accepting")

            identifier = identifiers[state]
            label = self._escape_latex(str(state))
            position = f"({index % 4 * 3},{-(index // 4) * 3})"

            lines.append(
                rf"\node[{','.join(options)}] "
                rf"({identifier}) at {position} {{{label}}};"
            )

        edges = {}

        for source, target, symbol in self.iter_transitions():
            pair = (identifiers[source], identifiers[target])
            edges.setdefault(pair, set()).add(symbol)

        for (source, target), symbols in sorted(edges.items()):
            label = ", ".join(
                self._escape_latex(symbol) if symbol else r"$\varepsilon$"
                for symbol in sorted(symbols)
            )

            if source == target:
                option = "[loop above]"
            elif (target, source) in edges:
                option = "[bend left]"
            else:
                option = ""

            lines.append(
                rf"\path ({source}) edge{option} "
                rf"node {{{label}}} ({target});"
            )

        lines.append(r"\end{tikzpicture}")

        return "\n".join(lines)

    def export_tikz(self, path: str | Path) -> Path:
        """Enregistrer la représentation TikZ."""
        destination = Path(path)
        destination.write_text(
            self.to_tikz(),
            encoding="utf-8",
        )

        return destination
