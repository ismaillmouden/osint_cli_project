from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from ..models.investigation import Investigation

console = Console()

class ReportGenerator:
    @staticmethod
    def print(investigation: Investigation):
        console.print(Panel(f"[bold blue]CLAIM SUMMARY[/bold blue]\n{investigation.claim}", title="OSINT Report"))
        
        console.print("\n[bold]ENTITIES[/bold]")
        console.print(", ".join(investigation.entities) or "None")

        console.print(f"\n[bold]EARLIEST SOURCE[/bold]: {investigation.earliest_source or 'N/A'}")

        # Timeline table
        table = Table(title="TIMELINE")
        table.add_column("Date", style="dim")
        table.add_column("Source")
        table.add_column("URL")
        for entry in investigation.timeline[:8]:
            table.add_row(entry.date or "N/A", entry.source[:40], entry.url[:50])
        console.print(table)

        if investigation.domain_intel:
            console.print(f"\n[bold]DOMAIN ANALYSIS[/bold]: Age {investigation.domain_intel.whois_age_days} days")

        if investigation.media_findings:
            console.print(f"\n[bold]MEDIA FINDINGS[/bold]: pHash {investigation.media_findings.perceptual_hash[:20]}...")

        console.print(f"\n[bold]PROPAGATION SUMMARY[/bold]: {investigation.propagation.earliest_poster} | {investigation.propagation.total_mentions} mentions")

        console.print(Panel(f"[bold green]FINAL SCORE: {investigation.score}/100[/bold green]\n{investigation.justification}", title="CREDIBILITY"))
        console.print(f"[bold]CONFIDENCE LEVEL[/bold]: {investigation.confidence}")