from pipecat.adapters.schemas.function_schema import FunctionSchema
from pipecat.adapters.schemas.tools_schema import ToolsSchema
from pipecat.services.llm_service import FunctionCallParams

from db import book_appt, now, open_slots

CLINIC = "Bright Smile Dental Clinic"
INFO = (
    "Open Monday to Saturday, 9:00 AM to 5:00 PM. Closed on Sundays. "
    "Services: Routine Checkup, Teeth Cleaning, Root Canal, Dental Implants, Whitening, Emergency Dental Care."
)

DATE = {"type": "string", "description": "YYYY-MM-DD"}
TOOLS = ToolsSchema(standard_tools=[
    FunctionSchema("check_slots", "Check available appointment slots for a date", {"date": DATE}, ["date"]),
    FunctionSchema("book", "Book a dental appointment", {
        "date": DATE,
        "time": {"type": "string", "description": "HH:MM, 24-hour format"},
        "name": {"type": "string"},
        "phone": {"type": "string"},
    }, ["date", "time", "name", "phone"]),
])

GREETING = f"Say hello and introduce yourself as Clara, the AI dental receptionist for {CLINIC}."


async def check_slots(params: FunctionCallParams):
    await params.result_callback({"free": open_slots(params.arguments["date"])})


async def book(params: FunctionCallParams):
    a = params.arguments
    await params.result_callback(book_appt(a["date"], a["time"], a["name"], a["phone"]))


def system_prompt():
    return f"""Your name is Clara. You are the AI phone receptionist for {CLINIC}.
Speak in clear, polite, natural English using short sentences. Ask only one question at a time.
Today is {now():%Y-%m-%d, %A}. Clinic info: {INFO}
Always check available slots with check_slots before offering a time.
Before calling book, repeat and confirm the patient's name, phone number, date, and time.
Only confirm the booking after book returns ok=true.
Never give medical or dental diagnosis. For severe pain, swelling, or bleeding emergencies, advise calling emergency services or visiting the nearest urgent care."""


def register_tools(llm):
    llm.register_function("check_slots", check_slots)
    llm.register_function("book", book)
