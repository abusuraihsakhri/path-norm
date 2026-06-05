"""
formatter.py
Render normalized results to the terminal (rich) or as a markdown table.
"""

from typing import Optional

try:
    from rich.console import Console
    from rich.table import Table
    from rich import box
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


console = Console() if RICH_AVAILABLE else None


CONFIDENCE_COLORS = {
    "high": "green",
    "moderate": "yellow",
    "low": "red",
}


def _confidence_badge(level: str) -> str:
    """Return a colored confidence label for rich output."""
    color = CONFIDENCE_COLORS.get(level, "white")
    return f"[{color}]{level.upper()}[/{color}]"


def print_rich(result: dict) -> None:
    """Print a single normalization result using rich formatting."""
    if not RICH_AVAILABLE:
        print(format_plain(result))
        return

    console.print()
    console.rule("[bold]Pathology Terminology Normalizer[/bold]")
    console.print(f"\n[dim]Input:[/dim] {result.get('input', '')}\n")

    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("Original Fragment", style="dim", min_width=20)
    table.add_column("Normalized Term", style="bold white", min_width=25)
    table.add_column("Confidence", justify="center", min_width=10)
    table.add_column("Ambiguous", justify="center", min_width=10)
    table.add_column("Notes", min_width=30)

    for item in result.get("normalized_terms", []):
        ambig = "[red]Yes[/red]" if item.get("ambiguous") else "[green]No[/green]"
        table.add_row(
            item.get("original_fragment", ""),
            item.get("normalized", ""),
            _confidence_badge(item.get("confidence", "")),
            ambig,
            item.get("notes") or "",
        )

    console.print(table)

    overall = result.get("overall_confidence", "")
    console.print(
        f"\nOverall Confidence: {_confidence_badge(overall)}"
    )

    flags = result.get("flags", [])
    if flags:
        console.print("\n[bold yellow]⚠ Flags:[/bold yellow]")
        for flag in flags:
            console.print(f"  • {flag}")

    console.print()


def format_markdown(result: dict) -> str:
    """Render a normalization result as a markdown table string."""
    lines = []
    lines.append(f"## Pathology Terminology Normalization\n")
    lines.append(f"**Input:** {result.get('input', '')}\n")
    lines.append(
        "| Original Fragment | Normalized Term | Confidence | Ambiguous | Notes |"
    )
    lines.append("|---|---|---|---|---|")

    for item in result.get("normalized_terms", []):
        ambig = "Yes" if item.get("ambiguous") else "No"
        notes = (item.get("notes") or "").replace("|", "\\|")
        lines.append(
            f"| {item.get('original_fragment', '')} "
            f"| {item.get('normalized', '')} "
            f"| {item.get('confidence', '').upper()} "
            f"| {ambig} "
            f"| {notes} |"
        )

    lines.append(
        f"\n**Overall Confidence:** {result.get('overall_confidence', '').upper()}"
    )

    flags = result.get("flags", [])
    if flags:
        lines.append("\n**Flags:**")
        for flag in flags:
            lines.append(f"- {flag}")

    return "\n".join(lines)


def format_plain(result: dict) -> str:
    """Render a normalization result as plain text (fallback if rich unavailable)."""
    lines = [
        "=== Pathology Terminology Normalizer ===",
        f"Input: {result.get('input', '')}",
        "",
    ]
    for item in result.get("normalized_terms", []):
        ambig = "Yes" if item.get("ambiguous") else "No"
        lines.append(f"  Fragment : {item.get('original_fragment', '')}")
        lines.append(f"  Normalized: {item.get('normalized', '')}")
        lines.append(f"  Confidence: {item.get('confidence', '').upper()}")
        lines.append(f"  Ambiguous : {ambig}")
        if item.get("notes"):
            lines.append(f"  Notes     : {item['notes']}")
        lines.append("")

    lines.append(
        f"Overall Confidence: {result.get('overall_confidence', '').upper()}"
    )
    flags = result.get("flags", [])
    if flags:
        lines.append("Flags:")
        for flag in flags:
            lines.append(f"  - {flag}")

    return "\n".join(lines)
