"""BrainyWorks – Tenant Router: Manage branding and white-label settings."""
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import TenantUpdate
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_owner

router = APIRouter()

@router.get("/settings")
async def get_tenant_settings(
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    """Fetch white-label settings for the current tenant."""
    tenant = await db.tenants.find_one({"tenant_id": current_user["tenant_id"]})
    if not tenant:
        # Default settings if none found
        return {
            "brand_name": "BrainyWorks",
            "primary_color": "#6366f1",
            "font_family": "Inter"
        }
    return tenant.get("branding", {})

@router.put("/settings")
async def update_tenant_settings(
    settings_in: TenantUpdate,
    current_user=Depends(require_owner),
    db=Depends(get_db)
):
    """Update branding/white-label settings."""
    update_data = {}
    if settings_in.branding:
        update_data["branding"] = settings_in.branding.dict()
    
    await db.tenants.update_one(
        {"tenant_id": current_user["tenant_id"]},
        {"$set": update_data},
        upsert=True
    )
    return {"message": "Settings updated successfully"}
