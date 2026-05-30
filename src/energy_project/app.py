"""FastAPI application factory for the energy demo."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import STATIC_DIR, TEMPLATE_DIR
from .modeling import load_model_bundle
from .scoring import score_asset
from .schemas import AssetInput

templates = Jinja2Templates(directory=str(TEMPLATE_DIR))


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Load the trained bundle once when the app starts."""

    application.state.model_bundle = load_model_bundle()
    yield


app = FastAPI(title="Energy & Manufacturing Demo", version="2.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint for Docker and hosting platforms."""

    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    """Serve the minimal black-and-white dashboard."""

    return templates.TemplateResponse(request=request, name="index.html", context={})


@app.post("/api/score")
def api_score(data: AssetInput) -> dict[str, object]:
    """Return model-backed scoring outputs for a single asset."""

    bundle = getattr(app.state, "model_bundle", None)
    return score_asset(data.model_dump(), bundle=bundle)
