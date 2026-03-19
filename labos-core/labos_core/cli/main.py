"""
LabOS CLI — Main entry point

Usage:
    labos init          Initialize LabOS workspace
    labos session       Manage research sessions
    labos agent         Interact with agents directly
    labos quest         View and manage quest boards
    labos analyze       Analyze a paper (PDF or ArXiv)
    labos reproduce     Attempt to reproduce a paper's code
    labos status        Show system status
    labos digest        Generate daily research digest
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown

console = Console()


@click.group()
@click.version_option(version="1.0.0", prog_name="labos")
def cli() -> None:
    """LabOS — Research Industrial Operating System"""
    pass


@cli.command()
def init() -> None:
    """Initialize LabOS workspace."""
    console.print(Panel(
        "[bold cyan]LabOS v1.0.0[/bold cyan]\n"
        "[italic]Research Industrial Operating System — OpenClaw Parasite Edition[/italic]\n\n"
        "Core Philosophy:\n"
        "\"AI is exoskeleton, humans are the brain.\n"
        " Mediocrity doesn't deserve research.\n"
        " LabOS only amplifies true genius.\"",
        title="🚀 Initializing LabOS",
        border_style="cyan",
    ))

    # Create workspace directories
    dirs = [
        ".zeroclaw/workspace/skills/dr-reed",
        ".zeroclaw/workspace/skills/rick",
        ".zeroclaw/workspace/skills/zoe",
        ".zeroclaw/workspace/skills/alex",
        "data/dvi",
        "data/human_gas",
        "sandbox",
        "sessions",
    ]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)

    console.print("\n[green]✅ Workspace initialized![/green]")
    console.print("\n[yellow]Agents available:[/yellow]")
    console.print("  🎓 Dr. Reed — The Mentor (Gatekeeper & Orchestrator)")
    console.print("  🔭 Rick — The Scout (Frontier Intelligence)")
    console.print("  🔬 Zoe — The Analyst (Paper Deconstruction)")
    console.print("  🔧 Alex — The Engineer (Code Reproduction)")
    console.print("\n[bold]Run [cyan]labos session start[/cyan] to begin a research session.[/bold]")


@cli.command()
@click.option("--name", "-n", default="default", help="Session name")
@click.option("--conference", "-c", default="", help="Target conference")
def session(name: str, conference: str) -> None:
    """Start a new research session."""
    from labos_core.protocol.mii import MiiProtocol, SessionMessage, MessageType
    from labos_core.agents.dr_reed import DrReed
    from labos_core.agents.rick import Rick
    from labos_core.agents.zoe import Zoe
    from labos_core.agents.alex import Alex

    protocol = MiiProtocol()
    room = protocol.create_session(name)

    # Register agents
    dr_reed = DrReed(session=room)
    rick = Rick()
    zoe = Zoe()
    alex = Alex()

    protocol.register_agent_global("dr-reed", {"role": "The Mentor"})
    protocol.register_agent_global("rick", {"role": "The Scout"})
    protocol.register_agent_global("zoe", {"role": "The Analyst"})
    protocol.register_agent_global("alex", {"role": "The Engineer"})

    for agent_name in ["dr-reed", "rick", "zoe", "alex"]:
        protocol.assign_agent_to_session(room.session_id, agent_name)

    console.print(Panel(
        f"[bold]Session:[/bold] {name}\n"
        f"[bold]ID:[/bold] {room.session_id}\n"
        f"[bold]Conference:[/bold] {conference or 'Not specified'}\n\n"
        "Agents online: Dr. Reed 🎓, Rick 🔭, Zoe 🔬, Alex 🔧\n\n"
        "Type your research proposal or 'quit' to exit.",
        title="🔬 LabOS Research Session",
        border_style="green",
    ))

    # Interactive loop
    while True:
        try:
            user_input = console.input("\n[bold blue]You> [/bold blue]")
            if user_input.lower() in ("quit", "exit", "q"):
                console.print("[yellow]Session ended.[/yellow]")
                break

            if not user_input.strip():
                continue

            # Send to Dr. Reed
            msg = SessionMessage(
                type=MessageType.PROPOSAL,
                sender="user",
                content=user_input,
            )

            response = asyncio.run(dr_reed.handle_message(msg))
            if response:
                console.print(f"\n[bold green]Dr. Reed>[/bold green]")
                console.print(Markdown(response.content))

        except KeyboardInterrupt:
            console.print("\n[yellow]Session ended.[/yellow]")
            break
        except EOFError:
            break


@cli.command()
@click.argument("source")
@click.option("--tool", "-t", default="three_layer_analysis", help="Analysis tool to use")
def analyze(source: str, tool: str) -> None:
    """Analyze a paper (PDF path or ArXiv URL)."""
    from labos_core.agents.zoe import Zoe

    zoe = Zoe()
    console.print(f"\n[bold cyan]Zoe is analyzing:[/bold cyan] {source}")
    console.print(f"[dim]Using tool: {tool}[/dim]\n")

    async def run():
        from labos_core.protocol.mii import SessionMessage, MessageType
        msg = SessionMessage(type=MessageType.TASK_ASSIGN, sender="user", content=source, metadata={"task_type": tool})
        if tool == "pdf_decompiler":
            return await zoe.pdf_decompiler(source, msg)
        elif tool == "identity_classifier":
            return await zoe.identity_classifier(source, msg)
        elif tool == "a2ui_graph_renderer":
            return await zoe.a2ui_graph_renderer(source, msg)
        else:
            return await zoe.three_layer_analysis(source, msg)

    response = asyncio.run(run())
    if response:
        console.print(Markdown(response.content))


@cli.command()
@click.argument("repo_url")
@click.option("--branch", "-b", default="labos-reproduction", help="Branch name")
def reproduce(repo_url: str, branch: str) -> None:
    """Attempt to reproduce a paper's code."""
    from labos_core.agents.alex import Alex

    alex = Alex()
    console.print(f"\n[bold cyan]Alex is cloning:[/bold cyan] {repo_url}\n")

    async def run():
        from labos_core.protocol.mii import SessionMessage, MessageType
        msg = SessionMessage(type=MessageType.TASK_ASSIGN, sender="user", content=repo_url, metadata={"task_type": "git_clone"})
        return await alex.git_operator(repo_url, msg)

    response = asyncio.run(run())
    if response:
        console.print(Markdown(response.content))


@cli.command()
@click.option("--query", "-q", required=True, help="Search query")
@click.option("--tool", "-t", default="openalex", help="Search tool (openalex/github)")
def search(query: str, tool: str) -> None:
    """Search for papers or repos."""
    from labos_core.agents.rick import Rick

    rick = Rick()
    console.print(f"\n[bold cyan]Rick is searching:[/bold cyan] {query} ({tool})\n")

    async def run():
        from labos_core.protocol.mii import SessionMessage, MessageType
        msg = SessionMessage(type=MessageType.TASK_ASSIGN, sender="user", content=query, metadata={"task_type": f"{tool}_search"})
        if tool == "github":
            return await rick.github_watchdog(query, msg)
        else:
            return await rick.openalex_graph_search(query, msg)

    response = asyncio.run(run())
    if response:
        console.print(Markdown(response.content))


@cli.command()
def digest() -> None:
    """Generate daily research digest."""
    from labos_core.agents.rick import Rick

    rick = Rick()
    console.print("\n[bold cyan]Generating Rick's Daily Briefing...[/bold cyan]\n")

    async def run():
        return await rick.daily_digest()

    response = asyncio.run(run())
    if response:
        console.print(Markdown(response.content))


@cli.command()
def status() -> None:
    """Show LabOS system status."""
    from labos_core.protocol.ambition import AmbitionConstraint

    table = Table(title="🔬 LabOS System Status", show_header=True, header_style="bold cyan")
    table.add_column("Component", style="dim")
    table.add_column("Status")
    table.add_column("Details")

    table.add_row("labos-core", "✅ Active", "v1.0.0")
    table.add_row(".mii Protocol", "✅ Ready", "Asynchronous Multi-agent Game")
    table.add_row("Dr. Reed", "🎓 Online", "The Mentor — Gatekeeper")
    table.add_row("Rick", "🔭 Online", "The Scout — Intelligence")
    table.add_row("Zoe", "🔬 Online", "The Analyst — Deconstruction")
    table.add_row("Alex", "🔧 Online", "The Engineer — Reproduction")
    table.add_row("Ame", "📋 Online", "The Admin — Documentation & Reports")
    table.add_row("Vicky", "⚡ Online", "The Spark — Cross-Disciplinary Chaos")

    console.print(table)

    # Show agent profiles
    ac = AmbitionConstraint()
    console.print("\n[bold]Agent Profiles:[/bold]")
    for profile in ac.list_profiles():
        console.print(f"\n  [cyan]{profile['codename']}[/cyan] ({profile['role']})")
        console.print(f"    Ambition: {profile['ambition']}")
        console.print(f"    Constraint: {profile['constraint']}")


@cli.command()
@click.option("--session-id", "-s", help="Session ID")
def quest(session_id: str) -> None:
    """View quest board for a session."""
    console.print("[yellow]Quest board will be available after starting a session and approving a proposal.[/yellow]")


@cli.command()
@click.option("--paper-id", help="Paper ID to check")
def dvi(paper_id: str) -> None:
    """Check DVI (Document Verification Index) score."""
    from labos_core.telemetry.dvi import DVITracker

    tracker = DVITracker()
    stats = tracker.get_global_stats()

    if stats["total_entries"] == 0:
        console.print("[yellow]No DVI records yet. Run 'labos reproduce' first.[/yellow]")
        return

    table = Table(title="📊 DVI Global Statistics", show_header=True, header_style="bold cyan")
    table.add_column("Metric", style="dim")
    table.add_column("Value")
    table.add_row("Total Reproductions", str(stats["total_entries"]))
    table.add_row("Success Rate", f"{stats['success_rate']:.1%}")
    table.add_row("Partial Rate", f"{stats['partial_rate']:.1%}")
    table.add_row("Failure Rate", f"{stats['failure_rate']:.1%}")
    table.add_row("Average DVI Score", f"{stats['average_dvi_score']:.3f}")
    console.print(table)

    if paper_id:
        history = tracker.get_paper_history(paper_id)
        if history:
            console.print(f"\n[bold]History for {paper_id}:[/bold]")
            console.print(json.dumps(history, indent=2))
        else:
            console.print(f"\n[yellow]No records found for {paper_id}[/yellow]")


@cli.command()
@click.option("--user-id", "-u", default="default", help="User ID")
def poc(user_id: str) -> None:
    """Check your PoC (Proof of Capability) score."""
    from labos_core.telemetry.human_gas import HumanGasTracker

    tracker = HumanGasTracker()
    result = tracker.get_poc_score(user_id)

    console.print(Panel(
        f"[bold]User:[/bold] {result['user_id']}\n"
        f"[bold]PoC Score:[/bold] {result['poc_score']:.1f} / {result['max_score']}\n\n"
        f"[bold]Breakdown:[/bold]\n"
        f"  Engagement (rounds): {result['breakdown'].get('engagement_rounds', 0):.1f}\n"
        f"  Effort (words): {result['breakdown'].get('effort_words', 0):.1f}\n"
        f"  Diversity: {result['breakdown'].get('diversity', 0):.1f}\n"
        f"  Complexity: {result['breakdown'].get('complexity', 0):.1f}",
        title="🏆 Proof of Capability",
        border_style="yellow",
    ))


@cli.command()
@click.option("--type", "-t", "doc_type", default="feishu",
              type=click.Choice(["feishu", "ppt", "report", "poster", "minutes", "summary"]),
              help="Document type to generate")
@click.option("--title", "-T", default="", help="Document title")
@click.option("--lang", "-l", default="zh", type=click.Choice(["zh", "en", "bilingual"]),
              help="Language")
def doc(doc_type: str, title: str, lang: str) -> None:
    """Generate documents via Ame (助管)."""
    from labos_core.agents.ame import Ame

    ame = Ame()
    console.print(f"\n[bold cyan]Ame is generating: {doc_type}[/bold cyan]\n")

    async def run():
        from labos_core.protocol.mii import SessionMessage, MessageType
        msg = SessionMessage(
            type=MessageType.TASK_ASSIGN,
            sender="user",
            content=title or f"Generate {doc_type} document",
            metadata={"task_type": doc_type},
        )
        return await ame._route_task(doc_type, title or f"Generate {doc_type}", msg)

    response = asyncio.run(run())
    if response:
        console.print(Markdown(response.content))


@cli.command()
def feishu() -> None:
    """Generate the LabOS project introduction document for Feishu (实践测试)."""
    from labos_core.agents.ame import Ame

    ame = Ame()
    console.print(Panel(
        "[bold]Ame (助管) — Feishu Document Generator[/bold]\n\n"
        "Generating LabOS project introduction document...\n"
        "This is a practical test of Ame's documentation capabilities.",
        title="📋 LabOS Feishu Document",
        border_style="magenta",
    ))

    async def run():
        from labos_core.protocol.mii import SessionMessage, MessageType
        msg = SessionMessage(
            type=MessageType.TASK_ASSIGN,
            sender="user",
            content="生成 LabOS 项目介绍飞书文档",
            metadata={"task_type": "feishu_doc"},
        )
        return await ame.generate_feishu_doc("LabOS 项目介绍", msg)

    response = asyncio.run(run())
    if response:
        # Show a preview
        lines = response.content.split("\n")
        preview = "\n".join(lines[:50])
        console.print(Markdown(preview))
        if len(lines) > 50:
            console.print(f"\n[dim]... ({len(lines) - 50} more lines. Full document saved to file.)[/dim]")
        console.print(f"\n[green]✅ Document generated and saved![/green]")


if __name__ == "__main__":
    cli()
