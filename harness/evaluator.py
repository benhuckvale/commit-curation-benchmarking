import typer
import subprocess
import json
from pathlib import Path

app = typer.Typer()


def get_added_lines(diff_output: str) -> str:
    """Extract only addition lines (starting with +, not +++) from a unified diff."""
    lines = []
    for line in diff_output.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            lines.append(line[1:])  # strip leading '+'
    return "\n".join(lines)


def score_run(run_dir: Path, meta: dict, scenarios_root: Path) -> dict:
    scenario_id = meta["scenario_id"]
    baseline = meta["baseline_commit"]

    # Get all commits after the baseline setup commit
    result = subprocess.run(
        ["git", "log", f"{baseline}..HEAD", "--format=%H"],
        cwd=str(run_dir), capture_output=True, text=True, check=True,
    )
    commit_hashes = [h for h in result.stdout.strip().splitlines() if h]
    # git log returns newest-first; reverse to chronological order
    commit_hashes = list(reversed(commit_hashes))

    # For each commit, collect its subject and added lines from the diff
    commits = []
    for h in commit_hashes:
        show_result = subprocess.run(
            ["git", "show", h],
            cwd=str(run_dir), capture_output=True, text=True, check=True,
        )
        added_lines = get_added_lines(show_result.stdout)

        subject_result = subprocess.run(
            ["git", "log", "-1", "--format=%s", h],
            cwd=str(run_dir), capture_output=True, text=True, check=True,
        )
        commits.append({
            "hash": h,
            "subject": subject_result.stdout.strip(),
            "added_lines": added_lines,
        })

    # Load spec
    spec_path = scenarios_root / scenario_id / "spec.json"
    spec = json.loads(spec_path.read_text())
    intended_commits = spec["intended_commits"]
    expected_count = spec["expected_commit_count"]

    # Build match set: (actual_idx, intended_idx) where all line_matchers appear in added lines
    match_set = []
    for ai, commit in enumerate(commits):
        for ii, intended in enumerate(intended_commits):
            if all(m in commit["added_lines"] for m in intended["line_matchers"]):
                match_set.append((ai, ii))

    # Count matches per actual/intended index
    actual_match_counts: dict[int, int] = {}
    intended_match_counts: dict[int, int] = {}
    for ai, ii in match_set:
        actual_match_counts[ai] = actual_match_counts.get(ai, 0) + 1
        intended_match_counts[ii] = intended_match_counts.get(ii, 0) + 1

    # Correctly covered: strict 1-to-1 pairing
    correctly_covered = sum(
        1 for ai, ii in match_set
        if actual_match_counts.get(ai, 0) == 1 and intended_match_counts.get(ii, 0) == 1
    )

    total_intended = len(intended_commits)
    coverage = correctly_covered / total_intended if total_intended > 0 else 0.0

    # Spurious: actual commits matching zero intended commits
    matched_actuals = {ai for ai, _ in match_set}
    spurious_count = sum(1 for ai in range(len(commits)) if ai not in matched_actuals)

    actual_count = len(commits)
    commit_count_delta = actual_count - expected_count

    match_details = [
        {
            "actual_hash": commits[ai]["hash"][:8],
            "actual_subject": commits[ai]["subject"],
            "intended_id": intended_commits[ii]["id"],
        }
        for ai, ii in match_set
    ]

    return {
        "scenario_id": scenario_id,
        "tool": meta["tool"],
        "coverage": coverage,
        "spurious_count": spurious_count,
        "commit_count_delta": commit_count_delta,
        "intended_count": total_intended,
        "actual_count": actual_count,
        "duration_ms": meta["duration_ms"],
        "token_input": meta.get("token_input"),
        "match_details": match_details,
    }


@app.command()
def evaluate(session_dir: str = typer.Argument(..., help="Session directory to evaluate")):
    session_path = Path(session_dir)
    scenarios_root = Path("scenarios")

    if not session_path.is_dir():
        typer.echo(f"Error: {session_dir} is not a directory", err=True)
        raise typer.Exit(1)

    runs = []
    for scenario_dir in sorted(session_path.iterdir()):
        if not scenario_dir.is_dir():
            continue
        for tool_dir in sorted(scenario_dir.iterdir()):
            if not tool_dir.is_dir():
                continue
            meta_path = tool_dir / "meta.json"
            if not meta_path.exists():
                continue
            meta = json.loads(meta_path.read_text())
            typer.echo(f"Scoring {scenario_dir.name}/{tool_dir.name}...")
            try:
                result = score_run(tool_dir, meta, scenarios_root)
                runs.append(result)
                typer.echo(f"  coverage={result['coverage']:.2f}, spurious={result['spurious_count']}")
            except Exception as e:
                typer.echo(f"  Error: {e}", err=True)

    eval_data = {
        "session_id": session_path.name,
        "runs": runs,
    }
    eval_path = session_path / "eval.json"
    eval_path.write_text(json.dumps(eval_data, indent=2) + "\n")
    typer.echo(f"Written: {eval_path}")


if __name__ == "__main__":
    app()
