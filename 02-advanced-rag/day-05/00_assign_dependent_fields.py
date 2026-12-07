from langchain_core.runnables import RunnablePassthrough

pipeline = (
    RunnablePassthrough.assign(
        greeting=lambda state: f"Hello {state['name']}"
    )
    | RunnablePassthrough.assign(
        uppercase=lambda state: state["greeting"].upper()
    )
)

print(pipeline)

result = pipeline.invoke({"name": "Eduardo"})

# print(result)