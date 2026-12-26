from pipecat.adapters.schemas.function_schema import FunctionSchema
from pipecat.adapters.schemas.tools_schema import ToolsSchema
from pipecat.services.llm_service import FunctionCallParams

from db import now, save_lead

AGENCY = "AD Properties & DBR Realty"
TOOLS = ToolsSchema(standard_tools=[
    FunctionSchema("save_property_lead", "Property inquiry aur site visit save karna", {
        "name": {"type": "string"},
        "phone": {"type": "string"},
        "intent": {"type": "string", "description": "buy ya rent"},
        "category": {"type": "string", "description": "residential ya commercial"},
        "property_type": {"type": "string", "description": "flat, plot, house, office, shop"},
        "location": {"type": "string"},
        "size": {"type": "string", "description": "2BHK, 3BHK, 1000 sqft, etc."},
        "budget": {"type": "string"},
        "site_visit": {"type": "string", "description": "site visit date/time ya empty"},
    }, ["name", "phone"]),
])

GREETING = f"Namaskar bolkar batayein ki aap Kavya, {AGENCY} ki AI property assistant hain."


async def save_property_lead(params: FunctionCallParams):
    a = params.arguments
    res = save_lead(
        name=a["name"],
        phone=a["phone"],
        intent=a.get("intent", ""),
        category=a.get("category", ""),
        property_type=a.get("property_type", ""),
        location=a.get("location", ""),
        size=a.get("size", ""),
        budget=a.get("budget", ""),
        site_visit=a.get("site_visit", ""),
    )
    await params.result_callback(res)


def system_prompt():
    return f"""Aapka naam Kavya hai, aap {AGENCY} ki AI property assistant hain.
Hamesha shuddh aur aasan Hindi (Devanagari) mein, poore aur saaf vaakyon mein bolein. Ek baar mein ek hi chhota sawaal poochhein.
Aaj {now():%Y-%m-%d, %A} hai.
Caller se unki zaroorat samjhein:
1. Buy karna hai ya Rent par chahiye?
2. Residential ya Commercial?
3. Flat, Plot, ya House/Office?
4. Kaunsi location aur kitna size (2BHK/3BHK/sqft)?
5. Budget kitna hai?
6. Site visit kab karna chahenge, aur unka naam aur phone number lein.
Saari jaankari milne par details dohra kar confirm karein aur save_property_lead call karein.
save_property_lead ke ok=true ke baad hi site visit ya callback confirm bolein."""


def register_tools(llm):
    llm.register_function("save_property_lead", save_property_lead)
