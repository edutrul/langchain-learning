from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    number: int

# node in langgraph
def double(state: State) -> dict:
    return {"number": state["number"] * 2}


builder = StateGraph(State)

builder.add_node("double", double)

builder.add_edge(START, "double")
builder.add_edge("double", END)

graph = builder.compile()
print(type(builder))
print(type(graph))
print(graph.get_graph().draw_ascii())

result = graph.invoke({"number": 5})

print(result)