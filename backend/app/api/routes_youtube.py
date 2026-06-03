from fastapi import APIRouter, HTTPException

from backend.app.core.paths import YOUTUBE_COURSE_MANIFEST_PATH
from backend.app.services.youtube_service import get_youtube_node, load_youtube_manifest

router = APIRouter(prefix="/youtube", tags=["youtube"])


@router.get("/manifest")
def get_youtube_manifest():
    return load_youtube_manifest(YOUTUBE_COURSE_MANIFEST_PATH)


@router.get("/node/{node_id}")
def get_youtube_node_route(node_id: str):
    try:
        manifest = load_youtube_manifest(YOUTUBE_COURSE_MANIFEST_PATH)
        return get_youtube_node(manifest, node_id)
    except Exception as e:
        print(f"[routes_youtube] Error loading node {node_id}: {e}")
        raise HTTPException(status_code=404, detail=str(e))