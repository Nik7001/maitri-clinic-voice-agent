"""
Hindi voice agent (Clinic + Property) — Exotel & WebRTC.

Install:  pip install "pipecat-ai[webrtc,websocket,sarvam,runner]" python-dotenv
.env:     SARVAM_API_KEY=...
Run:      BUSINESS=clinic python agent.py
          BUSINESS=property python agent.py
"""
import os

from dotenv import load_dotenv
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.sarvam.llm import SarvamLLMService
from pipecat.services.sarvam.stt import SarvamRealtimeSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams
from pipecat.workers.runner import WorkerRunner

from businesses import auto, clinic, dental_en, property as prop

load_dotenv(override=True)

BUSINESS = os.getenv("BUSINESS", "clinic").strip().lower()
biz = {"property": prop, "dental": dental_en, "auto": auto}.get(BUSINESS, clinic)
LANG = "en-IN" if BUSINESS == "dental" else "hi-IN"


async def bot(runner_args: RunnerArguments):
    transport = await create_transport(runner_args, {
        "exotel": lambda: FastAPIWebsocketParams(
            audio_in_enabled=True, audio_out_enabled=True),
        "webrtc": lambda: TransportParams(
            audio_in_enabled=True, audio_out_enabled=True),
    })
    key = os.getenv("SARVAM_API_KEY")
    stt = SarvamRealtimeSTTService(api_key=key, settings=SarvamRealtimeSTTService.Settings(
        model="saaras:v4", language=LANG, mode="transcribe", stream_type="fast"))
    tts = SarvamTTSService(api_key=key, sample_rate=16000,
                           settings=SarvamTTSService.Settings(
                               model="bulbul:v3", voice="priya", language=LANG))
    llm = SarvamLLMService(api_key=key, settings=SarvamLLMService.Settings(
        model="sarvam-105b"))
    biz.register_tools(llm)

    messages = [{"role": "system", "content": biz.system_prompt()}]
    context = LLMContext(messages, tools=biz.TOOLS)
    agg = LLMContextAggregatorPair(context)

    pipeline = Pipeline([transport.input(), stt, agg.user(), llm, tts,
                         transport.output(), agg.assistant()])
    worker = PipelineWorker(pipeline, params=PipelineParams(
        audio_in_sample_rate=16000, audio_out_sample_rate=16000))
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        context.add_message({"role": "system", "content": biz.GREETING})
        await worker.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, client):
        await runner.cancel()

    await runner.run()


if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
