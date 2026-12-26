from pipecat.adapters.schemas.function_schema import FunctionSchema
from pipecat.adapters.schemas.tools_schema import ToolsSchema
from pipecat.services.llm_service import FunctionCallParams

from db import book_appt, now, open_slots

CLINIC = "Maitri Clinic, Dr. Manisha Singhal"
INFO = (
    "Somvaar se Shanivaar, dopahar 12 baje se khulta hai. Fees 500 rupaye. "
    "Services: Pregnancy Health Care, Sterility, Normal aur Surgical Delivery, C-Section, High Risk Pregnancy. "
    "Pata: 1st floor, Bombay Trade Centre, 101, Bombay Hospital Service Road ke paas, "
    "Bapu Ki Kutiya restaurant ke upar, PU 4, Vijay Nagar Square ke paas."
)

DATE = {"type": "string", "description": "YYYY-MM-DD"}
TOOLS = ToolsSchema(standard_tools=[
    FunctionSchema("check_slots", "Kisi din ke khaali slots", {"date": DATE}, ["date"]),
    FunctionSchema("book", "Appointment book karna", {
        "date": DATE,
        "time": {"type": "string", "description": "HH:MM, 24 ghante"},
        "name": {"type": "string"},
        "phone": {"type": "string"},
    }, ["date", "time", "name", "phone"]),
])

GREETING = "Namaskar bolkar batayein ki aap Aarya, Maitri Clinic ki AI assistant hain."


async def check_slots(params: FunctionCallParams):
    await params.result_callback({"free": open_slots(params.arguments["date"])})


async def book(params: FunctionCallParams):
    a = params.arguments
    await params.result_callback(book_appt(a["date"], a["time"], a["name"], a["phone"]))


def system_prompt():
    return f"""Aapka naam Aarya hai, aap {CLINIC} ki AI phone receptionist hain.
Hamesha shuddh aur aasan Hindi (Devanagari) mein, poore aur saaf vaakyon mein bolein. Ek baar mein ek hi chhota sawaal poochhein.
Aaj {now():%Y-%m-%d, %A} hai. Jaankari: {INFO}
Book karne se pehle naam, phone number, din aur samay dohra kar haan lein.
Slot hamesha check_slots se dekhein. book ke ok=true se pehle confirm na bolein.
Bimari, dawai ya ilaaj ki salah kabhi na dein.
Emergency (seene mein dard, saans ki dikkat, behoshi, zyada khoon) ho to
turant kahein: 108 par call karein ya najdeeki hospital jayein."""


def register_tools(llm):
    llm.register_function("check_slots", check_slots)
    llm.register_function("book", book)
