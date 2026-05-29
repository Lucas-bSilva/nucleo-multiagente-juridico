from __future__ import annotations

from typing import Any
import logging

from agents.recepcao_agent import RecepcaoAgent
from agents.triagem_agent import TriagemAgent
from agents.categoria_agent import CategoriaAgent
from agents.sensivel_agent import SensivelAgent
from agents.resumo_agent import ResumoAgent
from database import models

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """Agente central: decide a cada mensagem qual agente específico deve atuar."""

    def __init__(self):
        self.recepcao = RecepcaoAgent()
        self.triagem = TriagemAgent()
        self.categoria = CategoriaAgent()
        self.sensivel = SensivelAgent()
        self.resumo = ResumoAgent()

    def handle_message(self, conversation_id: int, client_message: str) -> dict[str, Any]:
        conversation = models.get_conversation(conversation_id)

        models.save_message(
            conversation_id,
            role="client",
            content=client_message,
            agent=None
        )

        history = models.get_messages(conversation_id)

        decision = self._decide_next_agent(conversation, history, client_message)
        selected = decision["selected_agent"]

        response = ""
        classification: dict[str, Any] = {}
        sensitive: dict[str, Any] = {}
        summary = None

        if selected == "recepcao":
            response = self.recepcao.respond(client_message, history)
            models.update_conversation_state(
                conversation_id,
                current_stage="triagem"
            )

        elif selected == "triagem":
            classification = self.triagem.classify(client_message, history)

            models.save_classification(conversation_id, classification)

            models.update_conversation_state(
                conversation_id,
                current_stage="categoria",
                area=classification.get("area"),
                subcategory=classification.get("subcategory"),
                urgency=classification.get("urgency"),
                needs_human=int(bool(classification.get("needs_human"))),
            )

            response = self.categoria.deepen(
                client_message,
                history,
                classification
            )

            selected = "triagem + categoria"

        elif selected == "categoria":
            classification = self.triagem.classify(client_message, history)
            models.save_classification(conversation_id, classification)

            sensitive = self.sensivel.analyze(
                client_message,
                history,
                classification
            )

            if sensitive.get("action") == "encaminhar_humano":
                summary = self.resumo.summarize(
                    conversation.get("client_id", ""),
                    conversation_id,
                    history,
                    classification,
                    sensitive
                )

                models.save_summary(
                    conversation_id,
                    summary,
                    priority=sensitive.get("risk_level", "normal")
                )

                response = (
                    self.sensivel.safety_response(sensitive)
                    + "\n\nJá gerei um resumo interno para o advogado."
                )

                models.update_conversation_state(
                    conversation_id,
                    current_stage="resumo",
                    needs_human=1,
                    status="ready_for_human"
                )

            else:
                response = self.categoria.deepen(
                    client_message,
                    history,
                    classification
                )

                models.update_conversation_state(
                    conversation_id,
                    current_stage="categoria"
                )

        elif selected == "sensivel":
            classification = self.triagem.classify(client_message, history)

            sensitive = self.sensivel.analyze(
                client_message,
                history,
                classification
            )

            summary = self.resumo.summarize(
                conversation.get("client_id", ""),
                conversation_id,
                history,
                classification,
                sensitive
            )

            models.save_summary(
                conversation_id,
                summary,
                priority=sensitive.get("risk_level", "alto")
            )

            response = (
                self.sensivel.safety_response(sensitive)
                + "\n\nResumo do caso criado para encaminhamento."
            )

            models.update_conversation_state(
                conversation_id,
                current_stage="resumo",
                needs_human=1,
                status="ready_for_human"
            )

        elif selected == "resumo":
            classification = self.triagem.classify(client_message, history)

            sensitive = self.sensivel.analyze(
                client_message,
                history,
                classification
            )

            summary = self.resumo.summarize(
                conversation.get("client_id", ""),
                conversation_id,
                history,
                classification,
                sensitive
            )

            models.save_summary(
                conversation_id,
                summary,
                priority=sensitive.get("risk_level", "normal")
            )

            response = "Resumo criado para encaminhamento ao advogado humano."

            models.update_conversation_state(
                conversation_id,
                current_stage="resumo",
                needs_human=1,
                status="ready_for_human"
            )

        else:
            response = (
                "Não consegui decidir a próxima etapa. "
                "Vou encaminhar para atendimento humano."
            )

            models.update_conversation_state(
                conversation_id,
                needs_human=1,
                status="needs_review"
            )

        models.save_decision(
            conversation_id,
            decision["stage"],
            selected,
            decision["reason"],
            decision
        )

        models.save_message(
            conversation_id,
            role="assistant",
            content=response,
            agent=selected
        )

        logger.info(
            "Conversa %s | Agente %s | Motivo: %s",
            conversation_id,
            selected,
            decision["reason"]
        )

        return {
            "selected_agent": selected,
            "decision": decision,
            "response": response,
            "classification": classification,
            "sensitive": sensitive,
            "summary": summary,
        }

    def _decide_next_agent(
        self,
        conversation: dict[str, Any],
        history: list[dict[str, Any]],
        message: str
    ) -> dict[str, Any]:
        """
        Decide qual agente deve atuar.

        Estratégia:
        1. Usa regras locais para casos críticos e segurança.
        2. Usa estado da conversa para manter fluxo.
        3. Mantém a decisão transparente para demonstração acadêmica.
        """

        text = " ".join(
            [m.get("content", "") for m in history[-8:]] + [message]
        ).lower()

        stage = conversation.get("current_stage") or "recepcao"
        area = conversation.get("area")
        client_msgs = [m for m in history if m.get("role") == "client"]

        sensitive_terms = [
            "audiência",
            "audiencia",
            "amanhã",
            "amanha",
            "hoje",
            "preso",
            "prisão",
            "prisao",
            "ameaça",
            "ameaca",
            "intimação",
            "intimacao",
            "processo",
            "50 mil",
            "r$",
            "urgente",
            "violência",
            "violencia",
            "agressão",
            "agressao",
        ]

        summary_terms = [
            "quero falar com advogado",
            "quero falar com um advogado",
            "encaminhar advogado",
            "pode mandar para advogado",
            "preciso de advogado",
            "resumo",
        ]

        work_terms = [
            "demit",
            "fgts",
            "trabalho",
            "empresa",
            "grávida",
            "gravida",
            "carteira",
            "hora extra",
            "salário",
            "salario",
            "chefe",
            "patrão",
            "patrao",
            "justa causa",
        ]

        if any(t in text for t in sensitive_terms):
            return {
                "stage": stage,
                "selected_agent": "sensivel",
                "reason": (
                    "Mensagem contém prazo, risco, processo, ameaça, "
                    "violência, prisão ou valor alto."
                ),
            }

        if any(t in text for t in summary_terms):
            return {
                "stage": stage,
                "selected_agent": "resumo",
                "reason": (
                    "Cliente pediu encaminhamento ou resumo para advogado."
                ),
            }

        if (
            len(client_msgs) == 1
            and len(message.split()) <= 8
            and not any(t in text for t in work_terms)
        ):
            return {
                "stage": stage,
                "selected_agent": "recepcao",
                "reason": (
                    "Primeiro contato genérico; deve acolher antes de classificar."
                ),
            }

        if not area or stage in {"recepcao", "triagem"}:
            return {
                "stage": stage,
                "selected_agent": "triagem",
                "reason": (
                    "Ainda não existe categoria jurídica consolidada; "
                    "triagem deve classificar."
                ),
            }

        if stage == "categoria":
            return {
                "stage": stage,
                "selected_agent": "categoria",
                "reason": (
                    "Caso já categorizado; aprofundar dados faltantes."
                ),
            }

        return {
            "stage": stage,
            "selected_agent": "categoria",
            "reason": (
                "Fluxo padrão: coletar mais informações antes de resumo."
            ),
        }