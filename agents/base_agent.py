from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI

import config
from utils.helpers import extract_json

logger = logging.getLogger(__name__)


class BaseAgent:
    name = "base"
    prompt_file = ""

    def __init__(self, system_prompt: str):
        self.system_prompt = system_prompt

        self.client = None
        if config.LLM_PROVIDER == "openai" and config.OPENAI_API_KEY:
            self.client = OpenAI(api_key=config.OPENAI_API_KEY)

    def run_llm(self, user_content: str, json_mode: bool = False) -> str:
        """
        Executa o modelo de linguagem conforme configuração do .env.

        Fluxos possíveis:
        1. MOCK_LLM=true  -> resposta simulada/local
        2. LLM_PROVIDER=ollama -> usa Llama local via Ollama
        3. LLM_PROVIDER=openai -> usa OpenAI/GPT
        """

        if config.MOCK_LLM:
            logger.info("Rodando %s em modo MOCK/local.", self.name)
            return self.mock_response(user_content, json_mode=json_mode)

        if config.LLM_PROVIDER == "ollama":
            logger.info("Rodando %s com Ollama: %s", self.name, config.OLLAMA_MODEL)
            return self._run_ollama(user_content, json_mode=json_mode)

        if config.LLM_PROVIDER == "openai":
            logger.info("Rodando %s com OpenAI: %s", self.name, config.OPENAI_MODEL)
            return self._run_openai(user_content, json_mode=json_mode)

        raise RuntimeError(
            f"LLM_PROVIDER inválido: {config.LLM_PROVIDER}. "
            "Use 'ollama', 'openai' ou MOCK_LLM=true."
        )

    def _run_openai(self, user_content: str, json_mode: bool = False) -> str:
        if not self.client:
            raise RuntimeError(
                "OPENAI_API_KEY não configurada. "
                "Use MOCK_LLM=true, LLM_PROVIDER=ollama ou configure .env."
            )

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

        kwargs: dict[str, Any] = {
            "model": config.OPENAI_MODEL,
            "messages": messages,
            "temperature": config.OPENAI_TEMPERATURE,
        }

        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        completion = self.client.chat.completions.create(**kwargs)
        return completion.choices[0].message.content or ""

    def _run_ollama(self, user_content: str, json_mode: bool = False) -> str:
        try:
            from ollama import chat
        except ImportError as exc:
            raise RuntimeError(
                "Biblioteca 'ollama' não instalada. Execute: pip install ollama"
            ) from exc

        system_prompt = self.system_prompt

        if json_mode:
            system_prompt += """

IMPORTANTE:
Responda SOMENTE em JSON válido.
Não use markdown.
Não explique fora do JSON.
Não coloque ```json.
"""

        print(
    f"\n[IA REAL - OLLAMA] "
    f"Agente={self.name} "
    f"Modelo={config.OLLAMA_MODEL}\n"
)
        response = chat(
            model=config.OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            options={
                "temperature": config.OPENAI_TEMPERATURE
            },
        )

        return response["message"]["content"]

    def mock_response(self, user_content: str, json_mode: bool = False) -> str:
        if json_mode:
            return json.dumps(
                {"message": "mock não implementado"},
                ensure_ascii=False
            )

        return "Resposta mock."

    def run_json(
        self,
        user_content: str,
        fallback: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        raw = self.run_llm(user_content, json_mode=True)
        return extract_json(raw, fallback=fallback or {})