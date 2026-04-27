from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from symbioverse.agents.llm import LLMClient
from symbioverse.agents.prompts import build_system_prompt, build_user_prompt
from symbioverse.core.schemas import SymbiontInput, SymbiontMemorySnapshot, SymbiontResponse
from symbioverse.memory.store import InteractionRecord, MemoryStore


class SymbiontState(TypedDict):
    user_input: SymbiontInput
    memory_snapshot: SymbiontMemorySnapshot
    response: SymbiontResponse


def build_symbiont_graph(memory: MemoryStore, llm_client: LLMClient):
    graph = StateGraph(SymbiontState)

    def load_memory(state: SymbiontState) -> dict[str, Any]:
        snapshot = memory.load_snapshot(state["user_input"].user_id)
        return {"memory_snapshot": snapshot}

    def generate_response(state: SymbiontState) -> dict[str, Any]:
        system_prompt = build_system_prompt()
        user_prompt = build_user_prompt(state["user_input"], state["memory_snapshot"])
        response = llm_client.generate_structured_response(system_prompt, user_prompt)
        return {"response": response}

    def persist_context(state: SymbiontState) -> dict[str, Any]:
        user_input = state["user_input"]
        response = state["response"]

        memory.save_interaction(
            user_input.user_id,
            InteractionRecord(user_input=user_input.text, response=response),
        )
        profile_note = (
            f"إشارة عاطفية: {response.inferred_emotion}. "
            f"الموضوع: {user_input.text[:120]}"
        )
        memory.append_profile_note(user_input.user_id, profile_note)
        return {}

    graph.add_node("load_memory", load_memory)
    graph.add_node("generate_response", generate_response)
    graph.add_node("persist_context", persist_context)

    graph.add_edge(START, "load_memory")
    graph.add_edge("load_memory", "generate_response")
    graph.add_edge("generate_response", "persist_context")
    graph.add_edge("persist_context", END)

    return graph.compile()
