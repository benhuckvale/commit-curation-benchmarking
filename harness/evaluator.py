import typer
import json
from pathlib import Path

app = typer.Typer()

@app.command()
def evaluate(result_dir: str):
    typer.echo("Evaluation not yet implemented.")
    typer.echo("Next step: compute cohesion, purity, and green-history metrics.")

if __name__ == "__main__":
    app()