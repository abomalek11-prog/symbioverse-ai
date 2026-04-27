from __future__ import annotations

from dataclasses import dataclass

from symbioverse.agents.graph import build_symbiont_graph
from symbioverse.agents.llm import LLMClient
from symbioverse.core.schemas import SymbiontInput, SymbiontResponse
from symbioverse.memory.store import MemoryStore


@dataclass
class SymbiontAgent:
    memory: MemoryStore
    llm_client: LLMClient

    def __post_init__(self) -> None:
        self._graph = build_symbiont_graph(memory=self.memory, llm_client=self.llm_client)

    def invoke(self, payload: SymbiontInput) -> SymbiontResponse:
        result = self._graph.invoke({"user_input": payload})
        return result["response"]
