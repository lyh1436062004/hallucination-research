from __future__ import annotations

import time
from typing import Any, Callable

CLOUD_ADD_PATH = "/add/message"
CLOUD_SEARCH_PATH = "/search/memory"
PRODUCT_ADD_PATH = "/product/add"
PRODUCT_SEARCH_PATH = "/product/search"


def get_memos_paths(api_style: str) -> tuple[str, str]:
    if api_style == "cloud":
        return CLOUD_ADD_PATH, CLOUD_SEARCH_PATH
    if api_style == "product":
        return PRODUCT_ADD_PATH, PRODUCT_SEARCH_PATH
    raise ValueError(f"Unknown memos api style: {api_style}")


def build_memos_add_payload(
    api_style: str,
    user_id: str,
    messages: list[dict],
    metadata: dict | None = None,
) -> dict:
    if api_style == "cloud":
        payload: dict[str, Any] = {
            "user_id": user_id,
            "conversation_id": metadata.get("conversation_id", "") if metadata else "",
            "messages": messages,
        }
        return payload
    if api_style == "product":
        conv_id = metadata.get("conversation_id", "") if metadata else ""
        return {
            "messages": messages,
            "user_id": user_id,
            "mem_cube_id": user_id,
            "conversation_id": conv_id,
            "mode": "fine",
            "async_mode": "sync",
        }
    raise ValueError(f"Unknown memos api style: {api_style}")


def build_memos_search_payload(
    api_style: str,
    user_id: str,
    query: str,
    top_k: int,
    pref_top_k: int,
) -> dict:
    if api_style == "cloud":
        return {
            "query": query,
            "user_id": user_id,
            "conversation_id": "",
        }
    if api_style == "product":
        return {
            "query": query,
            "user_id": user_id,
            "mem_cube_id": user_id,
            "conversation_id": "",
            "top_k": top_k,
            "mode": "fast",
            "include_preference": True,
            "pref_top_k": pref_top_k,
        }
    raise ValueError(f"Unknown memos api style: {api_style}")


def normalize_memos_cloud_search_response(response_json: dict) -> dict:
    data = response_json.get("data", {})
    memory_list = data.get("memory_detail_list") or []
    pref_list = data.get("preference_detail_list") or []
    pref_note = data.get("preference_note", "")

    def _normalize_memory(item: dict) -> dict:
        return {
            "memory": item.get("memory_value", item.get("memory_key", "")),
            "id": item.get("id", ""),
            "score": item.get("relativity", item.get("confidence", None)),
            "timestamp": item.get("create_time", item.get("update_time", None)),
            "metadata": item,
        }

    text_memories = [_normalize_memory(item) for item in memory_list]
    pref_memories = [_normalize_memory(item) for item in pref_list]

    return {
        "data": {
            "text_mem": [{"memories": text_memories}] if text_memories else [],
            "pref_mem": [{"memories": pref_memories}] if pref_memories else [],
            "pref_string": pref_note,
            "raw_cloud_data": data,
        }
    }


def search_with_retry(
    search_fn: Callable[..., tuple[str, list[Any], float]],
    *args: Any,
    retries: int = 5,
    sleep_seconds: float = 2.0,
    **kwargs: Any,
) -> tuple[str, list[Any], float, dict | None]:
    last_raw_response: dict | None = None
    for attempt in range(1, retries + 1):
        try:
            raw_context, retrieved_memories, duration_ms = search_fn(*args, **kwargs)
            if retrieved_memories:
                return raw_context, retrieved_memories, duration_ms, last_raw_response
        except Exception:
            pass
        if attempt < retries:
            time.sleep(sleep_seconds)
    try:
        raw_context, retrieved_memories, duration_ms = search_fn(*args, **kwargs)
        return raw_context, retrieved_memories, duration_ms, last_raw_response
    except Exception:
        return "", [], 0.0, last_raw_response
