from __future__ import annotations

import json

from agents.base_agent import BaseAgent
from utils.helpers import load_prompt


class CategoriaAgent(BaseAgent):
    name = "categoria"

    def __init__(self):
        super().__init__(load_prompt("categoria_trabalhista.txt"))

    def deepen(
        self,
        message: str,
        history: list[dict],
        classification: dict
    ) -> str:
        """
        Aprofunda o caso do cliente.

        Este agente deve usar a IA para fazer perguntas úteis,
        simples e direcionadas conforme a categoria identificada.
        """

        prompt = f"""
Você é o Agente Categoria de um sistema de atendimento jurídico trabalhista.

Seu papel:
- Aprofundar o caso do cliente.
- Fazer perguntas importantes para organizar o atendimento.
- Usar linguagem simples, acolhedora e curta.
- Não dar uma sentença jurídica definitiva.
- Não usar juridiquês.
- Fazer no máximo 4 perguntas por vez.
- Priorizar perguntas úteis para um advogado analisar depois.

Área identificada:
{classification.get("area")}

Subcategoria:
{classification.get("subcategory")}

Urgência:
{classification.get("urgency")}

Dados faltantes:
{json.dumps(classification.get("missing_data", []), ensure_ascii=False)}

Mensagem atual do cliente:
{message}

Histórico recente:
{json.dumps(history[-8:], ensure_ascii=False)}

Instruções por tipo de caso:
- Se for demissão de grávida: pergunte sobre carteira assinada, data da demissão, se a empresa sabia da gravidez e quais provas existem.
- Se for FGTS: pergunte sobre período trabalhado, carteira assinada, extrato do FGTS e comprovantes.
- Se for horas extras: pergunte jornada, horas a mais, ponto, escala, mensagens e testemunhas.
- Se for trabalho sem vínculo: pergunte horário fixo, ordens de chefe, salário, tempo de trabalho e provas.
- Se for justa causa: pergunte motivo informado, documento recebido, data e provas.

Formato da resposta:
- Responda como se estivesse falando com uma pessoa simples pelo WhatsApp.
- Máximo de 6 linhas.
- Pode usar lista numerada curta.
- Termine com uma pergunta objetiva para continuar a conversa.
"""

        try:
            return self.run_llm(prompt)
        except Exception:
            return self._fallback_response(classification)

    def _fallback_response(self, classification: dict) -> str:
        sub = classification.get("subcategory")

        if sub == "demissao_gravida":
            return (
                "Entendi. Para organizar melhor para o advogado, me diga:\n"
                "1. Você tinha carteira assinada?\n"
                "2. A empresa sabia da gravidez?\n"
                "3. Em que dia foi a demissão?\n"
                "4. Você tem exame, mensagem ou comprovante?"
            )

        if sub == "ausencia_depositos_fgts":
            return (
                "Entendi. Para verificar melhor o FGTS, me diga:\n"
                "1. Quanto tempo trabalhou na empresa?\n"
                "2. Tinha carteira assinada?\n"
                "3. Já viu o extrato do FGTS?\n"
                "4. Tem contracheques ou mensagens?"
            )

        if sub == "horas_extras_nao_pagas":
            return (
                "Certo. Para entender as horas extras, me diga:\n"
                "1. Qual era seu horário normal?\n"
                "2. Quantas horas a mais fazia?\n"
                "3. Tem ponto, escala, mensagens ou testemunhas?"
            )

        if sub == "trabalho_sem_vinculo":
            return (
                "Entendi. Para analisar se havia vínculo, me diga:\n"
                "1. Você tinha horário fixo?\n"
                "2. Recebia ordens de alguém?\n"
                "3. Recebia salário todo mês?\n"
                "4. Trabalhou por quanto tempo?"
            )

        return (
            "Entendi. Para organizar seu caso, me diga quando aconteceu, "
            "quem estava envolvido e se você tem mensagens, documentos ou testemunhas."
        )