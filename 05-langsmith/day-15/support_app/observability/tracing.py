"""Central local/cloud policy. Import this before decorating application runs."""
from contextlib import contextmanager, closing
import os
from langsmith import Client, tracing_context

# Loading an existing root .env must not opt this new lesson into cloud tracing.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

def offline_client():
    """Keep local run trees while suppressing all transport and server discovery."""
    return Client(api_url="http://127.0.0.1:9", api_key="offline-placeholder",
                  info={}, auto_batch_tracing=False, tracing_sampling_rate=0)

@contextmanager
def trace_scope(cloud=False):
    with closing(Client() if cloud else offline_client()) as client:
        with tracing_context(enabled=True if cloud else "local", client=client,
                             project_name=os.getenv("LANGSMITH_PROJECT", "day15-support")):
            yield client
