from __future__ import annotations
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from agents.orchestrator_agent import OrchestratorAgent
from database import models
from database.connection import init_db
from utils.helpers import setup_logging, render_stage
import config

console = Console()


def start_conversation() -> None:
    client_id = console.input("[bold]Identificador do cliente[/] (nome, telefone ou código): ").strip() or "cliente_sem_id"
    conversation_id = models.create_conversation(client_id)
    orch = OrchestratorAgent()
    console.print(Panel(f"Conversa {conversation_id} iniciada para {client_id}. Digite 'sair' para finalizar.", title="Simulação em tempo real"))
    while True:
        msg = console.input("[bold green]Cliente:[/] ").strip()
        if msg.lower() in {"sair", "exit", "0"}:
            break
        result = orch.handle_message(conversation_id, msg)
        render_stage(result["decision"]["stage"], result["selected_agent"], result["decision"]["reason"])
        console.print(Panel(result["response"], title="Resposta ao cliente"))
        if result.get("classification"):
            console.print("[cyan]Triagem:[/]", result["classification"])
        if result.get("sensitive"):
            console.print("[magenta]Análise sensível:[/]", result["sensitive"])
        if result.get("summary"):
            console.print(Panel(result["summary"], title="Resumo interno para advogado"))


def show_history() -> None:
    rows = models.list_conversations()
    table = Table(title="Histórico de conversas")
    for col in ["ID", "Cliente", "Status", "Etapa", "Área", "Urgência", "Humano"]:
        table.add_column(col)
    for r in rows:
        table.add_row(str(r["id"]), r["client_id"], r["status"], r["current_stage"] or "", r["area"] or "", r["urgency"] or "", "sim" if r["needs_human"] else "não")
    console.print(table)


def simulate_professional_flow() -> None:
    scenarios = [
        {
            "client_id": "whatsapp_83999990001",
            "title": "Fluxo CLT - Demissão de gestante com FGTS",
            "messages": [
                "Oi, preciso de ajuda.",
                "Fui demitida grávida e a empresa não pagou meu FGTS.",
                "Eu tinha carteira assinada e avisei a gravidez por WhatsApp.",
                "Fui demitida semana passada e tenho exame e mensagens.",
            ],
        },
        {
            "client_id": "whatsapp_83999990002",
            "title": "Fluxo sensível - audiência amanhã e valor alto",
            "messages": [
                "Tenho audiência amanhã em um processo trabalhista de 50 mil reais.",
                "Trabalhei sem carteira, fazia hora extra e tenho prints.",
            ],
        },
        {
            "client_id": "whatsapp_83999990003",
            "title": "Fluxo CLT - trabalho sem vínculo e horas extras",
            "messages": [
                "Trabalhei 1 ano sem carteira assinada.",
                "Tinha horário fixo, recebia por mês e fazia hora extra todo dia.",
            ],
        },
    ]
    orch = OrchestratorAgent()
    for scenario in scenarios:
        console.rule(f"[bold yellow]{scenario['title']}")
        cid = models.create_conversation(scenario["client_id"])
        for msg in scenario["messages"]:
            console.print(f"[bold green]Nova mensagem recebida via simulação WhatsApp/API:[/] {msg}")
            result = orch.handle_message(cid, msg)
            render_stage(result["decision"]["stage"], result["selected_agent"], result["decision"]["reason"])
            console.print(Panel(result["response"], title="Resposta enviada ao cliente"))
            if result.get("summary"):
                console.print(Panel(result["summary"], title="Lead/Resumo para advogado"))


def inspect_conversation() -> None:
    cid = int(console.input("ID da conversa para inspecionar: ").strip())
    conv = models.get_conversation(cid)
    msgs = models.get_messages(cid, limit=100)
    console.print(Panel(str(conv), title="Estado da conversa"))
    for m in msgs:
        console.print(f"[bold]{m['role']}[/] ({m.get('agent') or '-'}) -> {m['content']}")
    summary = models.get_latest_summary(cid)
    if summary:
        console.print(Panel(summary["summary"], title="Último resumo"))


def main() -> None:
    setup_logging(config.LOG_LEVEL)
    init_db()
    while True:
        console.print("\n[bold]Núcleo Multiagente Jurídico v2[/]")
        console.print("1 - Iniciar conversa manual")
        console.print("2 - Ver histórico")
        console.print("3 - Simular fluxo profissional completo")
        console.print("4 - Inspecionar conversa")
        console.print("0 - Sair")
        choice = console.input("Escolha: ").strip()
        if choice == "1":
            start_conversation()
        elif choice == "2":
            show_history()
        elif choice == "3":
            simulate_professional_flow()
        elif choice == "4":
            inspect_conversation()
        elif choice == "0":
            break
        else:
            console.print("Opção inválida.")


if __name__ == "__main__":
    main()
