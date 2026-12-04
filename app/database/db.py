import json

from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, String, Integer, Boolean, DateTime, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{BASE_DIR / 'data_quality.db'}"


engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


class CheckHistory(Base):
    __tablename__ = "check_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255))
    total_rows: Mapped[int] = mapped_column(Integer)
    total_columns: Mapped[int] = mapped_column(Integer)
    missing_values: Mapped[int] = mapped_column(Integer)
    duplicates: Mapped[int] = mapped_column(Integer)
    total_errors: Mapped[int] = mapped_column(Integer)
    is_valid: Mapped[bool] = mapped_column(Boolean)
    errors: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now
    )


def init_db():
    Base.metadata.create_all(bind=engine)


def save_check(filename: str, report: dict):
    with SessionLocal() as session:
        record = CheckHistory(
            filename=filename,
            total_rows=report["total_rows"],
            total_columns=report["total_columns"],
            missing_values=report["missing_values"],
            duplicates=report["duplicates"],
            total_errors=report["total_errors"],
            is_valid=report["is_valid"],
            errors=json.dumps(report["errors"], ensure_ascii=False)
        )

        session.add(record)
        session.commit()

        return record.id


def get_history():
    with SessionLocal() as session:
        records = (
            session.query(CheckHistory)
            .order_by(CheckHistory.created_at.desc())
            .all()
        )

        return [
            {
                "id": record.id,
                "filename": record.filename,
                "total_rows": record.total_rows,
                "total_columns": record.total_columns,
                "missing_values": record.missing_values,
                "duplicates": record.duplicates,
                "total_errors": record.total_errors,
                "is_valid": record.is_valid,
                "errors": json.loads(record.errors),
                "created_at": record.created_at.strftime("%d.%m.%Y %H:%M")
            }
            for record in records
        ]
