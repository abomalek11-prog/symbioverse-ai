from __future__ import annotations

import json
from dataclasses import dataclass

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from symbioverse.core.config import Settings
from symbioverse.core.schemas import SymbiontResponse


@dataclass
class LLMClient:
    settings: Settings

    def __post_init__(self) -> None:
        self._llm = ChatOllama(
            model=self.settings.model_name,
            base_url=self.settings.ollama_base_url,
            temperature=0.7,
        )

    def generate_structured_response(self, system_prompt: str, user_prompt: str) -> SymbiontResponse:
        result = self._llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        return self._parse_response(result.content if isinstance(result.content, str) else str(result.content))

    def _parse_response(self, content: str) -> SymbiontResponse:
        try:
            data = json.loads(content)
            return SymbiontResponse(**data)
        except Exception:
            return SymbiontResponse(
                reply_text=content.strip() or "مفهوم عليك، خلينا نمشي خطوة خطوة مع بعض.",
                inferred_emotion="غير محدد",
                world_building_suggestion="خلينا نبني مساحة هادئة اسمها ساحة الالتقاط لنرتب الأفكار.",
                reality_bleed_task="اكتب 3 جمل عن أهم شعور اليوم وخد نفس عميق لدقيقة.",
                safety_notes=["تعذر تحليل JSON من النموذج؛ تم استخدام fallback آمن."],
            )
