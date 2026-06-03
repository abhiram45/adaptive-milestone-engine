from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.app.api.routes_course import router as course_router
from backend.app.api.routes_graph import router as graph_router
from backend.app.api.routes_quiz import router as quiz_router
from backend.app.api.routes_state import router as state_router

from backend.app.api.routes_generated import router as generated_router
from backend.app.api.routes_youtube import router as youtube_router
from backend.app.api.routes_post_quiz import router as post_quiz_router
from backend.app.api.routes_summary import router as summary_router

app = FastAPI(title="Adaptive Course Engine API")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
AUDIO_DIR = PROJECT_ROOT / "data" / "intermediate" / "audio"

if AUDIO_DIR.exists():
    app.mount("/media/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(course_router)
app.include_router(quiz_router)
app.include_router(graph_router)
app.include_router(state_router)
app.include_router(generated_router)
app.include_router(youtube_router)
app.include_router(post_quiz_router)
app.include_router(summary_router)


@app.get("/health")
def health():
    return {"status": "ok"}