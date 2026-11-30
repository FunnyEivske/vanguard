"""V.A.N.G.U.A.R.D. Cost and Token Accounting Engine.

Tracks all token consumption, API calls, and estimated financial costs across:
- Local Ollama ($0.00 / 0,- NOK)
- Cloud Gemini & Claude API calls
- Background Gemini CLI agent missions

Enforces DAILY_BUDGET_NOK and MONTHLY_BUDGET_NOK limits with automatic fallback
to local offline intelligence when budget thresholds are reached.
"""

from __future__ import annotations

import os
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class CostRecord:
    id: int | None
    timestamp: float
    date_str: str  # YYYY-MM-DD
    month_str: str  # YYYY-MM
    source: str  # e.g., "gemini_cli", "llm_client", "persona_chat"
    persona_id: str  # "jarvis", "friday", "edith", "system"
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost_usd: float
    cost_nok: float
    task_id: str
    meta_json: str = "{}"


class CostTracker:
    """Persistent SQLite-backed token and financial cost accounting."""

    # Default USD -> NOK conversion rate (can be overridden via ENV: USD_NOK_RATE)
    DEFAULT_USD_NOK_RATE = 10.85

    # Pricing per 1,000,000 tokens (USD)
    # Local models cost exactly $0.00.
    MODEL_PRICING: dict[str, dict[str, float]] = {
        # Local models
        "ollama": {"input": 0.0, "output": 0.0},
        "gemma": {"input": 0.0, "output": 0.0},
        "dolphin": {"input": 0.0, "output": 0.0},
        "llama": {"input": 0.0, "output": 0.0},
        "qwen": {"input": 0.0, "output": 0.0},
        # Gemini Flash models
        "gemini-flash": {"input": 0.10, "output": 0.40},
        "gemini-3.5-flash-lite": {"input": 0.075, "output": 0.30},
        "gemini-3.8-flash": {"input": 0.15, "output": 0.60},
        "gemini-2.5-flash": {"input": 0.15, "output": 0.60},
        "gemini-1.5-flash": {"input": 0.15, "output": 0.60},
        # Gemini Pro models
        "gemini-pro": {"input": 1.25, "output": 5.00},
        "gemini-2.5-pro": {"input": 1.25, "output": 5.00},
        "gemini-1.5-pro": {"input": 1.25, "output": 5.00},
        # Anthropic Claude
        "claude-3-5-sonnet": {"input": 3.00, "output": 15.00},
        "claude-3-haiku": {"input": 0.25, "output": 1.25},
    }

    def __init__(self, db_path: Path | str | None = None) -> None:
        if db_path is None:
            db_dir = os.getenv("DB_DIR", "data/memory")
            self.db_path = str(Path(db_dir) / "household.db")
        else:
            self.db_path = str(db_path)

        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self.usd_nok_rate = float(os.getenv("USD_NOK_RATE", self.DEFAULT_USD_NOK_RATE))
        self.daily_budget_nok = float(os.getenv("DAILY_BUDGET_NOK", "25.0"))
        self.monthly_budget_nok = float(os.getenv("MONTHLY_BUDGET_NOK", "300.0"))

        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS token_accounting (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    date_str TEXT NOT NULL,
                    month_str TEXT NOT NULL,
                    source TEXT NOT NULL,
                    persona_id TEXT NOT NULL,
                    model TEXT NOT NULL,
                    prompt_tokens INTEGER NOT NULL,
                    completion_tokens INTEGER NOT NULL,
                    total_tokens INTEGER NOT NULL,
                    cost_usd REAL NOT NULL,
                    cost_nok REAL NOT NULL,
                    task_id TEXT NOT NULL,
                    meta_json TEXT DEFAULT '{}'
                )
                """
            )
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_token_date ON token_accounting (date_str)")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_token_month ON token_accounting (month_str)")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_token_persona ON token_accounting (persona_id)")

    def calculate_cost(
        self, model: str, prompt_tokens: int, completion_tokens: int
    ) -> tuple[float, float]:
        """Calculates cost in (USD, NOK) based on model rates."""
        model_lower = model.lower()
        matched_pricing = None

        for key, rates in self.MODEL_PRICING.items():
            if key in model_lower:
                matched_pricing = rates
                break

        if matched_pricing is None:
            # Default to standard flash pricing if unknown cloud model, or $0 if local
            if any(l in model_lower for l in ["ollama", "local", "dolphin", "gemma"]):
                matched_pricing = {"input": 0.0, "output": 0.0}
            else:
                matched_pricing = self.MODEL_PRICING["gemini-flash"]

        cost_usd = (
            (prompt_tokens / 1_000_000.0) * matched_pricing["input"]
            + (completion_tokens / 1_000_000.0) * matched_pricing["output"]
        )
        cost_nok = cost_usd * self.usd_nok_rate
        return cost_usd, cost_nok

    def record_usage(
        self,
        source: str,
        persona_id: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        task_id: str = "",
        meta_json: str = "{}",
    ) -> CostRecord:
        """Records an LLM or agent call with token and cost accounting."""
        cost_usd, cost_nok = self.calculate_cost(model, prompt_tokens, completion_tokens)
        now = time.time()
        dt = datetime.fromtimestamp(now, tz=timezone.utc)
        date_str = dt.strftime("%Y-%m-%d")
        month_str = dt.strftime("%Y-%m")
        total_tokens = prompt_tokens + completion_tokens

        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO token_accounting (
                    timestamp, date_str, month_str, source, persona_id,
                    model, prompt_tokens, completion_tokens, total_tokens,
                    cost_usd, cost_nok, task_id, meta_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now,
                    date_str,
                    month_str,
                    source,
                    persona_id,
                    model,
                    prompt_tokens,
                    completion_tokens,
                    total_tokens,
                    cost_usd,
                    cost_nok,
                    task_id,
                    meta_json,
                ),
            )
            record_id = cursor.lastrowid

        return CostRecord(
            id=record_id,
            timestamp=now,
            date_str=date_str,
            month_str=month_str,
            source=source,
            persona_id=persona_id,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost_usd=cost_usd,
            cost_nok=cost_nok,
            task_id=task_id,
            meta_json=meta_json,
        )

    def get_daily_summary(self, target_date: str | None = None) -> dict[str, Any]:
        """Returns daily aggregated statistics, costs, and budget health."""
        if not target_date:
            target_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        cursor = self.conn.execute(
            """
            SELECT 
                COUNT(*) as total_calls,
                COALESCE(SUM(prompt_tokens), 0) as total_prompt_tokens,
                COALESCE(SUM(completion_tokens), 0) as total_completion_tokens,
                COALESCE(SUM(total_tokens), 0) as total_tokens,
                COALESCE(SUM(cost_usd), 0.0) as total_cost_usd,
                COALESCE(SUM(cost_nok), 0.0) as total_cost_nok
            FROM token_accounting
            WHERE date_str = ?
            """,
            (target_date,),
        )
        row = cursor.fetchone()

        total_cost_nok = float(row["total_cost_nok"])
        pct_used = (total_cost_nok / self.daily_budget_nok * 100.0) if self.daily_budget_nok > 0 else 0.0

        if pct_used >= 100.0:
            status = "exceeded"
        elif pct_used >= 80.0:
            status = "warning"
        else:
            status = "healthy"

        # Model breakdown
        model_cursor = self.conn.execute(
            """
            SELECT model, COUNT(*) as count, SUM(total_tokens) as tokens, SUM(cost_nok) as nok
            FROM token_accounting
            WHERE date_str = ?
            GROUP BY model
            ORDER BY tokens DESC
            """,
            (target_date,),
        )
        models = [
            {
                "model": r["model"],
                "calls": r["count"],
                "tokens": r["tokens"],
                "cost_nok": round(float(r["nok"]), 2),
            }
            for r in model_cursor.fetchall()
        ]

        # Persona breakdown
        persona_cursor = self.conn.execute(
            """
            SELECT persona_id, COUNT(*) as count, SUM(total_tokens) as tokens, SUM(cost_nok) as nok
            FROM token_accounting
            WHERE date_str = ?
            GROUP BY persona_id
            ORDER BY tokens DESC
            """,
            (target_date,),
        )
        personas = [
            {
                "persona_id": r["persona_id"],
                "calls": r["count"],
                "tokens": r["tokens"],
                "cost_nok": round(float(r["nok"]), 2),
            }
            for r in persona_cursor.fetchall()
        ]

        return {
            "date": target_date,
            "total_calls": row["total_calls"],
            "total_prompt_tokens": row["total_prompt_tokens"],
            "total_completion_tokens": row["total_completion_tokens"],
            "total_tokens": row["total_tokens"],
            "total_cost_usd": round(float(row["total_cost_usd"]), 4),
            "total_cost_nok": round(total_cost_nok, 2),
            "daily_budget_nok": self.daily_budget_nok,
            "percent_used": round(pct_used, 1),
            "budget_status": status,
            "models": models,
            "personas": personas,
        }

    def get_monthly_summary(self, target_month: str | None = None) -> dict[str, Any]:
        """Returns monthly aggregated statistics, costs, and budget health."""
        if not target_month:
            target_month = datetime.now(timezone.utc).strftime("%Y-%m")

        cursor = self.conn.execute(
            """
            SELECT 
                COUNT(*) as total_calls,
                COALESCE(SUM(total_tokens), 0) as total_tokens,
                COALESCE(SUM(cost_usd), 0.0) as total_cost_usd,
                COALESCE(SUM(cost_nok), 0.0) as total_cost_nok
            FROM token_accounting
            WHERE month_str = ?
            """,
            (target_month,),
        )
        row = cursor.fetchone()

        total_cost_nok = float(row["total_cost_nok"])
        pct_used = (total_cost_nok / self.monthly_budget_nok * 100.0) if self.monthly_budget_nok > 0 else 0.0

        if pct_used >= 100.0:
            status = "exceeded"
        elif pct_used >= 80.0:
            status = "warning"
        else:
            status = "healthy"

        return {
            "month": target_month,
            "total_calls": row["total_calls"],
            "total_tokens": row["total_tokens"],
            "total_cost_usd": round(float(row["total_cost_usd"]), 4),
            "total_cost_nok": round(total_cost_nok, 2),
            "monthly_budget_nok": self.monthly_budget_nok,
            "percent_used": round(pct_used, 1),
            "budget_status": status,
        }

    def can_proceed_cloud(self, estimated_nok: float = 0.05) -> tuple[bool, str]:
        """Guards against budget overruns.
        
        Returns (True, "OK") if safe, or (False, reason) if fallback to local Ollama is required.
        """
        daily = self.get_daily_summary()
        if (daily["total_cost_nok"] + estimated_nok) > self.daily_budget_nok:
            return (
                False,
                f"Dagsbudsjett ({self.daily_budget_nok:.2f} NOK) nådd. Brukt: {daily['total_cost_nok']:.2f} NOK.",
            )

        monthly = self.get_monthly_summary()
        if (monthly["total_cost_nok"] + estimated_nok) > self.monthly_budget_nok:
            return (
                False,
                f"Månedsbudsjett ({self.monthly_budget_nok:.2f} NOK) nådd. Brukt: {monthly['total_cost_nok']:.2f} NOK.",
            )

        return True, "OK"
