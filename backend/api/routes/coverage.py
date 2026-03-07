"""
/api/coverage — Coverage rules and analysis endpoints
"""
from fastapi import APIRouter, HTTPException
from agents.tools import check_georgia_minimums, calculate_coverage_score

router = APIRouter()


@router.get("/georgia-minimums")
async def get_georgia_minimums(type: str = "auto"):
    """Return Georgia state minimum insurance requirements"""
    valid_types = ["auto", "home", "umbrella", "flood"]
    if type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Type must be one of: {valid_types}")
    return check_georgia_minimums(type)


@router.post("/score")
async def score_coverage(payload: dict):
    """Calculate a coverage health score for a given profile"""
    try:
        return calculate_coverage_score(**payload)
    except TypeError as e:
        raise HTTPException(status_code=400, detail=str(e))
