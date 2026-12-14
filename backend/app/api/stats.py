"""Anonymous aggregate statistics endpoint."""

from fastapi import APIRouter

from app.db.database import get_stats_summary
from app.schemas.feedback import StatsResponse

router = APIRouter(tags=["stats"])


@router.get("/api/stats", response_model=StatsResponse)
async def read_stats() -> StatsResponse:
    """Return anonymous aggregate check counts and verdict distribution."""
    summary = await get_stats_summary()
    return StatsResponse(**summary)
