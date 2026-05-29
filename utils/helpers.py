from __future__ import annotations
import json
import logging
import re
from pathlib import Path
from typing import Any
from rich.console import Console

console = Console()


def setup_logging(level: str = "INFO") -> None:
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.FileHandler("logs/agentes.log", encoding="utf-8"), logging.StreamHandler()],
    )


def load_prompt(filename: str) -> str:
    path = Path(__file__).resolve().parents[1] / "prompts" / filename
    return path.read_text(encoding="utf-8")


def extract_json(text: str, fallback: dict[str, Any] | None = None) -> dict[str, Any]:
    fallback = fallback or {}
    if not text:
        return fallback
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return fallback
    return fallback


def render_stage(stage: str, agent: str, reason: str) -> None:
    console.rule(f"[bold cyan]Etapa: {stage} | Agente: {agent}")
    console.print(f"[yellow]Motivo da decisão:[/] {reason}")
