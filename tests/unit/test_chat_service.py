from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace
from typing import Any

from agent.web.services.chat_service import ChatService


class _SubmitRecorder:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def submit(self, **kwargs: Any) -> str:
        self.calls.append(kwargs)
        return "turn_1"


class _FakeState:
    def __init__(self) -> None:
        self.loop = SimpleNamespace(
            skills=SimpleNamespace(skills={}),
        )
        self.mainline_turn_service = _SubmitRecorder()
        self._turn = 0

    def control(self) -> dict[str, Any]:
        return {"pending": None}

    def new_turn_id(self) -> str:
        self._turn += 1
        return f"turn_{self._turn}"

    def attachment_refs(self, attachment_ids: list[str]) -> list[dict[str, Any]]:
        return [{"id": item} for item in attachment_ids]

    async def _send_ws(self, ws: Any, payload: dict[str, Any]) -> None:
        raise AssertionError(f"unexpected ws error payload: {payload}")


class _FakeWs:
    closed = False


def test_chat_service_accepts_guidance_payload() -> None:
    state = _FakeState()
    service = ChatService(state)  # type: ignore[arg-type]

    payload = {
      "type": "message",
      "content": "继续，但先分析",
      "display_content": "继续，但先分析",
      "guidance": {
          "kind": "busy_continuation",
          "interruptedTurnId": "turn_prev",
      },
    }

    asyncio.run(service._handle_ws_text(_FakeWs(), json.dumps(payload)))

    assert len(state.mainline_turn_service.calls) == 1
    call = state.mainline_turn_service.calls[0]
    assert call["memory_extra"]["guidance"] == {
        "kind": "busy_continuation",
        "interruptedTurnId": "turn_prev",
    }
