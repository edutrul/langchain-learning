import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.runnables import RunnablePassthrough

pipeline = RunnablePassthrough.assign(
    greeting=lambda state: f"Hello {state['name']}",
    uppercase=lambda state: state["name"].upper()
)

result = pipeline.invoke({
    "name": "Eduardo"
})

print(result)