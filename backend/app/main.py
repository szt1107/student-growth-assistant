"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from . import models  # Register all tables with the existing Base.
from .models import AssistantRun
from .database import Base, engine
from .routers import dashboard, constraints, data, execution, goals, growth, plan_explanations, plans, tasks, task_breakdown, time_rules, assistant, taxonomy, conversations, workspace, secretary, auth
from .account_middleware import AccountMiddleware, ALLOWED_ORIGINS
from .services.accounts import AccountStore
from .services.growth_migrations import apply_growth_migrations
from .services.growth_data import create_daily_backup
from .services.schema_migrations import upgrade_database
from .services.planning_state import get_or_create_planning_state
from .codex.speech import router as speech_router, speech_lifespan


class HealthResponse(BaseModel):
    status: str
    runtime: dict


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    if os.getenv("SGA_AUTO_BACKUP", "1") != "0":
        create_daily_backup(application.state.db_engine)
    # Schema changes run through versioned Alembic revisions, with backup first.
    upgrade_database(application.state.db_engine)
    with Session(application.state.db_engine) as session:
        apply_growth_migrations(session)
        get_or_create_planning_state(session)
        for run in session.query(AssistantRun).filter(AssistantRun.status=='running').all():
            run.status='interrupted'; run.phase='interrupted'
            if run.payload.get('kind') == 'conversation':
                output = session.get(models.AssistantMessage, run.payload.get('assistant_message_id'))
                if output:
                    output.content = {**(output.content or {}), 'status': 'interrupted'}
        session.commit()
    application.state.accounts = AccountStore(application.state.db_engine)
    from .services.claude_client import ai_client_session
    async with ai_client_session(), speech_lifespan(application):
        try:
            yield
        finally:
            from .services.conversation_runs import shutdown
            for workspace_engine in application.state.accounts.workspace_engines():
                await shutdown(workspace_engine)
                await assistant.shutdown_runs(workspace_engine)
            application.state.accounts.close()


app = FastAPI(title='Student Growth Assistant', version='3.0.0', lifespan=lifespan)
app.state.db_engine = engine
app.state.auth_required = True
app.add_middleware(AccountMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(ALLOWED_ORIGINS),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-Account-Id"],
)
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(task_breakdown.router)
app.include_router(tasks.router)
app.include_router(execution.router)
app.include_router(time_rules.router)
app.include_router(plans.router)
app.include_router(constraints.router)
app.include_router(plan_explanations.router)
app.include_router(assistant.router)
app.include_router(conversations.router)
app.include_router(workspace.router)
app.include_router(secretary.router)
app.include_router(taxonomy.categories_router)
app.include_router(taxonomy.preferences_router)
app.include_router(taxonomy.settings_router)
app.include_router(goals.router)
app.include_router(growth.router)
app.include_router(data.router)
from .codex.calendar_api import router as calendar_router
app.include_router(calendar_router)
from .codex import speech_realtime
app.include_router(speech_router)


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
def health() -> HealthResponse:
    # Code objects identify loaded code, not newer source bytes on disk. This
    # endpoint exposes only public runtime/clock metadata, never workspace data
    # or provider credentials. Demo launchers need this before anyone logs in.
    import hashlib
    import marshal
    from .services import conversation_tools,ai_skills
    available=True;hashes={}
    try:
        for name in ('core',*ai_skills.CAPABILITIES):
            hashes[name]=hashlib.sha256(ai_skills.load_skill(name).encode()).hexdigest()[:12]
    except Exception:available=False
    from .services.assistant_clock import clock_settings
    return HealthResponse(status="ok",runtime={'protocol':getattr(conversation_tools,'RUNTIME_PROTOCOL',None),
        'version':'3.0.0','clock':clock_settings(),
        'process_id':os.getpid(),'code_hash':hashlib.sha256(marshal.dumps(conversation_tools.prepare.__code__)).hexdigest()[:12],
        'skills_available':available,'skill_hashes':hashes})
