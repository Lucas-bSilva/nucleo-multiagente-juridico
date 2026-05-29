from __future__ import annotations

import json

from agents.base_agent import BaseAgent
from utils.helpers import load_prompt


class ResumoAgent(BaseAgent):
    name = "resumo"

    def __init__(self):
        super().__init__(load_prompt("resumo.txt"))

    def summarize(
        self,
        client_id: str,
        conversation_id: int,
        history: list[dict],
        classification: dict,
        sensitive: dict
    ) -> str:
        """
        Gera um resumo estruturado para encaminhamento ao advogado.

        Este agente usa IA para transformar o histórico da conversa
        em um resumo claro, objetivo e útil para o atendimento humano.
        """

        relatos = [
            m.get("content", "")
            for m in history
            if m.get("role") == "client"
        ]

        fallback = self._fallback_summary(
            client_id,
            conversation_id,
            relatos,
            classification,
            sensitive
        )

        prompt = f"""
Você é o Agente Resumo de um sistema jurídico.

Sua função é criar um resumo claro para um advogado humano.

Use o histórico da conversa, a classificação e a análise de risco.

Crie um resumo profissional, objetivo e organizado.

Formato obrigatório:

RESUMO PARA ADVOGADO

Cliente:
Conversa ID:
Área:
Subcategoria:
Urgência:
Risco:
Fatos relatados:
Provas mencionadas:
Dados faltantes:
Motivo do encaminhamento:
Recomendação:

Regras:
- Não invente informações.
- Se alguma informação não aparecer, escreva "não informado".
- Use linguagem profissional.
- Seja objetivo.
- Não dê orientação jurídica definitiva.
- O resumo deve ajudar o advogado a decidir o próximo atendimento.

Cliente:
{client_id}

Conversa ID:
{conversation_id}

Histórico do cliente:
{json.dumps(relatos[-10:], ensure_ascii=False)}

Classificação:
{json.dumps(classification, ensure_ascii=False)}

Análise sensível:
{json.dumps(sensitive, ensure_ascii=False)}
"""

        try:
            return self.run_llm(prompt)
        except Exception:
            return fallback

    def _fallback_summary(
        self,
        client_id: str,
        conversation_id: int,
        relatos: list[str],
        classification: dict,
        sensitive: dict
    ) -> str:
        return (
            "RESUMO PARA ADVOGADO\n"
            f"Cliente: {client_id}\n"
            f"Conversa ID: {conversation_id}\n"
            f"Área: {classification.get('area')}\n"
            f"Subcategoria: {classification.get('subcategory')}\n"
            f"Urgência: {classification.get('urgency')}\n"
            f"Risco sensível: {sensitive.get('risk_level')}\n"
            f"Gatilhos detectados: {', '.join(sensitive.get('triggers', [])) or 'nenhum'}\n"
            f"Relato principal: {' | '.join(relatos[-5:])}\n"
            f"Dados faltantes: {', '.join(classification.get('missing_data', [])) or 'não identificado'}\n"
            "Recomendação: revisar o caso com advogado humano antes de qualquer orientação definitiva."
        )