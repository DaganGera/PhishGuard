"""
PhishGuard AI OmniGuard — Feedback Endpoint
POST /feedback — logs user verdict, queues for retraining.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import get_logger
from app.db.crud import get_detection_by_id, log_feedback
from app.dependencies import get_db
from app.schemas.feedback import FeedbackRequest, FeedbackResponse

logger = get_logger("api.feedback")
router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    body: FeedbackRequest,
    db: AsyncSession = Depends(get_db),
) -> FeedbackResponse:
    """
    Submit user feedback on a detection.
    Marks whether the detection verdict was correct or incorrect.
    """
    # Verify detection exists
    detection = await get_detection_by_id(db, body.detection_id)
    if not detection:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Detection not found")

    feedback = await log_feedback(
        db=db,
        detection_id=body.detection_id,
        user_verdict=body.user_verdict,
        notes=body.notes,
    )

    logger.info(
        "Feedback submitted",
        extra={
            "extra_data": {
                "detection_id": str(body.detection_id),
                "user_verdict": body.user_verdict,
            }
        },
    )

    return FeedbackResponse(
        id=feedback.id,
        detection_id=feedback.detection_id,
        user_verdict=feedback.user_verdict,
    )
