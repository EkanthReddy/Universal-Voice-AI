from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_context, hash_password, require_editor, verify_password
from app.config import settings
from app.database import Base, engine, get_db
from app.models import Agent, Membership, User, Workspace
from app.schemas import AgentCreate, AgentRead, AgentUpdate, AuthResponse, LoginRequest, SignupRequest, UserRead, WorkspaceCreate, WorkspaceRead, WorkspaceUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.environment.lower() in {"production", "prod"}:
        if settings.auth_secret_key.startswith("development-only") or len(settings.auth_secret_key) < 32:
            raise RuntimeError("Set a strong AUTH_SECRET_KEY before production startup")
        if not settings.cors_origins.strip():
            raise RuntimeError("Set explicit CORS_ORIGINS before production startup")
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Universal Voice AI API",
    version="0.2.0",
    description="Workspace-scoped agent configuration and authentication API.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url=None,
)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Workspace-ID"],
    )


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
    return response


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "universal-voice-ai-api", "environment": settings.environment}


@app.post("/api/v1/auth/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED, tags=["auth"])
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    workspace = Workspace(name=payload.workspace_name.strip())
    db.add_all([user, workspace])
    db.flush()
    membership = Membership(user_id=user.id, workspace_id=workspace.id, role="owner")
    db.add(membership)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    db.refresh(user)
    db.refresh(workspace)
    return AuthResponse(
        access_token=create_access_token(user.id, workspace.id),
        user=UserRead.model_validate(user),
        workspace=WorkspaceRead(id=workspace.id, name=workspace.name, role="owner"),
    )


@app.post("/api/v1/auth/login", response_model=AuthResponse, tags=["auth"])
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    membership = db.scalar(
        select(Membership).where(Membership.user_id == user.id).order_by(Membership.created_at.asc())
    )
    if membership is None:
        raise HTTPException(status_code=403, detail="No workspace membership is configured")
    workspace = db.get(Workspace, membership.workspace_id)
    if workspace is None:
        raise HTTPException(status_code=403, detail="Workspace is unavailable")
    return AuthResponse(
        access_token=create_access_token(user.id, workspace.id),
        user=UserRead.model_validate(user),
        workspace=WorkspaceRead(id=workspace.id, name=workspace.name, role=membership.role),
    )


@app.get("/api/v1/auth/me", tags=["auth"])
def me(context=Depends(get_current_context)):
    user, workspace, membership = context
    return {
        "user": UserRead.model_validate(user),
        "workspace": WorkspaceRead(id=workspace.id, name=workspace.name, role=membership.role),
    }


@app.get("/api/v1/agents", response_model=list[AgentRead], tags=["agents"])
def list_agents(context=Depends(get_current_context), db: Session = Depends(get_db)) -> list[Agent]:
    _, workspace, _ = context
    query = select(Agent).where(Agent.tenant_id == str(workspace.id)).order_by(Agent.created_at.desc())
    return list(db.scalars(query).all())


@app.post(
    "/api/v1/agents",
    response_model=AgentRead,
    status_code=status.HTTP_201_CREATED,
    tags=["agents"],
)
def create_agent(payload: AgentCreate, context=Depends(require_editor), db: Session = Depends(get_db)) -> Agent:
    _, workspace, _ = context
    agent = Agent(tenant_id=str(workspace.id), **payload.model_dump())
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


@app.get("/api/v1/agents/{agent_id}", response_model=AgentRead, tags=["agents"])
def get_agent(agent_id: UUID, context=Depends(get_current_context), db: Session = Depends(get_db)) -> Agent:
    _, workspace, _ = context
    query = select(Agent).where(Agent.id == agent_id, Agent.tenant_id == str(workspace.id))
    agent = db.scalar(query)
    if agent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    return agent


@app.patch("/api/v1/agents/{agent_id}", response_model=AgentRead, tags=["agents"])
def update_agent(
    agent_id: UUID,
    payload: AgentUpdate,
    context=Depends(require_editor),
    db: Session = Depends(get_db),
) -> Agent:
    _, workspace, _ = context
    agent = db.scalar(
        select(Agent).where(Agent.id == agent_id, Agent.tenant_id == str(workspace.id))
    )
    if agent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields supplied for update")
    for field, value in changes.items():
        setattr(agent, field, value)
    db.commit()
    db.refresh(agent)
    return agent


@app.get("/api/v1/workspaces", response_model=list[WorkspaceRead], tags=["workspaces"])
def list_workspaces(context=Depends(get_current_context), db: Session = Depends(get_db)):
    user, _, _ = context
    rows = db.execute(
        select(Workspace, Membership.role)
        .join(Membership, Membership.workspace_id == Workspace.id)
        .where(Membership.user_id == user.id)
        .order_by(Workspace.created_at.asc())
    ).all()
    return [WorkspaceRead(id=workspace.id, name=workspace.name, role=role) for workspace, role in rows]


@app.post("/api/v1/workspaces", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED, tags=["workspaces"])
def create_workspace(payload: WorkspaceCreate, context=Depends(get_current_context), db: Session = Depends(get_db)):
    user, _, _ = context
    workspace = Workspace(name=payload.name)
    db.add(workspace)
    db.flush()
    membership = Membership(user_id=user.id, workspace_id=workspace.id, role="owner")
    db.add(membership)
    db.commit()
    db.refresh(workspace)
    return WorkspaceRead(id=workspace.id, name=workspace.name, role="owner")


@app.patch("/api/v1/workspaces/current", response_model=WorkspaceRead, tags=["workspaces"])
def update_current_workspace(
    payload: WorkspaceUpdate,
    context=Depends(get_current_context),
    db: Session = Depends(get_db),
):
    _, workspace, membership = context
    if membership.role != "owner":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only workspace owners can rename this workspace")
    workspace.name = payload.name
    db.commit()
    db.refresh(workspace)
    return WorkspaceRead(id=workspace.id, name=workspace.name, role=membership.role)
