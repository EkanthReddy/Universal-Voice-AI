from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db
from app.models import Agent
from app.schemas import AgentCreate, AgentRead

DEV_TENANT_ID = "00000000-0000-0000-0000-000000000001"


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Universal Voice AI API",
    version="0.1.0",
    description="Agent configuration API for the Universal Voice AI development application.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url=None,
)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "universal-voice-ai-api", "environment": settings.environment}


@app.get("/api/v1/agents", response_model=list[AgentRead], tags=["agents"])
def list_agents(db: Session = Depends(get_db)) -> list[Agent]:
    query = select(Agent).where(Agent.tenant_id == DEV_TENANT_ID).order_by(Agent.created_at.desc())
    return list(db.scalars(query).all())


@app.post(
    "/api/v1/agents",
    response_model=AgentRead,
    status_code=status.HTTP_201_CREATED,
    tags=["agents"],
)
def create_agent(payload: AgentCreate, db: Session = Depends(get_db)) -> Agent:
    agent = Agent(tenant_id=DEV_TENANT_ID, **payload.model_dump())
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


@app.get("/api/v1/agents/{agent_id}", response_model=AgentRead, tags=["agents"])
def get_agent(agent_id: UUID, db: Session = Depends(get_db)) -> Agent:
    query = select(Agent).where(Agent.id == agent_id, Agent.tenant_id == DEV_TENANT_ID)
    agent = db.scalar(query)
    if agent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    return agent
