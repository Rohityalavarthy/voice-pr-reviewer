import os
import httpx


def fetch_user_repos() -> list[str]:
    token = os.environ["GITHUB_PAT"]
    repos: list[str] = []
    page = 1
    while True:
        r = httpx.get(
            "https://api.github.com/user/repos",
            headers={"Authorization": f"token {token}"},
            params={"per_page": 100, "page": page, "type": "owner"},
            timeout=10,
        )
        if r.status_code != 200:
            raise RuntimeError(f"GitHub repos fetch failed [{r.status_code}]: {r.text}")
        batch = r.json()
        if not batch:
            break
        repos.extend(item["full_name"] for item in batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_open_prs(owner: str, repo: str) -> list[dict]:
    token = os.environ["GITHUB_PAT"]
    r = httpx.get(
        f"https://api.github.com/repos/{owner}/{repo}/pulls",
        headers={"Authorization": f"token {token}"},
        params={"state": "open", "per_page": 20, "sort": "created", "direction": "desc"},
        timeout=10,
    )
    if r.status_code != 200:
        raise RuntimeError(f"GitHub PRs fetch failed [{r.status_code}]: {r.text}")
    return [{"number": pr["number"], "title": pr["title"]} for pr in r.json()]
