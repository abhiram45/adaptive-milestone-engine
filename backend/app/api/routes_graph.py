from fastapi import APIRouter, Query
from backend.app.schemas.graph import LearningPathResponse
from backend.app.services.graph_service import generate_and_get_learning_path, get_existing_learning_path

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("/learning-path", response_model=LearningPathResponse)
def get_learning_path_route(generate: bool = Query(default=False)):
    if not generate:
        return get_existing_learning_path()
    # When generate=True we must ensure the graph is valid before responding.
    from fastapi import HTTPException, status
    try:
        path_data = generate_and_get_learning_path()
        
        # Sequentially generate core node contents so that they are finalized before branch selection.
        print("\n=== Generating core node contents for learning path ===", flush=True)
        from pipeline.run_node_generation import main as run_node_generation
        run_node_generation()
        
        return path_data
    except Exception as exc:
        # If the generator failed after all retries, propagate a clear error.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Learning‑path generation failed: {exc}",
        )