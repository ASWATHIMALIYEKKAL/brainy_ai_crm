"""BrainyWorks – Pydantic Models for all MongoDB collections."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum
from bson import ObjectId

# ─── ObjectId helper ────────────────────────────────────────────────────
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

# ─── Enums ───────────────────────────────────────────────────────────────
class UserRole(str, Enum):
    owner = "owner"
    agent = "agent"
    viewer = "viewer"

class LeadSource(str, Enum):
    website = "website"
    whatsapp = "whatsapp"
    meta_ads = "meta_ads"
    google_ads = "google_ads"
    manual = "manual"

class LeadStatus(str, Enum):
    new = "new"
    contacted = "contacted"
    qualified = "qualified"
    proposal = "proposal"
    won = "won"
    lost = "lost"

class ConversationChannel(str, Enum):
    website_chat = "website_chat"
    whatsapp = "whatsapp"
    email = "email"
    phone = "phone"

class ConversationStatus(str, Enum):
    open = "open"
    closed = "closed"
    waiting = "waiting"

class MessageSender(str, Enum):
    lead = "lead"
    agent = "agent"
    ai = "ai"

class CampaignType(str, Enum):
    email = "email"
    sms = "sms"
    whatsapp = "whatsapp"

class CampaignStatus(str, Enum):
    draft = "draft"
    active = "active"
    paused = "paused"
    completed = "completed"

class AgentType(str, Enum):
    qualification = "qualification"
    followup = "followup"
    chatbot = "chatbot"
    calling = "calling"
    reporting = "reporting"
    insight = "insight"

class DocType(str, Enum):
    faq = "faq"
    product = "product"
    policy = "policy"
    script = "script"

class SubscriptionPlan(str, Enum):
    starter = "starter"
    growth = "growth"
    pro = "pro"

class SubscriptionStatus(str, Enum):
    active = "active"
    trial = "trial"
    expired = "expired"
    cancelled = "cancelled"

# ─── User ────────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: UserRole = UserRole.agent
    tenant_id: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    tenant_id: str
    is_active: bool
    created_at: datetime

# ─── Lead ────────────────────────────────────────────────────────────────
class LeadCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    source: LeadSource = LeadSource.manual
    tags: List[str] = []
    custom_fields: dict = {}
    assigned_to: Optional[str] = None

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[LeadStatus] = None
    tags: Optional[List[str]] = None
    custom_fields: Optional[dict] = None
    assigned_to: Optional[str] = None
    next_followup: Optional[datetime] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    requirement: Optional[str] = None
    interest_level: Optional[str] = None
    intent: Optional[str] = None
    qualification_status: Optional[str] = None
    deal_value: Optional[float] = 0.0
    expected_close_date: Optional[datetime] = None

class LeadResponse(BaseModel):
    id: str
    name: str
    email: Optional[str]
    phone: Optional[str]
    source: str
    status: str
    score: float
    conversion_probability: float
    tags: List[str]
    tenant_id: str
    budget: Optional[str] = None
    timeline: Optional[str] = None
    requirement: Optional[str] = None
    interest_level: Optional[str] = None
    intent: Optional[str] = None
    qualification_status: Optional[str] = None
    deal_value: Optional[float] = 0.0
    expected_close_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

# ─── Conversation ─────────────────────────────────────────────────────────
class ConversationCreate(BaseModel):
    lead_id: str
    channel: ConversationChannel = ConversationChannel.website_chat

class ConversationResponse(BaseModel):
    id: str
    lead_id: str
    channel: str
    status: str
    ai_handled: bool
    sentiment_score: float
    created_at: datetime

# ─── Message ─────────────────────────────────────────────────────────────
class MessageCreate(BaseModel):
    content: str
    message_type: str = "text"
    sender: MessageSender = MessageSender.agent

class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    sender: str
    content: str
    message_type: str
    lead_id: Optional[str] = None
    created_at: datetime

class MessageSendRequest(BaseModel):
    conversation_id: str
    content: str
    sender: MessageSender = MessageSender.agent
    message_type: str = "text"

# ─── Campaign ─────────────────────────────────────────────────────────────
class CampaignCreate(BaseModel):
    name: str
    type: CampaignType
    target_filters: dict = {}
    message_template: str
    schedule: dict = {}

class CampaignResponse(BaseModel):
    id: str
    name: str
    type: str
    status: str
    created_at: datetime

# ─── Knowledge Base ───────────────────────────────────────────────────────
class KBDocCreate(BaseModel):
    title: str
    content: str
    doc_type: DocType = DocType.faq

class KBSearchRequest(BaseModel):
    query: str
    top_k: int = 5

# ─── Analytics ────────────────────────────────────────────────────────────
class AnalyticsDashboard(BaseModel):
    total_leads: int
    new_leads_today: int
    qualified_leads: int
    conversion_rate: float
    avg_score: float
    pipeline_by_status: dict

# ─── Subscription ─────────────────────────────────────────────────────────
class SubscriptionCreate(BaseModel):
    plan: SubscriptionPlan
    billing_cycle: str = "monthly"

# ─── Tenant & White-label ──────────────────────────────────────────────
class TenantBranding(BaseModel):
    brand_name: str
    logo_url: Optional[str] = None
    primary_color: str = "#6366f1"
    font_family: str = "Inter"
    custom_domain: Optional[str] = None

class TenantCreate(BaseModel):
    name: str
    branding: TenantBranding

class TenantUpdate(BaseModel):
    name: Optional[str] = None
    branding: Optional[TenantBranding] = None

# ─── Agent Action ─────────────────────────────────────────────────────────
class AgentActionCreate(BaseModel):
    agent_type: AgentType
    lead_id: Optional[str] = None
    action: str
    input: dict = {}
    output: dict = {}
    status: str = "pending"
