from __future__ import annotations
import json
from typing import Any
from database.connection import get_connection, init_db


def create_conversation(client_id: str) -> int:
    init_db()
    with get_connection() as conn:
        cur = conn.execute("INSERT INTO conversations (client_id) VALUES (?)", (client_id,))
        conn.commit()
        return int(cur.lastrowid)


def get_conversation(conversation_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM conversations WHERE id=?", (conversation_id,)).fetchone()
        return dict(row) if row else {}


def list_conversations(limit: int = 20) -> list[dict[str, Any]]:
    init_db()
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM conversations ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]


def save_message(conversation_id: int, role: str, content: str, agent: str | None = None) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages (conversation_id, role, agent, content) VALUES (?, ?, ?, ?)",
            (conversation_id, role, agent, content),
        )
        conn.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (conversation_id,))
        conn.commit()


def get_messages(conversation_id: int, limit: int = 30) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM messages WHERE conversation_id=? ORDER BY id ASC LIMIT ?",
            (conversation_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def update_conversation_state(conversation_id: int, **kwargs: Any) -> None:
    allowed = {"status", "current_stage", "area", "subcategory", "urgency", "needs_human"}
    data = {k: v for k, v in kwargs.items() if k in allowed}
    if not data:
        return
    fields = ", ".join([f"{k}=?" for k in data]) + ", updated_at=CURRENT_TIMESTAMP"
    values = list(data.values()) + [conversation_id]
    with get_connection() as conn:
        conn.execute(f"UPDATE conversations SET {fields} WHERE id=?", values)
        conn.commit()


def save_classification(conversation_id: int, payload: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO classifications
            (conversation_id, area, subcategory, urgency, keywords, missing_data, needs_human, reason)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                conversation_id,
                payload.get("area"),
                payload.get("subcategory"),
                payload.get("urgency"),
                json.dumps(payload.get("keywords", []), ensure_ascii=False),
                json.dumps(payload.get("missing_data", []), ensure_ascii=False),
                int(bool(payload.get("needs_human", False))),
                payload.get("reason"),
            ),
        )
        conn.commit()


def save_decision(conversation_id: int, stage: str, selected_agent: str, reason: str, raw_payload: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO agent_decisions (conversation_id, stage, selected_agent, reason, raw_payload) VALUES (?, ?, ?, ?, ?)",
            (conversation_id, stage, selected_agent, reason, json.dumps(raw_payload, ensure_ascii=False)),
        )
        conn.commit()


def save_summary(conversation_id: int, summary: str, priority: str = "normal") -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO lead_summaries (conversation_id, summary, priority) VALUES (?, ?, ?)",
            (conversation_id, summary, priority),
        )
        conn.execute("UPDATE conversations SET status='ready_for_human', needs_human=1, current_stage='resumo' WHERE id=?", (conversation_id,))
        conn.commit()


def get_latest_summary(conversation_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM lead_summaries WHERE conversation_id=? ORDER BY id DESC LIMIT 1", (conversation_id,)
        ).fetchone()
        return dict(row) if row else None
