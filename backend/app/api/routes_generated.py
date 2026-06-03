from fastapi import APIRouter, HTTPException

from backend.app.core.paths import GENERATED_COURSE_MANIFEST_PATH
from backend.app.services.generated_service import get_generated_node, load_generated_manifest

router = APIRouter(prefix="/generated", tags=["generated"])


@router.get("/manifest")
def get_generated_manifest():
    return load_generated_manifest(GENERATED_COURSE_MANIFEST_PATH)


@router.get("/node/{node_id}")
def get_generated_node_route(node_id: str):
    try:
        manifest = load_generated_manifest(GENERATED_COURSE_MANIFEST_PATH)
        return get_generated_node(manifest, node_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))