"""
BrainyWorks – AI Report Generation Engine
Aggregates CRM data and generates executive-level automated sales reports.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from app.core.database import get_db
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class ReportingAgent:
    def __init__(self):
        self.db = get_db()

    async def generate_report(self, tenant_id: str, report_type: str = "Weekly Sales Summary") -> Dict[str, Any]:
        """
        Flow: Fetch data -> Compute Metrics -> AI Summary -> Store -> Return.
        """
        try:
            # 1. Fetch Data
            data = await self._fetch_raw_data(tenant_id)
            
            # 2. Compute Structured Metrics
            metrics = self._calculate_metrics(data)
            
            # 3. Send to LLMProvider for AI Insight
            prompt = f"""
            Analyze these sales metrics and provide a management-level summary.
            
            Report Type: {report_type}
            Metrics JSON:
            {json.dumps(metrics, indent=2)}
            
            Return ONLY JSON:
            {{
                "summary": "Executive summary of performance",
                "recommendations": ["Step 1", "Step 2", "Step 3"]
            }}
            """
            
            ai_data = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are an expert sales analyst delivering reports to a CEO.",
                temperature=0.3,
                structured=True
            )
            
            # 4. Final Report Assembly
            report = {
                "tenant_id": tenant_id,
                "report_type": report_type,
                "timestamp": datetime.utcnow(),
                "metrics": metrics,
                "summary": ai_data.get("summary", "No summary generated."),
                "recommendations": ai_data.get("recommendations", [])
            }
            
            # 5. Store in AnalyticsSnapshots
            await self.db.analytics_snapshots.insert_one(report)
            
            # 6. Format for return (remove _id for serializability)
            if "_id" in report:
                report["id"] = str(report.pop("_id"))
                
            return report

        except Exception as e:
            logger.error(f"Report Generation Error: {e}")
            raise Exception(f"Failed to generate report: {str(e)}")

    async def _fetch_raw_data(self, tenant_id: str) -> Dict[str, List[Any]]:
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        
        leads = await self.db.leads.find({"tenant_id": tenant_id}).to_list(1000)
        calls = await self.db.call_logs.find({
            "tenant_id": tenant_id, 
            "timestamp": {"$gte": seven_days_ago}
        }).to_list(1000)
        
        campaigns = await self.db.campaign_runs.find({
            "tenant_id": tenant_id,
            "timestamp": {"$gte": seven_days_ago}
        }).to_list(1000)
        
        return {"leads": leads, "calls": calls, "campaigns": campaigns}

    def _calculate_metrics(self, data: Dict[str, List[Any]]) -> Dict[str, Any]:
        leads = data["leads"]
        calls = data["calls"]
        
        total_leads = len(leads)
        active_pipeline = len([l for l in leads if l.get("status") in ["Interested", "Qualified", "Proposal Sent"]])
        conv_rate = (active_pipeline / total_leads * 100) if total_leads > 0 else 0
        
        return {
            "total_leads_in_crm": total_leads,
            "active_pipeline_count": active_pipeline,
            "conversion_rate_percentage": round(conv_rate, 2),
            "calls_last_7_days": len(calls),
            "campaign_runs_last_7_days": len(data["campaigns"]),
            "avg_lead_score": round(sum(l.get("score", 0) for l in leads) / total_leads, 2) if total_leads > 0 else 0
        }

# Singleton instance
reporting_agent = ReportingAgent()
