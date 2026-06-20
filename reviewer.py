import os
import httpx

_CHAT_URL = "https://api.sarvam.ai/v1/chat/completions"

_SYSTEM_PROMPT = (
    "You are a senior software engineer conducting a code review. "
    "Review the GitHub PR diff provided. Return exactly 3 numbered points in plain English. "
    "Each point must be one sentence. Prioritize bugs first, then performance issues, then style. "
    "Do not add any preamble, summary, or closing remarks."
)

def review(pr_data: dict) -> str:
    diff = pr_data.get("diff", "")[:2000]
    user_message = (
        f"PR title: {pr_data.get('title', 'N/A')}\n"
        f"Author: {pr_data.get('author', 'N/A')}\n"
        f"Base branch: {pr_data.get('base_branch', 'N/A')}\n\n"
        f"Diff:\n{diff}"
    )
    response = httpx.post(
        _CHAT_URL,
        headers={
            "api-subscription-key": os.environ["SARVAM_API_KEY"],
            "Content-Type": "application/json",
        },
        json={
            "model": "sarvam-30b",
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
        },
        timeout=60,
    )
    if response.status_code != 200:
        raise RuntimeError(f"LLM failed [{response.status_code}]: {response.text}")
    content = response.json()["choices"][0]["message"].get("content")
    if not content:
        raise RuntimeError("Reviewer LLM returned empty content")
    return content.strip()
