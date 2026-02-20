import typer
import json
from pathlib import Path
from typing import Optional

app = typer.Typer()


def coverage_color(coverage: Optional[float]) -> str:
    if coverage is None:
        return "#cccccc"
    if coverage >= 0.9:
        return "#4caf50"
    if coverage >= 0.5:
        return "#ff9800"
    return "#f44336"


def generate_html(all_evals: list[dict]) -> str:
    all_tools = sorted({run["tool"] for ev in all_evals for run in ev["runs"]})
    all_scenarios = sorted({run["scenario_id"] for ev in all_evals for run in ev["runs"]})

    # Summary matrix: last-written value wins when session+tool+scenario repeats
    matrix: dict[tuple[str, str], float] = {}
    for ev in all_evals:
        for run in ev["runs"]:
            matrix[(run["tool"], run["scenario_id"])] = run["coverage"]

    parts = ["""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Commit Curation Benchmark Report</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 2rem; color: #333; }
  h1 { font-size: 1.5rem; }
  h2 { font-size: 1.2rem; margin-top: 2rem; }
  h3 { font-size: 1rem; margin-top: 1.5rem; color: #555; }
  table { border-collapse: collapse; margin-top: 0.75rem; }
  th, td { border: 1px solid #ddd; padding: 0.45rem 0.75rem; text-align: left; white-space: nowrap; }
  th { background: #f5f5f5; font-weight: 600; }
  .cov { text-align: center; font-weight: 700; color: #fff; }
  .not-run { text-align: center; color: #999; }
</style>
</head>
<body>
<h1>Commit Curation Benchmark Report</h1>"""]

    # Summary matrix
    parts.append("<h2>Coverage Summary</h2>")
    parts.append("<table>")
    parts.append("<tr><th>Tool</th>" + "".join(f"<th>{s}</th>" for s in all_scenarios) + "</tr>")
    for tool in all_tools:
        cells = []
        for scenario in all_scenarios:
            cov = matrix.get((tool, scenario))
            if cov is None:
                cells.append('<td class="not-run">—</td>')
            else:
                bg = coverage_color(cov)
                cells.append(f'<td class="cov" style="background:{bg}">{cov*100:.0f}%</td>')
        parts.append(f"<tr><td>{tool}</td>{''.join(cells)}</tr>")
    parts.append("</table>")

    # Per-session detail tables
    parts.append("<h2>Detailed Results</h2>")
    for ev in all_evals:
        parts.append(f"<h3>Session: {ev['session_id']}</h3>")
        parts.append("<table>")
        parts.append(
            "<tr><th>Tool</th><th>Scenario</th><th>Coverage</th>"
            "<th>Spurious</th><th>Δ Commits</th>"
            "<th>Intended</th><th>Actual</th>"
            "<th>Duration (ms)</th><th>Token In</th></tr>"
        )
        for run in ev["runs"]:
            cov = run["coverage"]
            bg = coverage_color(cov)
            token_in = run["token_input"] if run["token_input"] is not None else "—"
            delta = run["commit_count_delta"]
            delta_str = f"+{delta}" if delta > 0 else str(delta)
            parts.append(
                f'<tr>'
                f'<td>{run["tool"]}</td>'
                f'<td>{run["scenario_id"]}</td>'
                f'<td class="cov" style="background:{bg}">{cov*100:.0f}%</td>'
                f'<td>{run["spurious_count"]}</td>'
                f'<td>{delta_str}</td>'
                f'<td>{run["intended_count"]}</td>'
                f'<td>{run["actual_count"]}</td>'
                f'<td>{run["duration_ms"]}</td>'
                f'<td>{token_in}</td>'
                f'</tr>'
            )
        parts.append("</table>")

    parts.append("</body>\n</html>")
    return "\n".join(parts)


@app.command()
def report(
    sessions: str = typer.Option("sessions", "--sessions", help="Sessions root directory"),
    out: str = typer.Option("report_site/index.html", "--out", help="Output HTML file"),
):
    sessions_path = Path(sessions)
    out_path = Path(out)

    all_evals = []
    for session_dir in sorted(sessions_path.iterdir()):
        if not session_dir.is_dir():
            continue
        eval_path = session_dir / "eval.json"
        if not eval_path.exists():
            continue
        ev = json.loads(eval_path.read_text())
        all_evals.append(ev)
        typer.echo(f"Loaded: {eval_path}")

    if not all_evals:
        typer.echo("No eval.json files found.", err=True)
        raise typer.Exit(1)

    html = generate_html(all_evals)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html)
    typer.echo(f"Report written: {out_path}")


if __name__ == "__main__":
    app()
