"""SQLite repository for HR score override audit logging."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
from pathlib import Path
import sqlite3
from typing import Any


logger = logging.getLogger(__name__)
DEFAULT_DB_PATH = Path("outputs") / "overrides.db"


class OverrideRepository:
    """Persist and retrieve human score override records."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        """Create the SQLite database and overrides table if needed."""

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def save_override(
        self,
        candidate_name: str,
        original_score: float,
        updated_score: float,
        override_reason: str | None = None,
        reason: str | None = None,
    ) -> int:
        """Save an HR override record and return its database ID."""

        final_reason = override_reason if override_reason is not None else reason
        self._validate_override(
            candidate_name,
            original_score,
            updated_score,
            final_reason,
        )
        timestamp = datetime.now(timezone.utc).isoformat()

        try:
            with sqlite3.connect(self.db_path, timeout=10) as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO overrides (
                        candidate_name,
                        original_score,
                        updated_score,
                        override_reason,
                        timestamp
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        candidate_name.strip(),
                        float(original_score),
                        float(updated_score),
                        str(final_reason).strip(),
                        timestamp,
                    ),
                )
                connection.commit()
                return int(cursor.lastrowid)
        except sqlite3.Error as exc:
            logger.exception("Failed to save override: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to save override.") from exc

    def get_overrides(self) -> list[dict[str, Any]]:
        """Return all HR override records in newest-first order."""

        try:
            with sqlite3.connect(self.db_path, timeout=10) as connection:
                connection.row_factory = sqlite3.Row
                rows = connection.execute(
                    """
                    SELECT
                        id,
                        candidate_name,
                        original_score,
                        updated_score,
                        override_reason,
                        timestamp
                    FROM overrides
                    ORDER BY timestamp DESC
                    """
                ).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            logger.exception("Failed to fetch overrides: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to fetch overrides.") from exc

    def _initialize_database(self) -> None:
        """Create the overrides table if it does not already exist."""

        try:
            with sqlite3.connect(self.db_path, timeout=10) as connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS overrides (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        candidate_name TEXT NOT NULL,
                        original_score REAL NOT NULL,
                        updated_score REAL NOT NULL,
                        override_reason TEXT NOT NULL,
                        timestamp TEXT NOT NULL
                    )
                    """
                )
                connection.commit()
        except sqlite3.Error as exc:
            logger.exception("Failed to initialize override database: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to initialize override database.") from exc

    @staticmethod
    def _validate_override(
        candidate_name: str,
        original_score: float,
        updated_score: float,
        override_reason: str,
    ) -> None:
        """Validate override inputs before database insertion."""

        if not candidate_name or not candidate_name.strip():
            raise ValueError("Candidate name is required.")
        if not override_reason or not override_reason.strip():
            raise ValueError("Override reason is required.")
        for label, score in (
            ("original_score", original_score),
            ("updated_score", updated_score),
        ):
            value = float(score)
            if value < 0 or value > 100:
                raise ValueError(f"{label} must be between 0 and 100.")
