import os
import json
from datetime import datetime, timezone
import pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

class SimulationAuditLog(Base):
    """Immutable compliance record of every underwriting batch run."""
    __tablename__ = "simulation_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    policy_version = Column(String(50), nullable=False)
    total_applications = Column(Integer, nullable=False)
    approved_count = Column(Integer, nullable=False)
    approval_rate = Column(Float, nullable=False)
    thresholds_json = Column(Text, nullable=False)

class AuditRepository:
    def __init__(self):
        # Reads cloud Postgres URL if set; otherwise safely falls back to local SQLite
        db_url = os.getenv("DATABASE_URL", "sqlite:///local_audit.db")
        # Fix legacy 'postgres://' prefix used by some cloud providers
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql://", 1)

        self.engine = create_engine(db_url, future=True)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def log_simulation(self, policy_id: str, thresholds: dict, evaluated_df: pd.DataFrame) -> None:
        total = len(evaluated_df)
        approved = int((evaluated_df["Decision"] == "Approved").sum())
        rate = round((approved / total) * 100, 2) if total > 0 else 0.0

        with self.Session() as session:
            entry = SimulationAuditLog(
                policy_version=policy_id,
                total_applications=total,
                approved_count=approved,
                approval_rate=rate,
                thresholds_json=json.dumps(thresholds),
            )
            session.add(entry)
            session.commit()

    def get_recent_audits(self, limit: int = 10) -> pd.DataFrame:
        query = f"SELECT * FROM simulation_audit_logs ORDER BY id DESC LIMIT {limit}"
        return pd.read_sql(query, self.engine)

