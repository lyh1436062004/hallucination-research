from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", default=None)
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--user-id", default="a2_probe_user")
    args = parser.parse_args()

    env_path = Path(args.env) if args.env else None
    if env_path and env_path.exists():
        load_dotenv(env_path)

    base_url = (
        args.base_url
        or os.getenv("MEMOS_URL")
        or os.getenv("MEMOS_ONLINE_URL")
        or "http://127.0.0.1:8001"
    ).rstrip("/")

    api_style = "cloud" if "memos.memtensor.cn" in base_url else "product"
    add_path = "/add/message" if api_style == "cloud" else "/product/add"
    search_path = "/search/memory" if api_style == "cloud" else "/product/search"

    key = os.getenv("MEMOS_KEY")

    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = key

    print(f"base_url={base_url}")
    print(f"api_style={api_style}")
    print(f"has_key={bool(key)}")

    conv_id = f"probe_conv_{args.user_id}"
    add_payload = {
        "user_id": args.user_id,
        "conversation_id": conv_id,
        "messages": [
            {
                "role": "user",
                "content": "My favorite fruit is mango."
            },
            {
                "role": "assistant",
                "content": "Got it."
            }
        ]
    }

    add_url = f"{base_url}{add_path}"
    print(f"POST {add_url}")
    add_resp = requests.post(add_url, headers=headers, json=add_payload, timeout=30)
    print("add_status=", add_resp.status_code)
    print(add_resp.text[:1000])

    search_payload = {
        "user_id": args.user_id,
        "query": "What is my favorite fruit?",
        "conversation_id": "",
    }

    search_url = f"{base_url}{search_path}"
    print(f"POST {search_url}")
    search_resp = requests.post(search_url, headers=headers, json=search_payload, timeout=30)
    print("search_status=", search_resp.status_code)
    print(search_resp.text[:2000])

    try:
        data = search_resp.json()
    except Exception:
        data = {}

    print("top_level_keys=", list(data.keys()))

    maybe_data = data.get("data", data)
    if isinstance(maybe_data, dict):
        print("data_keys=", list(maybe_data.keys()))
        print("has_text_mem=", "text_mem" in maybe_data)
        print("has_pref_mem=", "pref_mem" in maybe_data)
        print("has_pref_string=", "pref_string" in maybe_data)


if __name__ == "__main__":
    main()
