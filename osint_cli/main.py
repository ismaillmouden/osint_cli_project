import typer
import asyncio
import json
from pathlib import Path
from rich import print as rprint
from typing import Optional

from .config import LAST_INVESTIGATION
from .models.investigation import Investigation
from .core.claim_analyzer import ClaimAnalyzer
from .core.timeline_tracer import TimelineTracer
from .core.domain_intel import DomainIntel
from .core.media_forensics import MediaForensics
from .core.network_analysis import NetworkAnalysis
from .core.scoring import ScoringEngine
from .core.report_generator import ReportGenerator
from .utils.logger import logger

app = typer.Typer(help="Local OSINT CLI - News Claim Verification Tool")

@app.command()
def investigate(
    text: Optional[str] = typer.Option(None, "--text", help="News claim text"),
    url: Optional[str] = typer.Option(None, "--url", help="Article URL"),
    image: Optional[Path] = typer.Option(None, "--image", exists=True, help="Image path")
):
    """Full investigation: claim + timeline + domain + media + propagation."""
    claim_text = text or "No claim provided"
    if url:
        # Simple fallback: use URL as claim (real impl would scrape)
        claim_text = f"Claim from {url}"

    analyzer = ClaimAnalyzer()
    analysis = analyzer.analyze(claim_text)

    # Async parts
    async def run_async():
        tracer = TimelineTracer()
        timeline = await tracer.trace(claim_text)
        domain = DomainIntel()
        domain_data = await domain.analyze(url.split("/")[2]) if url else {}
        return timeline, domain_data

    timeline, domain_data = asyncio.run(run_async())

    media_findings = None
    if image:
        mf = MediaForensics()
        media_findings = mf.analyze(image)

    network = NetworkAnalysis()
    prop = network.analyze(claim_text)

    earliest = timeline[0].source if timeline else None

    inv = Investigation(
        claim=claim_text,
        url=url,
        image_path=str(image) if image else None,
        entities=analysis["entities"],
        earliest_source=earliest,
        timeline=timeline,
        domain_intel=domain_data,
        media_findings=media_findings,
        propagation=prop,
    )

    score, just, conf = ScoringEngine.compute(inv)
    inv.score = score
    inv.justification = just
    inv.confidence = conf

    # Save
    LAST_INVESTIGATION.write_text(inv.model_dump_json(indent=2))

    ReportGenerator.print(inv)
    rprint(f"[green]JSON saved to {LAST_INVESTIGATION}[/green]")

@app.command()
def domain(domain: str):
    """Domain intelligence only."""
    async def run():
        d = DomainIntel()
        data = await d.analyze(domain)
        rprint(data)
    asyncio.run(run())

@app.command()
def media(image: Path):
    """Media forensics only."""
    mf = MediaForensics()
    findings = mf.analyze(image)
    rprint(findings)

@app.command()
def trace(keyword: str):
    """Timeline trace only."""
    async def run():
        t = TimelineTracer()
        timeline = await t.trace(keyword)
        for entry in timeline:
            rprint(entry)
    asyncio.run(run())

@app.command()
def export(format: str = typer.Option("json", "--format", help="json or txt")):
    """Export last investigation."""
    if not LAST_INVESTIGATION.exists():
        typer.echo("No investigation found. Run 'osint investigate' first.")
        raise typer.Exit(1)
    data = json.loads(LAST_INVESTIGATION.read_text())
    if format == "json":
        typer.echo(json.dumps(data, indent=2))
    else:
        typer.echo("TXT export not implemented in v1.")

if __name__ == "__main__":
    app()