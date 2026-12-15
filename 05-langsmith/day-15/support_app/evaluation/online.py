"""Managed post-response evaluation; request callers never await the judge."""
import asyncio
import time
from support_app.services.generation import Candidate
from support_app.services.judge import validate, judge_with_ollama
from support_app.services.retrieval import ABSTAIN
from support_app.workflow.runner import run_graph
from support_app.observability.tracing import trace_scope

def post_response_score(response, product, judge="deterministic", model="gemma3:4b"):
    # No reference answer exists online. Safe abstention can pass support while
    # still being an offline correctness failure for a known answerable question.
    candidate = Candidate(answer=response["answer"], citations=response["citations"])
    if candidate.answer == ABSTAIN and not candidate.citations:
        return True
    verdict = validate(candidate, response["evidence"], product)
    if verdict.supported and judge == "ollama":
        verdict = judge_with_ollama(candidate, response["evidence"], model)
    return verdict.supported

class OnlineEvaluator:
    """Own one bounded queue and worker; drain jobs at context exit."""
    def __init__(self, *, judge="deterministic", model="gemma3:4b", capacity=64):
        self.queue = asyncio.Queue(maxsize=capacity)
        self.events = []
        self.judge = judge
        self.model = model

    async def __aenter__(self):
        self.worker = asyncio.create_task(self._work())
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.queue.join()
        await self.queue.put(None)
        await self.worker

    def submit(self, event, response, product):
        try:
            self.queue.put_nowait((event, response, product))
        except asyncio.QueueFull:
            event["evaluation_error"] = "queue full: evaluation dropped"

    async def _work(self):
        while True:
            job = await self.queue.get()
            try:
                if job is None:
                    return
                event, response, product = job
                try:
                    # A synchronous model/validator must run off the event loop.
                    with trace_scope(False):
                        event["grounding"] = await asyncio.to_thread(
                            post_response_score, response, product, self.judge, self.model)
                except Exception as error:
                    event["evaluation_error"] = type(error).__name__
            finally:
                self.queue.task_done()

async def serve(inputs, settings, monitor):
    started = time.perf_counter()
    event = {"status": "ok", "grounding": None}
    try:
        with trace_scope(False):
            response = await asyncio.to_thread(run_graph, inputs, settings=settings)
    except Exception:
        event.update(status="error", latency_ms=(time.perf_counter() - started) * 1000)
        monitor.events.append(event)
        raise
    event["latency_ms"] = (time.perf_counter() - started) * 1000
    monitor.events.append(event)
    monitor.submit(event, response, inputs["product"])
    return response
