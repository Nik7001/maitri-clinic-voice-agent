"""
Clinic ka Hindi voice receptionist (Exotel phone call).

Install:  pip install "pipecat-ai[websocket,sarvam,runner]" python-dotenv
.env:     SARVAM_API_KEY=...
Run:      python agent.py --transport exotel
"""
import os
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from pipecat.adapters.schemas.function_schema import FunctionSchema
from pipecat.adapters.schemas.tools_schema import ToolsSchema
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.llm_service import FunctionCallParams
from pipecat.services.sarvam.llm import SarvamLLMService
from pipecat.services.sarvam.stt import SarvamRealtimeSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams
from pipecat.workers.runner import WorkerRunner

load_dotenv(override=True)

# ---- Apne clinic ke hisaab se badlein ----
CLINIC = "Maitri Clinic, Dr. Manisha Singhal"
INFO = (
    "Somvaar se Shanivaar, dopahar 12 baje se khulta hai. Fees 500 rupaye. "
    "Services: Pregnancy Health Care, Sterility, Normal aur Surgical Delivery, C-Section, High Risk Pregnancy. "
    "Pata: 1st floor, Bombay Trade Centre, 101, Bombay Hospital Service Road ke paas, "
    "Bapu Ki Kutiya restaurant ke upar, PU 4, Vijay Nagar Square ke paas."
)
SLOTS = ["12:00", "12:30", "13:00", "13:30",
         "17:00", "17:30", "18:00", "18:30", "19:00", "19:30"]

db = sqlite3.connect("clinic.db")
db.execute("""CREATE TABLE IF NOT EXISTS appt(
    date TEXT, time TEXT, name TEXT, phone TEXT, UNIQUE(date, time))""")


def now():
    return datetime.now(ZoneInfo("Asia/Kolkata"))


def open_slots(date: str):
    try:
        day = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        return []
    if day < now().date() or day.weekday() == 6:  # beeta din ya Sunday
        return []
    taken = {r[0] for r in db.execute("SELECT time FROM appt WHERE date=?", (date,))}
    current = now().strftime("%H:%M")
    return [s for s in SLOTS
            if s not in taken and (day > now().date() or s > current)]


async def check_slots(params: FunctionCallParams):
    await params.result_callback({"free": open_slots(params.arguments["date"])})


async def book(params: FunctionCallParams):
    a = params.arguments
    if a["time"] not in open_slots(a["date"]):
        await params.result_callback({"ok": False, "reason": "slot khaali nahi hai"})
        return
    with db:
        db.execute("INSERT INTO appt VALUES (?,?,?,?)",
                   (a["date"], a["time"], a["name"], a["phone"]))
    await params.result_callback({"ok": True})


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


def system_prompt():
    return f"""Aapka naam Aarya hai, aap {CLINIC} ki AI phone receptionist hain. Hindi (Devanagari) mein,
chhote vaakyon mein bolein. Ek baar mein ek hi sawaal poochhein.
Aaj {now():%Y-%m-%d, %A} hai. Jaankari: {INFO}
Book karne se pehle naam, phone number, din aur samay dohra kar haan lein.
Slot hamesha check_slots se dekhein. book ke ok=true se pehle confirm na bolein.
Bimari, dawai ya ilaaj ki salah kabhi na dein.
Emergency (seene mein dard, saans ki dikkat, behoshi, zyada khoon) ho to
turant kahein: 108 par call karein ya najdeeki hospital jayein."""


async def bot(runner_args: RunnerArguments):
    transport = await create_transport(runner_args, {
        "exotel": lambda: FastAPIWebsocketParams(
            audio_in_enabled=True, audio_out_enabled=True),
        "webrtc": lambda: TransportParams(
            audio_in_enabled=True, audio_out_enabled=True),
    })
    key = os.getenv("SARVAM_API_KEY")
    stt = SarvamRealtimeSTTService(api_key=key, settings=SarvamRealtimeSTTService.Settings(
        model="saaras:v4", language="hi-IN", mode="transcribe", stream_type="fast"))
    tts = SarvamTTSService(api_key=key, sample_rate=8000,
                           settings=SarvamTTSService.Settings(
                               model="bulbul:v3", voice="priya", language="hi-IN"))
    llm = SarvamLLMService(api_key=key, settings=SarvamLLMService.Settings(
        model="sarvam-105b"))
    llm.register_function("check_slots", check_slots)
    llm.register_function("book", book)

    messages = [{"role": "system", "content": system_prompt()}]
    context = LLMContext(messages, tools=TOOLS)
    agg = LLMContextAggregatorPair(context)

    pipeline = Pipeline([transport.input(), stt, agg.user(), llm, tts,
                         transport.output(), agg.assistant()])
    worker = PipelineWorker(pipeline, params=PipelineParams(
        audio_in_sample_rate=8000, audio_out_sample_rate=8000))
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        context.add_message({"role": "system",
                             "content": "Namaskar bolkar batayein ki aap Aarya, Maitri Clinic ki AI assistant hain."})
        await worker.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, client):
        await runner.cancel()

    await runner.run()


if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
