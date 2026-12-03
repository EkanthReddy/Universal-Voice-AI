from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Agent
from app.schemas import AgentCreate, AgentRead

app = FastAPI(
    title="Universal Voice AI API",
    version="0.1.0",
    description="Initial API foundation for a multilingual voice-agent platform.",
)

# Development-only tenant scope. Replace with authenticated tenant context before
# enabling multiple organizations or deploying publicly.
DEV_TENANT_ID = "00000000-0000-0000-0000-000000000001"


@app.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "universal-voice-ai-api"}


@app.get("/api/v1/agents", response_model=list[AgentRead], tags=["agents"])
def list_agents(db: Session = Depends(get_db)):
    query = select(Agent).where(Agent.tenant_id == DEV_TENANT_ID).order_by(Agent.created_at.desc())
    return list(db.scalars(query).all())


@app.post(
    "/api/v1/agents",
    response_model=AgentRead,
    status_code=status.HTTP_201_CREATED,
    tags=["agents"],
)
def create_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    agent = Agent(tenant_id=DEV_TENANT_ID, **payload.model_dump())
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


@app.get("/api/v1/agents/{agent_id}", response_model=AgentRead, tags=["agents"])
def get_agent(agent_id: UUID, db: Session = Depends(get_db)):
    query = select(Agent).where(Agent.id == agent_id, Agent.tenant_id == DEV_TENANT_ID)
    agent = db.scalar(query)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent
