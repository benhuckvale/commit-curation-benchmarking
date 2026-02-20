import typer
import subprocess
import shutil
import json
import time
from datetime import datetime, timezone
from pathlib import Path

app = typer.Typer()


@app.command()
def run(
    scenario: str = typer.Argument(..., help="Path to scenario directory"),
    tool: str = typer.Argument(..., help="Path to tool script"),
    session: str = typer.Option(..., "--session", help="Session directory (e.g. sessions/baseline)"),
):
    scenario_path = Path(scenario).resolve()
    tool_path = Path(tool).resolve()
    session_path = Path(session)

    scenario_id = scenario_path.name
    tool_name = tool_path.stem

    run_dir = (session_path / scenario_id / tool_name).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)

    # Copy scenario files into run_dir
    for item in scenario_path.iterdir():
        dest = run_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest, dirs_exist_ok=True)
        else:
            shutil.copy2(item, dest)

    # Run setup.sh in run_dir
    subprocess.run(["bash", str(run_dir / "setup.sh")], cwd=str(run_dir), check=True)

    # Record baseline commit hash (last commit made by setup)
    result = subprocess.run(
        ["git", "log", "-1", "--format=%H"],
        cwd=str(run_dir), capture_output=True, text=True, check=True,
    )
    baseline_hash = result.stdout.strip()

    # Run the tool, timing it
    start = time.monotonic()
    tool_result = subprocess.run(["bash", str(tool_path)], cwd=str(run_dir))
    duration_ms = int((time.monotonic() - start) * 1000)

    # Write meta.json
    meta = {
        "session_id": session_path.name,
        "scenario_id": scenario_id,
        "tool": tool_name,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "duration_ms": duration_ms,
        "exit_code": tool_result.returncode,
        "baseline_commit": baseline_hash,
        "token_input": None,
        "token_output": None,
    }
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    typer.echo(f"Run complete: {run_dir}")
    typer.echo(f"  exit_code={tool_result.returncode}, duration_ms={duration_ms}")


if __name__ == "__main__":
    app()
