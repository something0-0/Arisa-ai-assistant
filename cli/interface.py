"""Interactive CLI with Rich."""

import signal
import sys
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from core.assistant import AIAssistant


class CLI:
    def __init__(self, ai: AIAssistant) -> None:
        self.ai = ai
        self.console = Console()
        self._setup_signal_handlers()

    def _setup_signal_handlers(self) -> None:
        def signal_handler(sig, frame):
            self.console.print(f"\n[cyan]{self.ai.personality.farewell}[/cyan]")
            self.ai.close()
            sys.exit(0)
        signal.signal(signal.SIGINT, signal_handler)

    def run(self) -> None:
        self.console.print(Panel.fit(
            f"[bold cyan]{self.ai.personality.name}[/bold cyan]\n"
            f"[dim]{self.ai.personality.description}[/dim]",
            border_style="cyan"
        ))
        self.console.print(f"[green]{self.ai.personality.greeting}[/green]\n")

        while True:
            try:
                user_input = Prompt.ask("[bold blue]You[/bold blue]")
            except (KeyboardInterrupt, EOFError):
                self.console.print(f"\n[cyan]{self.ai.personality.farewell}[/cyan]")
                break

            cmd = user_input.strip()
            if not cmd:
                continue
            if cmd.startswith("/"):
                if self._handle_command(cmd):
                    break
                continue

            self.console.print("[bold green]Assistant[/bold green]:", end=" ")
            try:
                reply = self.ai.ask(cmd)
                self.console.print(reply)
            except Exception as e:
                self.console.print(f"\n[red]Error: {e}[/red]")
            self.console.print()

        self.ai.close()

    def _handle_command(self, cmd: str) -> bool:
        parts = cmd.split(maxsplit=1)
        op = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if op in ("/quit", "/exit", "/q"):
            self.console.print(f"[cyan]{self.ai.personality.farewell}[/cyan]")
            return True
        elif op == "/clear":
            self.ai.clear_memory("all")
            self.console.print("[yellow]Memory cleared.[/yellow]")
        elif op == "/status":
            s = self.ai.status()
            self.console.print(Panel(
                f"Name: {s['name']}\nLLM: {s['llm_provider']}\n"
                f"Short-term: {s['short_term_messages']} msgs\n"
                f"Long-term: {s['long_term_memories']} memories",
                title="Status", border_style="magenta"
            ))
        elif op == "/remember":
            if not arg:
                self.console.print("[red]Usage: /remember <fact>[/red]")
            else:
                success = self.ai.remember(arg)
                if success:
                    self.console.print(f"[green]Remembered: {arg}[/green]")
                else:
                    self.console.print("[red]Failed to remember.[/red]")
        elif op == "/recall":
            if not arg:
                self.console.print("[red]Usage: /recall <query>[/red]")
            else:
                mems = self.ai.recall(arg)
                if mems:
                    self.console.print(Panel(
                        "\n".join(f"• {m}" for m in mems),
                        title="Recalled", border_style="yellow"
                    ))
                else:
                    self.console.print("[dim]No matching memories.[/dim]")
        else:
            self.console.print(f"[red]Unknown command: {op}[/red]")
        return False
