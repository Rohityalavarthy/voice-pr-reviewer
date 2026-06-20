# Voice PR Reviewer

A terminal tool that lets you speak a GitHub pull request reference and hear a spoken code review back. You run `python main.py`, talk into your mic — say something like *"go through my prompt-lens repo, there's a new PR there"* — and within seconds you hear a 3-point code review read aloud through your speakers.

Built on [Sarvam AI](https://www.sarvam.ai/)'s full speech stack: **Saaras v3** (speech-to-text), **Sarvam-30B** (LLM), and **Bulbul v3** (text-to-speech), with GitHub integration via the official [MCP server](https://github.com/modelcontextprotocol/servers/tree/main/src/github).

--o t

## How it works

```
mic audio (10s)
      │
      ▼
Saaras v3 STT  ──► transcript
                        │
        ┌───────────────┤
        │               ▼
  your GitHub     Sarvam-30B  ──► extract repo + optional PR#
  repos list            │
                        ▼
               GitHub API: fetch open PRs
               (if PR# not in transcript)
                        │
                        ▼
              GitHub MCP server ──► PR diff + metadata
                        │
                        ▼
               Sarvam-30B LLM ──► 3-point code review
                        │
                        ▼
               Bulbul v3 TTS ──► spoken audio + stdout
```

1. **Repo discovery** — your GitHub repos are fetched upfront so the LLM can do fuzzy matching ("prompt lens" → `PromptLens`).
2. **Record** — 10 seconds of mic audio captured at 16 kHz.
3. **STT** — Saaras v3 transcribes your speech to text.
4. **Extract** — Sarvam-30B reads the transcript and your repo list to identify which repo and PR number you meant. You don't need to say the exact repo name or know the PR number in advance.
5. **PR lookup** — if you didn't state a PR number, the GitHub API is queried for open PRs:
   - **0 open PRs** → spoken message and clean exit.
   - **1 open PR** → auto-selected.
   - **2+ open PRs** → spoken list of open PRs, then exit (say the number on the next run).
6. **Diff fetch** — the GitHub MCP server (spawned as a subprocess) retrieves the PR diff and metadata.
7. **Review** — Sarvam-30B produces exactly 3 numbered review points (bugs → performance → style).
8. **Speak** — Bulbul v3 reads the review aloud and prints it to stdout.

---

## Requirements

- Python 3.11+
- Node.js + `npx` (for the GitHub MCP server — no global install needed, `npx` fetches it on first run)
- A microphone and speakers
- A [Sarvam AI API key](https://dashboard.sarvam.ai/)
- A GitHub Personal Access Token with `repo` scope

---

## Setup

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/Rohityalavarthy/sarvam-interview.git
cd sarvam-interview
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create your `.env` file

```bash
cp .env.example .env
```

Open `.env` and fill in your credentials:

```env
SARVAM_API_KEY=sk_your_sarvam_key_here
GITHUB_PAT=ghp_your_github_token_here
```

**Getting a Sarvam API key:** Sign up at [dashboard.sarvam.ai](https://dashboard.sarvam.ai/) and copy your key from the API keys section.

**Getting a GitHub PAT:** Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token. Select the `repo` scope (needed to read PR diffs from private repos; `public_repo` is enough for public repos only).

### 3. Verify Node / npx is available

```bash
npx --version
```

If this fails, install Node.js from [nodejs.org](https://nodejs.org/).

---

## Running

```bash
python main.py
```

You'll see:

```
Loaded 22 repos.
Recording for 10 seconds... speak now.
```

Speak naturally. Examples of things you can say:

| What you say | What happens |
|---|---|
| *"go through my prompt lens repo, check for any new PRs"* | Finds open PRs in `PromptLens`, auto-reviews if there's one |
| *"review PR number 8 in my prompt lens repo"* | Reviews PR #8 directly |
| *"review PR 3 in rohityalavarthy/mcp-claude-chatbot"* | Uses explicit `owner/repo` format |
| *"any open PRs in my autobot repo?"* | Lists open PRs if there are multiple |

You don't need to know the exact repo name — the LLM matches *"prompt lens"* to `PromptLens`, *"mcp chatbot"* to `mcp-claude-chatbot`, etc.

After the recording window, the pipeline runs automatically. The review is printed to your terminal and spoken aloud through your speakers.

---

## Example output

```
Loaded 22 repos.
Recording for 10 seconds... speak now.
Recording complete.
Heard: Hey, can you go through my prompt lens repo and see if there's a new PR to review?
Repo: Rohityalavarthy/PromptLens
Open PRs: [{'number': 8, 'title': 'Feature/readme'}]
Reviewing PR #8
GitHub MCP Server running on stdio
1. The README is missing a closing example for the `check` command, which could confuse first-time users.
2. The `compress` command lacks a `--output` flag, forcing users to redirect stdout manually.
3. The feature branch name `Feature/readme` uses a capital letter, which is inconsistent with the repo's other branch naming.
```

The same 3 points are also spoken aloud via Bulbul v3.

---

## Project structure

```
sarvam-interview/
├── main.py            # Pipeline orchestrator — runs all stages in order
├── recorder.py        # Mic capture → /tmp/sarvam_input.wav
├── stt.py             # WAV → transcript via Saaras v3
├── extractor.py       # Transcript + repo list → (owner, repo, pr_number?) via LLM
├── github_repos.py    # Fetch user's repos and open PRs via GitHub REST API
├── github_mcp.py      # Spawn GitHub MCP server, fetch PR diff + metadata
├── reviewer.py        # PR diff → 3-point review via Sarvam-30B
├── tts.py             # Review text → spoken audio via Bulbul v3
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Sarvam APIs used

| Stage | API | Model |
|---|---|---|
| Speech-to-text | `POST https://api.sarvam.ai/speech-to-text` | `saaras:v3` |
| LLM extraction | `POST https://api.sarvam.ai/v1/chat/completions` | `sarvam-30b` |
| LLM review | `POST https://api.sarvam.ai/v1/chat/completions` | `sarvam-30b` |
| Text-to-speech | `POST https://api.sarvam.ai/text-to-speech` | `bulbul:v3` |

Authentication uses the `api-subscription-key` header (not a Bearer token).

---

## Troubleshooting

**No audio recorded / silent transcript**

Your system's default input device may not be the right one. Check available devices:

```python
import sounddevice
print(sounddevice.query_devices())
```

**`npx` not found**

Install Node.js: https://nodejs.org/

**`STT failed [404]`**

Ensure `SARVAM_API_KEY` is set correctly in `.env` and the key is active on your Sarvam dashboard.

**"Could not identify repo"**

The LLM couldn't match your speech to a repo. Try being more specific — say the repo name more clearly, or use the `owner/repo` format.

**"Found N open pull requests"**

Multiple PRs are open in the repo. The tool will speak their numbers and titles — listen and re-run saying the specific PR number.

**PortAudio / sounddevice install error (macOS)**

```bash
brew install portaudio
pip install sounddevice
```

---

## Limitations

- Recording is fixed at 10 seconds — no voice activity detection.
- Only reviews PRs from repos you own (the GitHub API call uses your PAT to list repos).
- The PR diff sent to the LLM is truncated at 2000 characters for very large diffs.
- Requires `npx` available in `PATH` at runtime (the GitHub MCP server is fetched on first run, which adds ~5s the first time).
