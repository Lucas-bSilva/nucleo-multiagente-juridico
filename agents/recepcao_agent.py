from __future__ import annotations

import json

from agents.base_agent import BaseAgent
from utils.helpers import load_prompt


class RecepcaoAgent(BaseAgent):
    name = "recepcao"

    def __init__(self):
        super().__init__(load_prompt("recepcao.txt"))

    def respond(self, message: str, history: list[dict]) -> str:
        """
        Agente de recepção.

        Acolhe o cliente no primeiro contato usando linguagem simples.
        Usa IA quando MOCK_LLM=false e LLM_PROVIDER=ollama/openai.
        Se a IA falhar, usa uma resposta fixa segura.
        """

        prompt = f"""
Você é o Agente de Recepção de um atendimento jurídico.

Seu papel:
- Acolher o cliente com linguagem simples.
- Não dar resposta jurídica ainda.
- Pedir para a pessoa contar, com poucas palavras, o que aconteceu.
- Considerar que o público pode ter baixa escolaridade.
- Responder como WhatsApp.
- Usar no máximo 3 linhas.
- Ser gentil, direto e claro.

Mensagem do cliente:
{message}

Histórico:
{json.dumps(history[-6:], ensure_ascii=False)}
"""

        try:
            return self.run_llm(prompt)
        except Exception:
            return (
                "Olá, vou te ajudar. "
                "Me conte com poucas palavras o que aconteceu. "
                "Pode escrever do seu jeito."
            )