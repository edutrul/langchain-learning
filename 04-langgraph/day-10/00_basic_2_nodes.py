from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    number: int

# node in langgraph
def double(state: State) -> dict:
    return {"number": state["number"] * 2}

# Second node
def add_by_two(state: State) -> dict:
    return {"number": state["number"] + 2}

# Third node
def divide_by_two(state: State) -> dict:
    return {"number": state["number"] / 2}


builder = StateGraph(State)

# Registering nodes.
builder.add_node("double", double)
builder.add_node("add_by_two", add_by_two)
builder.add_node("divide_by_two", divide_by_two)

# Registering edges.
builder.add_edge(START, "divide_by_two")
builder.add_edge("divide_by_two", "double")
builder.add_edge("double", "add_by_two")
builder.add_edge("add_by_two", END)

graph = builder.compile()
print(type(builder))
print(type(graph))
graph.get_graph().print_ascii()


result = graph.invoke({"number": 2})

print(result)