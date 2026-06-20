import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_WAV_IN = Path("/tmp/sarvam_input.wav")
_WAV_OUT = Path("/tmp/sarvam_output.wav")


def _check_env() -> None:
    missing = [k for k in ("SARVAM_API_KEY", "GITHUB_PAT") if not os.getenv(k)]
    if missing:
        print(f"Missing required env vars: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    _check_env()

    try:
        from github_repos import fetch_user_repos, fetch_open_prs
        repos = fetch_user_repos()
        print(f"Loaded {len(repos)} repos.")

        from recorder import record
        wav_path = record()

        from stt import transcribe
        transcript = transcribe(wav_path)
        print(f"Heard: {transcript}")

        from extractor import extract_repo_and_pr
        try:
            owner, repo, pr_number = extract_repo_and_pr(transcript, repos)
        except ValueError as e:
            print(f"Could not identify repo: {e}", file=sys.stderr)
            sys.exit(1)
        print(f"Repo: {owner}/{repo}")

        # If no PR number in transcript, look up open PRs
        if pr_number is None:
            open_prs = fetch_open_prs(owner, repo)
            if not open_prs:
                from tts import speak
                speak(f"No open pull requests found in {repo}.")
                return
            if len(open_prs) > 1:
                from tts import speak
                titles = ", ".join(f"PR {p['number']}: {p['title']}" for p in open_prs)
                speak(f"Found {len(open_prs)} open pull requests in {repo}: {titles}. Please say which PR number to review.")
                return
            pr_number = open_prs[0]["number"]

        print(f"Reviewing PR #{pr_number}")

        from github_mcp import fetch_pr
        pr_data = fetch_pr(owner, repo, pr_number)

        from reviewer import review
        review_text = review(pr_data)

        from tts import speak
        speak(review_text)

    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        for path in (_WAV_IN, _WAV_OUT):
            if path.exists():
                path.unlink()


if __name__ == "__main__":
    main()
