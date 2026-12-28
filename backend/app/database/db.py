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




def save_result(result: dict):
    with Session(engine) as session:
        session.add(AssessmentResult(**result))
        session.commit()


def load_history() -> list[dict]:
    with Session(engine) as session:
        rows = session.scalars(select(AssessmentResult).order_by(AssessmentResult.id))
        return [{"topic": r.topic, "score": r.score, "total": r.total,
                 "mistakes": r.mistakes} for r in rows]



class ProfileRecord(Base):
    __tablename__ = "student_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[dict] = mapped_column(JSON)


class PlanRecord(Base):
    __tablename__ = "study_plans"
    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[dict] = mapped_column(JSON)


def _save(model, data: dict):
    with Session(engine) as session:
        session.add(model(data=data))
        session.commit()


def _latest(model):
    with Session(engine) as session:
        row = session.scalars(select(model).order_by(model.id.desc()).limit(1)).first()
        return row.data if row else None


def save_profile(data): _save(ProfileRecord, data)
def load_profile(): return _latest(ProfileRecord)
def save_plan(data): _save(PlanRecord, data)
def load_plan(): return _latest(PlanRecord)