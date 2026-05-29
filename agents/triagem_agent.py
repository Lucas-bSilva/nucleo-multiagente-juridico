from __future__ import annotations

import json
import re

from agents.base_agent import BaseAgent
from utils.helpers import load_prompt


class TriagemAgent(BaseAgent):
    name = "triagem"

    def __init__(self):
        super().__init__(load_prompt("triagem.txt"))

    def classify(self, message: str, history: list[dict]) -> dict:
        """
        Classifica a mensagem do cliente.

        Estratégia:
        1. Gera uma classificação local inicial por regras.
        2. Se MOCK_LLM=false, chama a IA para revisar/refinar.
        3. Se a IA falhar ou retornar JSON inválido, usa o fallback local.
        """

        fallback = self._local_classify(message, history)

        prompt = f"""
Você é o Agente de Triagem de um sistema jurídico.

Classifique a mensagem do cliente considerando o histórico.

Retorne SOMENTE um JSON válido com estes campos:
{{
  "area": "trabalhista | familia | criminal | tributario | civil | indefinida",
  "subcategory": "string curta",
  "urgency": "baixa | media | alta",
  "keywords": ["lista", "de", "palavras"],
  "missing_data": ["dados que ainda faltam perguntar"],
  "needs_human": true ou false,
  "confidence": número entre 0 e 1,
  "reason": "explique rapidamente o motivo"
}}

Regras importantes:
- Se envolver demissão de grávida, classifique como trabalhista, subcategory demissao_gravida e urgência alta.
- Se envolver FGTS, classifique como trabalhista.
- Se envolver audiência, prazo, processo ativo, prisão, ameaça ou valor alto, needs_human deve ser true.
- Use linguagem técnica apenas no JSON. Não explique fora do JSON.

Mensagem atual:
{message}

Histórico:
{json.dumps(history[-8:], ensure_ascii=False)}

Classificação local inicial para referência:
{json.dumps(fallback, ensure_ascii=False)}
"""

        payload = self.run_json(prompt, fallback=fallback)

        result = {**fallback, **payload}

        result.setdefault("area", fallback.get("area", "indefinida"))
        result.setdefault("subcategory", fallback.get("subcategory", "indefinida"))
        result.setdefault("urgency", fallback.get("urgency", "baixa"))
        result.setdefault("keywords", fallback.get("keywords", []))
        result.setdefault("missing_data", fallback.get("missing_data", []))
        result.setdefault("needs_human", fallback.get("needs_human", False))
        result.setdefault("confidence", fallback.get("confidence", 0.5))
        result.setdefault("reason", "Classificação revisada pela IA com fallback local.")

        return result

    def _local_classify(self, message: str, history: list[dict]) -> dict:
        text = " ".join(
            [m.get("content", "") for m in history[-6:]] + [message]
        ).lower()

        kw = []

        def has(*terms):
            return any(t in text for t in terms)

        area = "indefinida"
        sub = "indefinida"
        urgency = "baixa"
        needs = False
        confidence = 0.55

        if has(
            "demit",
            "fgts",
            "carteira",
            "hora extra",
            "salário",
            "salario",
            "trabalho",
            "empresa",
            "grávida",
            "gravida",
            "gestante",
            "justa causa",
        ):
            area = "trabalhista"
            confidence = 0.85

            if has("grávida", "gravida", "gestante"):
                sub = "demissao_gravida"
                urgency = "alta"
                needs = True

            elif has("fgts"):
                sub = "ausencia_depositos_fgts"
                urgency = "media"

            elif has("hora extra", "horas extras"):
                sub = "horas_extras_nao_pagas"
                urgency = "media"

            elif has(
                "sem carteira",
                "não assinou",
                "nao assinou",
                "sem vínculo",
                "sem vinculo",
            ):
                sub = "trabalho_sem_vinculo"
                urgency = "media"

            elif has("justa causa"):
                sub = "justa_causa_possivelmente_imotivada"
                urgency = "media"

            else:
                sub = "trabalhista_geral"

        elif has(
            "ameaçou",
            "ameacou",
            "filho",
            "guarda",
            "pensão",
            "pensao",
            "divórcio",
            "divorcio",
            "ex ",
        ):
            area = "familia"
            sub = (
                "familia_urgente"
                if has("ameaç", "ameac", "força", "forca", "agred")
                else "familia_geral"
            )
            urgency = "alta" if sub == "familia_urgente" else "media"
            needs = urgency == "alta"
            confidence = 0.8

        elif has("preso", "prisão", "prisao", "polícia", "policia", "delegacia"):
            area = "criminal"
            sub = "prisao_ou_delegacia"
            urgency = "alta"
            needs = True
            confidence = 0.85

        elif has("receita federal", "mei", "imposto", "darf", "tribut"):
            area = "tributario"
            sub = "regularizacao_tributaria"
            urgency = "media"
            confidence = 0.8

        else:
            area = "civil"
            sub = "civil_geral"
            confidence = 0.65

        if has(
            "audiência",
            "audiencia",
            "amanhã",
            "amanha",
            "intimação",
            "intimacao",
            "prazo",
            "hoje",
            "urgente",
            "processo",
        ):
            urgency = "alta"
            needs = True

        if re.search(r"(\d{2,3}\s?mil|r\$\s?\d{2,}|\d{4,})", text):
            needs = True

        for token in [
            "demitida",
            "demitido",
            "grávida",
            "gravida",
            "gestante",
            "fgts",
            "hora extra",
            "carteira",
            "audiência",
            "audiencia",
            "processo",
            "ameaça",
            "ameaca",
            "preso",
            "mei",
        ]:
            if token in text:
                kw.append(token)

        missing = []

        if area == "trabalhista":
            missing = [
                "data da demissão",
                "tempo de trabalho",
                "carteira assinada",
                "documentos/provas",
            ]

            if sub == "demissao_gravida":
                missing.extend(
                    [
                        "a empresa sabia da gravidez",
                        "exame ou comprovante da gestação",
                        "mensagens ou provas do aviso à empresa",
                    ]
                )

        return {
            "area": area,
            "subcategory": sub,
            "urgency": urgency,
            "keywords": sorted(set(kw)),
            "missing_data": sorted(set(missing)),
            "needs_human": needs,
            "confidence": confidence,
            "reason": "Classificação local inicial; pode ser revisada pela IA.",
        }