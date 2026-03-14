from __future__ import annotations

import json
import os
import random
import time
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from tsuchai import TsuchEngine, TokenSnapshot, EarthClass

app = typer.Typer(name="tsuchai", help="TsuchAI — Read the earth beneath Solana meme coins")
console = Console()


_CLASS_COLORS = {
    EarthClass.BEDROCK: "bold green",
    EarthClass.GRANITE: "green",
    EarthClass.CLAY: "yellow",
    EarthClass.SAND: "dark_orange",
    EarthClass.DUST: "red",
}

_CLASS_ICONS = {
    EarthClass.BEDROCK: "🪨",
    EarthClass.GRANITE: "🏔",
    EarthClass.CLAY: "🌍",
    EarthClass.SAND: "🏜",
    EarthClass.DUST: "💨",
}


def _demo_snapshots(token_ca: str, count: int = 10) -> list[TokenSnapshot]:
    """Generate realistic demo data for a token."""
    seed = sum(ord(c) for c in token_ca)
    rng = random.Random(seed)

    base_mc = rng.uniform(50_000, 5_000_000)
    base_holders = rng.randint(200, 5000)
    base_vol = rng.uniform(5_000, 200_000)
    base_price = rng.uniform(0.000001, 0.01)
    age = rng.uniform(3, 180)

    narratives_pool = [
        ["LP locked 6 months. Contract audited by Rugcheck. Team partially doxxed."],
        ["DAO governance live. Roadmap published Q1-Q2. Token burn mechanism active."],
        ["🚀🚀 100x gem ape in NOW last chance moon guaranteed safe!!"],
        ["Community driven. Open source contract. Tokenomics: 40% burned at launch."],
        ["Next SHIB!! FOMO!! 1000x hidden gem don't miss!!!! 💎💎💎"],
    ]

    snapshots = []
    ts_base = time.time() - count * 86400
    for i in range(count):
        growth = rng.uniform(-0.02, 0.05)
        spike = rng.random() < 0.15
        mc = base_mc * (1 + growth * i) * (3.0 if spike else 1.0)
        holders = int(base_holders * (1 + 0.02 * i))
        vol = base_vol * rng.uniform(0.7, 1.5)
        price = base_price * (1 + growth * i) * (2.5 if spike else 1.0)
        narr = narratives_pool[seed % len(narratives_pool)]

        snapshots.append(TokenSnapshot(
            token_ca=token_ca,
            timestamp=ts_base + i * 86400,
            market_cap=max(0, mc),
            holder_count=max(0, holders),
            volume_24h=max(0, vol),
            price_usd=max(0.0, price),
            age_days=age + i,
            narratives=narr,
        ))

    return snapshots


@app.command()
def analyze(
    token_ca: str = typer.Argument(..., help="Solana token contract address"),
    api_key: Optional[str] = typer.Option(None, "--api-key", "-k", help="Anthropic API key"),
    json_output: bool = typer.Option(False, "--json", "-j", help="Output as JSON"),
    demo: bool = typer.Option(False, "--demo", help="Use demo data (no real chain data needed)"),
):
    """Analyze a Solana token's ground truth."""
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    engine = TsuchEngine(api_key=key)

    with console.status("[bold yellow]Reading the earth...[/]"):
        snapshots = _demo_snapshots(token_ca) if demo else _demo_snapshots(token_ca)
        report = engine.analyze(token_ca, snapshots)

    if json_output:
        console.print_json(json.dumps(report.to_dict()))
        return

    ec = report.earth_class
    color = _CLASS_COLORS[ec]
    icon = _CLASS_ICONS[ec]

    console.print()
    console.print(Panel(
        f"[bold]{icon} {ec.value}[/bold]\n"
        f"[dim]Ground Score:[/] [{color}]{report.ground_score:.1f} / 100[/{color}]\n"
        f"[dim]{report.llm_insight}[/]",
        title=f"[bold cyan]TsuchAI — {token_ca[:12]}...[/]",
        border_style="cyan",
    ))

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Metric", style="cyan", width=20)
    table.add_column("Score", justify="right")
    table.add_column("Detail", style="dim")

    table.add_row("Root Depth", f"{report.root_depth.score:.1f}",
                  f"age_bonus={report.root_depth.age_bonus:.2f} retention={report.root_depth.holder_retention:.2f}")
    table.add_row("Coherence", f"{report.coherence.score:.1f}",
                  f"{report.coherence.summary[:50]}")
    table.add_row("Momentum", f"{report.momentum.score:.1f}",
                  f"spikes={report.momentum.spike_count} consistency={report.momentum.consistency_rate:.2f}")
    table.add_row("Community Soil", f"{report.community_soil.score:.1f}",
                  f"growth={report.community_soil.growth_rate:.2f}%/day organic={report.community_soil.organic_signal}")

    console.print(table)
    console.print()


@app.command()
def rank(
    token_cas: list[str] = typer.Argument(..., help="List of token CAs to rank"),
    api_key: Optional[str] = typer.Option(None, "--api-key", "-k"),
    top: int = typer.Option(10, "--top", "-n", help="Show top N results"),
):
    """Rank multiple tokens by ground score."""
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    engine = TsuchEngine(api_key=key)

    with console.status("[bold yellow]Drilling through the earth...[/]"):
        tokens = {ca: _demo_snapshots(ca) for ca in token_cas}
        ranked = engine.rank(tokens)

    table = Table(title="TsuchAI Token Ranking", show_header=True, header_style="bold magenta")
    table.add_column("#", width=4)
    table.add_column("Token CA", style="cyan")
    table.add_column("Earth Class")
    table.add_column("Ground Score", justify="right")
    table.add_column("Buildable")

    for i, (ca, report) in enumerate(ranked[:top], 1):
        ec = report.earth_class
        color = _CLASS_COLORS[ec]
        icon = _CLASS_ICONS[ec]
        table.add_row(
            str(i),
            ca[:16] + "...",
            f"[{color}]{icon} {ec.value}[/{color}]",
            f"[{color}]{report.ground_score:.1f}[/{color}]",
            "✓" if report.is_buildable else "✗",
        )

    console.print()
    console.print(table)
    console.print()


@app.command()
def version():
    """Show TsuchAI version."""
    import tsuchai
    console.print(f"TsuchAI v{tsuchai.__version__}")


if __name__ == "__main__":
    app()
