"""In-process event fan-out for live information-orb updates."""

from __future__ import annotations

import asyncio
import json


class OrbEventHub:
    def __init__(self, queue_size: int = 100) -> None:
        self._subscribers: set[asyncio.Queue[tuple[int, str, dict]]] = set()
        self._queue_size = queue_size
        self._event_id = 0

    def subscribe(self) -> asyncio.Queue[tuple[int, str, dict]]:
        queue: asyncio.Queue[tuple[int, str, dict]] = asyncio.Queue(maxsize=self._queue_size)
        self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[tuple[int, str, dict]]) -> None:
        self._subscribers.discard(queue)

    async def publish(self, event: str, payload: dict) -> None:
        self._event_id += 1
        message = (self._event_id, event, payload)
        for queue in tuple(self._subscribers):
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            queue.put_nowait(message)

    @staticmethod
    def encode(event_id: int, event: str, payload: dict) -> str:
        data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        return f"id: {event_id}\nevent: {event}\ndata: {data}\n\n"
