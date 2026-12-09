"""Interfaz de terminal de Code Cachorro: un REPL simple con estilo via `rich`."""

from __future__ import annotations

import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from cachorro.agent import Conversation, build_agent
from cachorro.config import load_config

console = Console()

EXIT_COMMANDS = {"salir", "exit", "quit", ":q"}
RESET_COMMANDS = {"reset", "nueva"}


def print_banner(agent_name: str, model: str) -> None:
    console.print(
        Panel.fit(
            f"[bold]{agent_name}[/bold] esta listo.\n"
            f"Modelo: [cyan]{model}[/cyan]\n"
            f"Escribi 'salir' para terminar, 'reset' para olvidar el historial.",
            title="Code Cachorro",
            border_style="magenta",
        )
    )


def main() -> None:
    try:
        config = load_config()
    except FileNotFoundError as error:
        console.print(f"[bold red]Error de configuracion:[/bold red] {error}")
        sys.exit(1)

    try:
        agent = build_agent(config)
    except Exception as error:  # noqa: BLE001 - queremos un mensaje amigable, no un traceback
        console.print(
            f"[bold red]No pude inicializar el modelo '{config.model}':[/bold red]\n{error}\n\n"
            "[yellow]Revisa que copiaste .env.example a .env y completaste la API key "
            "correspondiente al proveedor que elegiste en config.toml.[/yellow]"
        )
        sys.exit(1)

    conversation = Conversation(agent, config.max_history_messages)

    print_banner(config.agent_name, config.model)

    while True:
        try:
            user_input = console.input("\n[bold green]vos>[/bold green] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\nChau!")
            break

        if not user_input:
            continue
        if user_input.lower() in EXIT_COMMANDS:
            console.print("Chau!")
            break
        if user_input.lower() in RESET_COMMANDS:
            conversation.reset()
            console.print("[yellow]Historial reiniciado.[/yellow]")
            continue

        with console.status("[cyan]pensando...[/cyan]", spinner="dots"):
            try:
                reply = conversation.ask(user_input)
            except Exception as error:  # noqa: BLE001 - mostramos cualquier falla al usuario
                console.print(f"[bold red]Error llamando al modelo:[/bold red] {error}")
                continue

        console.print(Panel(Markdown(reply), title=config.agent_name, border_style="blue"))


if __name__ == "__main__":
    main()
