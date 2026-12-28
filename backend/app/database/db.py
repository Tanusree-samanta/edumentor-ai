import os

from dotenv import load_dotenv
from sqlalchemy import JSON, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL", "postgresql+psycopg://localhost/edumentor"))


class Base(DeclarativeBase):
    pass


class AssessmentResult(Base):
    __tablename__ = "assessment_results"
    id: Mapped[int] = mapped_column(primary_key=True)  # unique ID per attempt
    topic: Mapped[str]
    score: Mapped[int]
    total: Mapped[int]
    mistakes: Mapped[list] = mapped_column(JSON)


Base.metadata.create_all(engine)


def save_result(result: dict):
    with Session(engine) as session:
        session.add(AssessmentResult(**result))
        session.commit()


def load_history() -> list[dict]:
    with Session(engine) as session:
        rows = session.scalars(select(AssessmentResult).order_by(AssessmentResult.id))
        return [{"topic": r.topic, "score": r.score, "total": r.total,
                 "mistakes": r.mistakes} for r in rows]