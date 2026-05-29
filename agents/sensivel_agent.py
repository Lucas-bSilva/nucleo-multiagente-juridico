from __future__ import annotations

import json
import re

from agents.base_agent import BaseAgent
from utils.helpers import load_prompt


class SensivelAgent(BaseAgent):
    name = "sensivel"

    def __init__(self):
        super().__init__(load_prompt("sensivel.txt"))

    def analyze(
        self,
        message: str,
        history: list[dict],
        classification: dict
    ) -> dict:
        """
        Analisa se o caso é sensível.

        Estratégia:
        1. Faz detecção local de segurança.
        2. Chama a IA para revisar risco e ação recomendada.
        3. Se a IA falhar, usa a análise local.
        """

        fallback = self._local_analyze(message, history, classification)

        prompt = f"""
Você é o Agente Sensível de um sistema jurídico.

Sua função é identificar se o caso precisa ser encaminhado para humano.

Analise:
- risco imediato
- prazo urgente
- audiência próxima
- processo ativo
- prisão
- ameaça
- violência
- gestante
- valor alto
- vulnerabilidade social

Retorne SOMENTE JSON válido neste formato:
{{
  "sensitive": true ou false,
  "risk_level": "baixo | medio | alto",
  "triggers": ["lista de motivos"],
  "action": "continuar_coleta | encaminhar_humano",
  "reason": "explique rapidamente"
}}

Regras:
- Se tiver audiência amanhã, processo ativo, prisão, ameaça ou violência: risco alto.
- Se envolver gestante demitida recentemente: pelo menos risco médio, podendo ser alto.
- Se envolver valor alto: encaminhar para humano.
- Se o cliente pedir advogado humano: encaminhar para humano.
- Não escreva nada fora do JSON.

Mensagem atual:
{message}

Histórico:
{json.dumps(history[-8:], ensure_ascii=False)}

Classificação:
{json.dumps(classification, ensure_ascii=False)}

Análise local inicial:
{json.dumps(fallback, ensure_ascii=False)}
"""

        payload = self.run_json(prompt, fallback=fallback)

        result = {**fallback, **payload}

        result.setdefault("sensitive", fallback.get("sensitive", False))
        result.setdefault("risk_level", fallback.get("risk_level", "baixo"))
        result.setdefault("triggers", fallback.get("triggers", []))
        result.setdefault("action", fallback.get("action", "continuar_coleta"))
        result.setdefault("reason", "Análise sensível revisada pela IA com fallback local.")

        return result

    def _local_analyze(
        self,
        message: str,
        history: list[dict],
        classification: dict
    ) -> dict:
        text = " ".join(
            [m.get("content", "") for m in history[-8:]] + [message]
        ).lower()

        triggers = []

        trigger_terms = [
            "audiência",
            "audiencia",
            "amanhã",
            "amanha",
            "hoje",
            "intimação",
            "intimacao",
            "processo",
            "preso",
            "prisão",
            "prisao",
            "ameaça",
            "ameaca",
            "agred",
            "violência",
            "violencia",
            "urgente",
            "grávida",
            "gravida",
            "gestante",
            "advogado",
        ]

        for term in trigger_terms:
            if term in text:
                triggers.append(term)

        high_value = bool(
            re.search(r"(\d{2,3}\s?mil|50\.?000|r\$\s?\d{2,})", text)
        )

        if high_value:
            triggers.append("valor_alto")

        sensitive = bool(triggers) or bool(classification.get("needs_human"))

        high_risk_terms = {
            "audiência",
            "audiencia",
            "amanhã",
            "amanha",
            "preso",
            "prisão",
            "prisao",
            "ameaça",
            "ameaca",
            "violência",
            "violencia",
            "grávida",
            "gravida",
            "gestante",
            "valor_alto",
        }

        if any(t in triggers for t in high_risk_terms):
            risk = "alto"
        elif sensitive:
            risk = "medio"
        else:
            risk = "baixo"

        action = (
            "encaminhar_humano"
            if risk in {"alto", "medio"}
            else "continuar_coleta"
        )

        return {
            "sensitive": sensitive,
            "risk_level": risk,
            "triggers": sorted(set(triggers)),
            "action": action,
            "reason": (
                "Detecção local inicial de prazo, risco, processo, prisão, "
                "ameaça, gestante, pedido de advogado ou valor alto."
            ),
        }

    def safety_response(self, analysis: dict) -> str:
        if analysis.get("action") == "encaminhar_humano":
            return (
                "Esse caso precisa de atenção de um advogado. "
                "Vou organizar as informações para encaminhar ao atendimento humano. "
                "Se houver risco imediato à sua segurança, procure ajuda urgente pelos canais oficiais."
            )

        return (
            "Podemos continuar coletando as informações para organizar seu atendimento."
        )