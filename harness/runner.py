import typer
import subprocess
import shutil
import tempfile
from pathlib import Path

app = typer.Typer()

@app.command()
def run(scenario: str, tool: str):
    scenario_path = Path(scenario).resolve()
    tool_path = Path(tool).resolve()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        shutil.copytree(scenario_path, tmp_path / "scenario")
        subprocess.run(["bash", str(tmp_path / "scenario/setup.sh")], cwd=tmp_path)

        subprocess.run(["bash", str(tool_path)], cwd=tmp_path)

        typer.echo("Run complete. Implement metrics collection next.")

if __name__ == "__main__":
    app()