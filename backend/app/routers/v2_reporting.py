"""
BrainyWorks – Reporting Router (v2)
Exposes the AI report generation endpoint.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.reporting.reporting_agent import reporting_agent

router = APIRouter()

class ReportRequest(BaseModel):
    report_type: str = "Weekly Sales Summary"

@router.post("/generate")
async def generate_report(
    req: ReportRequest,
    current_user=Depends(get_current_user)
):
    """
    POST /api/v2/reports/generate
    Generates an AI-powered sales report and stores it in AnalyticsSnapshots.
    """
    try:
        report = await reporting_agent.generate_report(
            tenant_id=current_user["tenant_id"],
            report_type=req.report_type
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
