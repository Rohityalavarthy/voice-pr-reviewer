import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def _fetch_pr_async(owner: str, repo: str, pr_number: int) -> dict:
    env = {**os.environ, "GITHUB_PERSONAL_ACCESS_TOKEN": os.environ["GITHUB_PAT"]}
    server = StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-github"],
        env=env,
    )
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            pr_result = await session.call_tool(
                "get_pull_request",
                {"owner": owner, "repo": repo, "pull_number": pr_number},
            )
            diff_result = await session.call_tool(
                "get_pull_request_files",
                {"owner": owner, "repo": repo, "pull_number": pr_number},
            )
    import json
    pr_text = pr_result.content[0].text if pr_result.content else "{}"
    files_text = diff_result.content[0].text if diff_result.content else "[]"
    pr_data = json.loads(pr_text) if pr_text.strip().startswith("{") else {}
    files = json.loads(files_text) if files_text.strip().startswith("[") else []
    diff_parts = []
    for f in files:
        diff_parts.append(f"--- {f.get('filename', '')}")
        if "patch" in f:
            diff_parts.append(f["patch"])
    return {
        "title": pr_data.get("title", ""),
        "author": pr_data.get("user", {}).get("login", ""),
        "base_branch": pr_data.get("base", {}).get("ref", ""),
        "diff": "\n".join(diff_parts),
    }

def fetch_pr(owner: str, repo: str, pr_number: int) -> dict:
    return asyncio.run(_fetch_pr_async(owner, repo, pr_number))
