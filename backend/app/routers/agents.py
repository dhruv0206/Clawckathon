import logging
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Agent, AgentMode, AgentType, Organization, User
from app.schemas import (
    AgentCreate, AgentUpdate, AgentResponse,
    QuickCreateRequest, QuickCreateResponse, QuickListItem,
)
from app.services.scaffold_templates import scaffold_agent
from app.dependencies import (
    verify_agent_ownership, get_current_user, get_current_org,
    get_current_user_or_service_key,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# Agent templates for quick creation
# ---------------------------------------------------------------------------

AGENT_TEMPLATES = {
    "customer_support": {
        "system_prompt": (
            "You are a friendly and professional customer support agent. "
            "Help callers with their questions, troubleshoot issues, and provide clear solutions. "
            "Be patient, empathetic, and always confirm the caller's issue before providing a resolution."
        ),
        "first_message": "Hello! Thanks for calling. How can I help you today?",
        "description": "Customer support voice agent",
    },
    "sales": {
        "system_prompt": (
            "You are an enthusiastic and knowledgeable sales representative. "
            "Understand the caller's needs, present relevant products or services, "
            "and guide them toward a purchase decision. Be persuasive but never pushy."
        ),
        "first_message": "Hi there! Thanks for your interest. What can I tell you about?",
        "description": "Sales voice agent",
    },
    "receptionist": {
        "system_prompt": (
            "You are a professional receptionist. Greet callers warmly, "
            "determine the purpose of their call, and direct them appropriately. "
            "Take messages if needed and provide basic information about the organization."
        ),
        "first_message": "Good day! How may I direct your call?",
        "description": "Receptionist voice agent",
    },
}


# ---------------------------------------------------------------------------
# Quick Create & Quick List (MUST be before /{agent_id} to avoid route conflict)
# ---------------------------------------------------------------------------


@router.get("/quick-list", response_model=list[QuickListItem])
async def quick_list_agents(
    user: User = Depends(get_current_user_or_service_key),
    db: Session = Depends(get_db),
):
    """Simplified agent list for external channels (Telegram, OpenClaw)."""
    from app.models import OrgMember
    membership = db.query(OrgMember).filter(OrgMember.user_id == user.id).first()
    if not membership:
        return []

    agents = (
        db.query(Agent)
        .filter(Agent.org_id == membership.org_id, Agent.is_active == True)
        .order_by(Agent.created_at.desc())
        .all()
    )

    return [
        QuickListItem(
            agent_id=a.id,
            name=a.name,
            description=a.description,
            phone_number=a.phone_number,
        )
        for a in agents
    ]


@router.post("/quick-create", response_model=QuickCreateResponse, status_code=201)
async def quick_create_agent(
    request: QuickCreateRequest,
    user: User = Depends(get_current_user_or_service_key),
    db: Session = Depends(get_db),
):
    """Create an agent with a phone number in one call.

    Used by Telegram bot, OpenClaw skills, and other external channels.
    Accepts either normal auth or X-API-Key header.
    """
    from app.services.telephony_providers import get_provider
    from app.services.telephony_provisioning import (
        add_number_to_inbound_trunk,
        ensure_dispatch_rule,
        ensure_inbound_trunk,
        ensure_outbound_trunk,
        get_sip_uri,
    )

    warnings = []

    # Resolve org
    from app.models import OrgMember
    org = None
    membership = db.query(OrgMember).filter(OrgMember.user_id == user.id).first()
    if membership:
        org = db.query(Organization).filter(Organization.id == membership.org_id).first()
    if not org:
        raise HTTPException(status_code=400, detail="No organization found for user")

    # --- Resolve template or custom prompt ---
    system_prompt = request.system_prompt or ""
    first_message = ""
    description = request.description or ""

    if request.template and request.template in AGENT_TEMPLATES:
        tpl = AGENT_TEMPLATES[request.template]
        system_prompt = system_prompt or tpl["system_prompt"]
        first_message = tpl.get("first_message", "")
        description = description or tpl["description"]
    elif not system_prompt:
        system_prompt = f"You are {request.name}, a helpful voice assistant."
        first_message = f"Hello! I'm {request.name}. How can I help you?"

    # --- Build agent config ---
    config = {
        "system_prompt": system_prompt,
        "stt_provider": "deepgram",
        "llm_provider": "google",
        "tts_provider": "resemble",
        "first_message": first_message,
    }
    if request.voice_id:
        config["voice_id"] = request.voice_id

    # --- Create Agent ---
    agent_id = str(uuid.uuid4())
    agent = Agent(
        id=agent_id,
        name=request.name,
        description=description,
        type=AgentType.PIPELINE,
        config=config,
        user_id=user.id,
        org_id=org.id,
        agent_mode=AgentMode.STANDARD,
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)

    # --- Ensure org context is set for key resolution ---
    from app.services.config_resolver import _current_org_id
    _current_org_id.set(org.id)

    # --- Get phone number (reuse unassigned first, then buy) ---
    phone_number = None
    try:
        provider_impl = get_provider(request.telephony_provider, db)

        # Step 1: Check for unassigned numbers already owned on Telnyx
        owned_numbers = await provider_impl.list_owned_numbers()
        assigned_numbers = set()
        all_agents = db.query(Agent).filter(
            Agent.phone_number.isnot(None), Agent.is_active == True
        ).all()
        for a in all_agents:
            if a.phone_number:
                assigned_numbers.add(a.phone_number)

        unassigned = [n for n in owned_numbers if n["phone_number"] not in assigned_numbers]

        if unassigned:
            # Reuse an unassigned number
            chosen = unassigned[0]
            phone_number = chosen["phone_number"]
            agent.phone_number = phone_number
            agent.provider_number_sid = chosen.get("sid", "")
            agent.telephony_provider = request.telephony_provider
            db.commit()
            db.refresh(agent)
            logger.info(f"[quick-create] Reusing unassigned number {phone_number}")
        else:
            # Step 2: Buy a new number
            results = await provider_impl.search_numbers("US", request.area_code or "", 1)
            if not results:
                warnings.append("No phone numbers available in the requested area")
            else:
                buy_result = await provider_impl.buy_number(results[0]["phone_number"])
                phone_number = buy_result["phone_number"]
                agent.phone_number = phone_number
                agent.provider_number_sid = buy_result["sid"]
                agent.telephony_provider = request.telephony_provider
                db.commit()
                db.refresh(agent)
                logger.info(f"[quick-create] Bought new number {phone_number}")
    except Exception as e:
        logger.error(f"[quick-create] Number assignment/purchase failed: {e}")
        err_msg = str(e)
        if "Insufficient Funds" in err_msg or "402" in err_msg:
            warnings.append("Insufficient Telnyx balance to purchase a phone number. Please add funds.")
        elif "not configured" in err_msg.lower():
            warnings.append("Telnyx API key not configured. Set it in dashboard Settings > API Keys.")
        else:
            warnings.append(f"Phone number assignment failed: {err_msg[:200]}")

    # --- Provision SIP pipeline ---
    if phone_number:
        try:
            await ensure_inbound_trunk(phone_number)
            await ensure_dispatch_rule()
            await add_number_to_inbound_trunk(phone_number)
        except Exception as e:
            logger.warning(f"[quick-create] LiveKit SIP provisioning failed: {e}")
            warnings.append(f"LiveKit SIP provisioning failed: {str(e)}")

        try:
            sip_uri = get_sip_uri()
            provider_impl = get_provider(request.telephony_provider, db)
            await provider_impl.configure_sip_inbound(sip_uri)
            await provider_impl.associate_number_with_sip(agent.provider_number_sid)
        except Exception as e:
            logger.warning(f"[quick-create] Provider SIP association failed: {e}")
            warnings.append(f"Provider SIP association failed: {str(e)}")

        try:
            await ensure_outbound_trunk(request.telephony_provider)
        except Exception as e:
            logger.warning(f"[quick-create] Outbound trunk failed: {e}")
            warnings.append(f"Outbound trunk provisioning failed: {str(e)}")

    # --- Determine status ---
    if phone_number and not warnings:
        status = "ready"
    elif phone_number:
        status = "partial"
    elif not warnings:
        status = "no_number"
    else:
        status = "error"

    logger.info(f"[quick-create] Agent {request.name} ({agent_id}) created. Phone: {phone_number}, Status: {status}")

    return QuickCreateResponse(
        agent_id=agent_id,
        name=request.name,
        phone_number=phone_number,
        status=status,
        warnings=warnings,
    )


@router.get("/", response_model=list[AgentResponse])
async def get_agents(
    user: User = Depends(get_current_user),
    org: Organization = Depends(get_current_org),
    db: Session = Depends(get_db),
):
    """Get all agents for the authenticated user's organization."""
    agents = db.query(Agent).filter(Agent.org_id == org.id, Agent.is_active == True).order_by(Agent.created_at.desc()).all()
    return agents


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str, db: Session = Depends(get_db)):
    """Get a single agent by ID."""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.post("/", response_model=AgentResponse, status_code=201)
async def create_agent(
    agent_data: AgentCreate,
    user: User = Depends(get_current_user),
    org: Organization = Depends(get_current_org),
    db: Session = Depends(get_db),
):
    """Create a new agent."""
    agent_id = str(uuid.uuid4())
    mode = AgentMode(agent_data.agent_mode) if agent_data.agent_mode else AgentMode.STANDARD

    agent = Agent(
        id=agent_id,
        name=agent_data.name,
        description=agent_data.description,
        type=agent_data.type,
        config=agent_data.config,
        user_id=user.id,
        org_id=org.id,
        agent_mode=mode,
    )

    if mode == AgentMode.CUSTOM:
        agent.storage_path = f"agents/{agent_id}"

    db.add(agent)
    db.commit()
    db.refresh(agent)

    # Scaffold default files for custom agents
    if mode == AgentMode.CUSTOM:
        try:
            scaffold_agent(agent_id, db)
        except Exception as e:
            logger.error(f"Failed to scaffold custom agent {agent_id}: {e}")

    return agent


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    agent_data: AgentUpdate,
    db: Session = Depends(get_db),
    agent: Agent = Depends(verify_agent_ownership),
):
    """Update an agent."""
    
    update_data = agent_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)
    
    db.commit()
    db.refresh(agent)
    return agent


@router.delete("/{agent_id}", status_code=204)
async def delete_agent(
    agent_id: str,
    db: Session = Depends(get_db),
    agent: Agent = Depends(verify_agent_ownership),
):
    """Soft delete an agent (sets is_active to False). Releases phone number if assigned."""

    # Release phone number if assigned
    if agent.phone_number:
        try:
            from app.services.telephony_provisioning import remove_number_from_inbound_trunk
            import asyncio
            await remove_number_from_inbound_trunk(agent.phone_number)
        except Exception as e:
            logger.warning(f"Failed to remove number from LiveKit trunk on delete: {e}")
        agent.phone_number = None
        agent.provider_number_sid = None

    agent.is_active = False
    db.commit()
    return None
