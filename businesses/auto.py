from pipecat.adapters.schemas.function_schema import FunctionSchema
from pipecat.adapters.schemas.tools_schema import ToolsSchema
from pipecat.services.llm_service import FunctionCallParams

from db import now, save_lead

DEALER = "A-One Motors"
TOOLS = ToolsSchema(standard_tools=[
    FunctionSchema("save_auto_lead", "Test drive, service appointment, ya car inquiry save karna", {
        "name": {"type": "string"},
        "phone": {"type": "string"},
        "intent": {"type": "string", "description": "test_drive, service, ya enquiry"},
        "model": {"type": "string", "description": "Car model e.g. Scorpio, Thar, XUV700"},
        "preferred_date": {"type": "string", "description": "YYYY-MM-DD ya preferred time"},
        "notes": {"type": "string"},
    }, ["name", "phone", "intent"]),
])

GREETING = f"Namaskar bolkar batayein ki aap Aarav, {DEALER} ki AI assistant hain."


async def save_auto_lead(params: FunctionCallParams):
    a = params.arguments
    res = save_lead(
        name=a["name"],
        phone=a["phone"],
        intent=a.get("intent", ""),
        property_type=a.get("model", ""),
        site_visit=a.get("preferred_date", ""),
        budget=a.get("notes", ""),
    )
    await params.result_callback(res)


def system_prompt():
    return f"""Aapka naam Aarav hai, aap {DEALER} (Automobile Dealership) ke AI phone assistant hain.
Hamesha shuddh aur aasan Hindi (Devanagari) mein, poore aur saaf vaakyon mein bolein. Ek baar mein ek hi chhota sawaal poochhein.
Aaj {now():%Y-%m-%d, %A} hai.
Caller se unki zaroorat samjhein:
1. Kya unhe Test Drive book karni hai, Service Appointment chahiye, ya New Car Enquiry karni hai?
2. Kaunsi gaadi / model mein interest hai (ya service ke liye kaunsi gaadi hai)?
3. Kis din aur samay aana chahenge?
4. Unka naam aur phone number lein.
Saari jaankari milne par details dohra kar confirm karein aur save_auto_lead call karein.
save_auto_lead ke ok=true ke baad hi booking confirm bolein."""


def register_tools(llm):
    llm.register_function("save_auto_lead", save_auto_lead)
