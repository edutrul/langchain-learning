"""Keep costly generation inside a durable task so node replay can reuse it."""
from pathlib import Path
from langgraph.func import task
from langgraph.runtime import Runtime
from support_app.config import Settings
from support_app.services.generation import generate
from support_app.workflow.state import SupportState

@task
def generate_candidate(question, evidence, mode, model, regressed, journal):
    candidate = generate(question, evidence, mode=mode, model=model, regressed=regressed)
    if journal:
        # A demo counter, not a transactionally exactly-once external side effect.
        with Path(journal).open("a") as stream:
            stream.write("generation executed\n")
    return candidate.model_dump()

def generate_node(state: SupportState, runtime: Runtime[Settings]) -> dict:
    settings = runtime.context
    future = generate_candidate(state["question"], state["evidence"],
                                settings.generator, settings.model,
                                settings.regressed, settings.generation_journal)
    candidate = future.result()
    # Fail AFTER the successful task; resume should reuse its saved result.
    if settings.fail_after_generation:
        raise RuntimeError("Controlled failure after generation")
    return {"candidate": candidate}
