import json
import os
import httpx

_CHAT_URL = "https://api.sarvam.ai/v1/chat/completions"

_SYSTEM = (
    "You are a parser. The user will give you a list of GitHub repositories and a voice transcript. "
    "Return ONLY a raw JSON object (no markdown, no code fences) with exactly these keys: "
    "owner (string), repo (string), pr_number (integer or null). "
    "If the transcript explicitly states owner/repo (e.g. 'octocat/Hello-World'), use that directly even if not in the list. "
    "Otherwise match the transcript to the most likely repo from the list using fuzzy/phonetic matching. "
    "Set pr_number to null if the user does not state a specific PR number."
)


def extract_repo_and_pr(transcript: str, repos: list[str]) -> tuple[str, str, int | None]:
    repo_list = "\n".join(repos)
    user_msg = f"Repos:\n{repo_list}\n\nTranscript: {transcript!r}"

    for attempt in range(2):
        response = httpx.post(
            _CHAT_URL,
            headers={
                "api-subscription-key": os.environ["SARVAM_API_KEY"],
                "Content-Type": "application/json",
            },
            json={
                "model": "sarvam-30b",
                "messages": [
                    {"role": "system", "content": _SYSTEM},
                    {"role": "user", "content": user_msg},
                ],
            },
            timeout=30,
        )
        if response.status_code != 200:
            raise RuntimeError(f"Extractor LLM failed [{response.status_code}]: {response.text}")

        content = response.json()["choices"][0]["message"].get("content")
        if content:
            break
    else:
        raise RuntimeError("Extractor LLM returned empty content after retries")

    raw = content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Extractor returned invalid JSON: {raw!r}") from e

    owner = data.get("owner")
    repo = data.get("repo")
    pr_number = data.get("pr_number")

    # Model sometimes returns "owner/repo" in the repo field — split it out
    if repo and "/" in str(repo):
        parts = str(repo).split("/", 1)
        if not owner:
            owner = parts[0]
        repo = parts[1]

    if not owner or not repo:
        raise ValueError(f"Could not identify a repo from: {transcript!r}")

    return str(owner), str(repo), int(pr_number) if pr_number else None
