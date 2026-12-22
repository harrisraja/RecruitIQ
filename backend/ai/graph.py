from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from .agents import answer
from .rag import search


class State(TypedDict, total=False):
    resume: str
    question: str
    use_ai: bool
    matches: list[dict]
    answer: str


def retrieve(state):
    return {"matches": search(state["resume"], state["question"])}


flow = StateGraph(State)
flow.add_node("retrieve", retrieve)
flow.add_node("answer", answer)
flow.add_edge(START, "retrieve")
flow.add_edge("retrieve", "answer")
flow.add_edge("answer", END)
assistant = flow.compile()
