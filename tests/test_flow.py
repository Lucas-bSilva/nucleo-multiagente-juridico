from database.connection import init_db
from database import models
from agents.orchestrator_agent import OrchestratorAgent


def test_demissao_gravida_flow():
    init_db()
    cid = models.create_conversation("pytest_cliente")
    orch = OrchestratorAgent()
    result = orch.handle_message(cid, "Fui demitida grávida e a empresa não pagou meu FGTS")
    assert "trabalhista" in str(result).lower()
    assert result["selected_agent"] in {"triagem + categoria", "sensivel"}


def test_sensitive_flow():
    init_db()
    cid = models.create_conversation("pytest_sensivel")
    orch = OrchestratorAgent()
    result = orch.handle_message(cid, "Tenho audiência amanhã em processo de 50 mil reais")
    assert result["selected_agent"] == "sensivel"
    assert result["summary"] is not None
