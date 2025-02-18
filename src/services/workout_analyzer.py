async def get_analysis_history(user_id: int) -> list:
    """Get user's analysis history."""
    return []

async def get_progress_report(user_id: int, exercise_type: str) -> dict:
    """Get user's progress report."""
    return {"average_score": 0} 