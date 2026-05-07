# gb — Plan

> The contract. If a future change drifts from this document, either update the document first or don't make the change.

---

## 1. Product, in one sentence

**`gb` makes the last six months of your engineering work answerable in the AI you already use, without you ever having to remember to capture it.**

It is a local-first context layer for engineers. The LLM is bring-your-own. The moat is the capture + structuring + retrieval of your work.

---

## 2. Who this is for

A 50-engineer team spread across blockchain, fullstack, backend, Go, DevOps, JS, Rust, Python, AI. They share **no codebase**. They share **the act of engineering**: every one of them commits, every one of them forgets why they did things, every one of them gets asked "what did you do this week?"

`gb` is therefore **personal-first**. Each engineer runs it on their own laptop, against their own git history. No central server is required for v1. Team features are explicitly deferred.

---

## 3. The problem

Engineers already have Claude / ChatGPT / Gemini open all day. Those models are great at reasoning over context. They are useless at *finding* context that doesn't exist anywhere queryable.

- `git log --grep` is keyword-only. No semantic search. No summarization. No connection across repos.
- Commit messages are often noise (`fix`, `wip`, `bump`).
- Standups, weekly recaps, and 1:1 prep require remembering what you did. Most engineers can't.
- Six months from now, "why did I do it this way?" has no good answer.
- Pasting diffs into a chat model every time is a workflow tax nobody pays consistently.

The hard part is not the AI. The hard part is **making your work queryable in the first place.**

---

## 4. The solution

A local Python app with two halves:

1. **A capture/index daemon** that watches your local git repos and turns each meaningful commit into a structured record in a local SQLite database.
2. **An MCP server** that exposes that database to whatever Claude (Desktop / Code / Project) you already use, so your existing AI gets a `search_work` tool.

Optional CLI surface for power users (`gb ask "..."`, `gb standup`, etc.) — but the **primary UX is MCP into Claude Desktop**.

### Why MCP-first

- Anyone with a Claude Pro subscription can connect a local MCP server with three lines in `claude_desktop_config.json`. **No API key, no extra billing, no new tool to learn.**
- Their existing Claude becomes "Claude that knows their work." That's the demo moment.
- The CLI exists for people without Claude or who prefer the terminal.

---

## 5. Non-goals (v1)

**Things we will NOT build, on purpose, to keep v1 shippable:**

- ❌ No team mode, no shared corpus, no central server.
- ❌ No code generation, no PR review, no "explain this codebase." Crowded markets — leave them to Cursor/Copilot/Claude Code.
- ❌ No web UI.
- ❌ No Slack bot, no Linear/Jira integration, no calendar.
- ❌ No automatic standup posting. We *generate* the text; the user pastes.
- ❌ No multi-user / auth / collaboration. Single-user, local-only.
- ❌ No cloud anything. Zero data leaves the laptop except via the user's own Claude (if they choose MCP).
- ❌ No fine-tuning. No agentic flows. No vector DB beyond SQLite.

These all become possible later. None are necessary for v1 to be good.

---

## 6. User journey

### Install (target: < 2 minutes)

```bash
pipx install gb
gb init ~/code/some-repo        # registers a repo to watch
gb index                        # one-time backfill of historical commits
gb mcp --print-config            # prints the snippet to paste into Claude Desktop
```

Paste the snippet into `~/Library/Application Support/Claude/claude_desktop_config.json`, restart Claude Desktop.

### Daily use

User does normal git work. `gb` background-indexes new commits (post-commit hook installed by `gb init`).

In Claude Desktop:

> User: "What did I work on this week?"
>
> *Claude calls `search_work(since="7d")` → MCP server returns structured commits → Claude synthesizes.*
>
> Claude: "You spent Mon–Wed on the Stripe webhook retry logic in `payments-api`, finishing PR #482. Thursday you migrated the auth service from session cookies to JWT (commit `a3f9c2`). Friday was infra — bumping the k8s base image and fixing a CI flake."

That moment is the product.

### CLI fallback

For people who don't use Claude Desktop:

```bash
gb ask "how did I handle the JWT refresh issue last month?"
gb standup
gb week
gb why src/auth/refresh.ts:142
```

---

## 7. Architecture

```
┌─ Local capture (background) ───────────────────────────────────┐
│  • git post-commit hook → calls `gb index --incremental`       │
│  • walks git log for registered repos                          │
│  • extracts per-commit: msg, author, date, files, diff stats   │
│  • writes to ~/.gb/db.sqlite                                   │
│  • v1: NO LLM enrichment. Raw commit records only.             │
│  • v2: optional Ollama enrichment for richer journal entries.  │
└────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─ Storage (~/.gb/) ─────────────────────────────────────────────┐
│  • db.sqlite        — commits, repos, files, BM25 index        │
│  • journal/<author>/<date>.md (v2+, generated)                 │
│  • config.toml      — list of registered repos, prefs          │
└────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─ Surface ──────────────────────────────────────────────────────┐
│  MCP server  (FastMCP, stdio transport)                        │
│    ↳ tool: search_work(query, since?, repo?, author?)          │
│  CLI         (typer)                                           │
│    ↳ gb init / index / mcp / ask / standup / week / why        │
└────────────────────────────────────────────────────────────────┘
```

### Component responsibilities

| Module | Owns |
|---|---|
| `gb.config` | reading/writing `~/.gb/config.toml`, registered repos list |
| `gb.indexer.git_walker` | shelling out to `git`, parsing commit log, extracting changes |
| `gb.indexer.store` | SQLite schema, upsert logic, FTS5 index for BM25 |
| `gb.retrieval.bm25` | keyword scoring via SQLite FTS5 |
| `gb.retrieval.hybrid` | rank fusion (v1: just BM25; v2: BM25 + vector) |
| `gb.mcp_server` | FastMCP server exposing tools |
| `gb.cli` | typer-based CLI |
| `gb.hooks` | git hook installer/uninstaller |

---

## 8. Data model (SQLite)

```sql
CREATE TABLE repos (
    id          INTEGER PRIMARY KEY,
    path        TEXT UNIQUE NOT NULL,         -- absolute path
    name        TEXT NOT NULL,                -- inferred from folder name
    added_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE commits (
    id              INTEGER PRIMARY KEY,
    repo_id         INTEGER NOT NULL REFERENCES repos(id),
    sha             TEXT NOT NULL,
    author_name     TEXT NOT NULL,
    author_email    TEXT NOT NULL,
    committed_at    TEXT NOT NULL,            -- ISO 8601
    subject         TEXT NOT NULL,            -- first line of msg
    body            TEXT,                     -- rest of msg
    files_changed   INTEGER NOT NULL,
    insertions      INTEGER NOT NULL,
    deletions       INTEGER NOT NULL,
    UNIQUE (repo_id, sha)
);

CREATE TABLE commit_files (
    commit_id   INTEGER NOT NULL REFERENCES commits(id),
    path        TEXT NOT NULL,
    change_type TEXT NOT NULL,                -- A/M/D/R
    insertions  INTEGER,
    deletions   INTEGER,
    PRIMARY KEY (commit_id, path)
);

-- Full-text search index (BM25 by default in SQLite FTS5)
CREATE VIRTUAL TABLE commits_fts USING fts5(
    subject,
    body,
    file_paths,                               -- space-joined paths for keyword hit
    content='',                               -- external content; populated by triggers
    tokenize='porter unicode61'
);

-- v2: vector index added separately via sqlite-vec
-- CREATE VIRTUAL TABLE commits_vec USING vec0(embedding float[384]);
```

Triggers keep `commits_fts` in sync with `commits` + `commit_files`.

---

## 9. MCP tool surface — v1

Exactly **one** tool. Resist the urge to add more until this one is good.

```python
@mcp.tool()
def search_work(
    query: str,
    since: str | None = None,         # "7d", "30d", "2026-04-01", or None
    repo: str | None = None,          # repo name filter
    author: str | None = None,        # filter to specific author email/name
    limit: int = 20,
) -> list[CommitHit]:
    """Search the user's local git history with hybrid retrieval.

    Returns ranked commits with subject, body, files changed, and diff stats.
    The calling LLM is expected to synthesize a natural-language answer from these.
    """
```

`CommitHit` is a structured record (Pydantic model) the model can reason over: sha, repo, date, subject, body, files (with change types and stats), score.

**v2 additions** (deferred): `my_day`, `my_week`, `why_line`, `who_touched`.

---

## 10. CLI surface — v1

```
gb init [REPO_PATH]      Register a repo for indexing. Installs post-commit hook.
gb deinit [REPO_PATH]    Unregister a repo. Removes hook.
gb index [--full]        Backfill / refresh commits for registered repos.
gb mcp [--print-config]  Run the MCP server (stdio). --print-config prints the
                         Claude Desktop snippet and exits.
gb ask "QUERY"           Local CLI alternative to asking via Claude.
                         v1: prints retrieved commits as text.
                         v2: optionally synthesizes via local Ollama.
gb status                Show registered repos, commit count, last index time.
```

Deferred to v2: `gb standup`, `gb week`, `gb why`.

---

## 11. Phased build plan

### v1 — "Useful skeleton" (this week, ~3–4 sessions)

Goal: someone on the team can `pipx install gb`, register a repo, paste an MCP snippet, and ask their Claude Desktop "what did I work on this week?" and get a real answer.

- [ ] **Session 1 (now)**: scaffold, plan, deps, stub modules, CLI shell.
- [ ] **Session 2**: git indexer (walk log, parse commits, write to SQLite). `gb init`, `gb index` working end-to-end on one local repo.
- [ ] **Session 3**: BM25 retrieval via FTS5. `gb ask` prints ranked commits in terminal.
- [ ] **Session 4**: MCP server with `search_work` tool. `gb mcp --print-config` outputs Claude snippet. End-to-end test in Claude Desktop.

**Out of scope for v1**: enrichment, vector search, hooks (manual `gb index` is fine), multi-repo sweep, journal generation.

### v2 — "Smarter retrieval" (next week)

- Hybrid retrieval: add vector index via `sqlite-vec` + local embedder (`fastembed` with `BAAI/bge-small-en`).
- Optional Ollama enrichment: small model writes a 1-paragraph "why" per commit during indexing.
- Per-day journal entries written to `~/.gb/journal/`.
- Additional MCP tools: `my_day`, `my_week`.
- CLI: `gb standup`, `gb week`.
- Auto post-commit hook installer.

### v3 — "Workflow embedding"

- `why_line` MCP tool / `gb why` CLI: combines git blame + commit context.
- Branch + PR awareness (read GitHub PR titles/descriptions if `gh` CLI is configured).
- Linear/Jira ticket linking via commit message parsing.
- Decision extraction (commits that look architectural → drafted ADRs).

### v4 — "Optional team mode"

- Opt-in: an engineer can choose to publish redacted journal entries to a shared GitHub repo.
- A second MCP tool `search_team_memory` queries that shared repo.
- This is the only phase that introduces multi-user state. Everything before is single-user.

---

## 12. v1 success criteria

We do not declare v1 done until **all** of these are true:

1. `pipx install gb` works on a clean macOS machine.
2. `gb init <path>` registers a repo and `gb index` populates SQLite from real git history with no errors.
3. `gb ask "QUERY"` returns relevant commits ranked by BM25 in under 500ms for a 1000-commit repo.
4. `gb mcp --print-config` outputs a valid Claude Desktop config snippet.
5. After pasting that snippet and restarting Claude Desktop, asking Claude "what did I work on this week?" produces an answer that cites real commits from the user's repo.
6. README explains install + Claude Desktop config + one demo query in under 200 lines.

---

## 13. Explicit "deferred to v2+" list

To prevent scope creep, every time we feel tempted to add one of these in v1, we look at this list and stop:

- Vector embeddings of any kind
- Local LLM enrichment (Ollama)
- Reranking
- `my_day`, `my_week`, `why`, `who_touched` MCP tools
- `gb standup`, `gb week`, `gb why` CLI commands
- Auto-installed post-commit hook
- Multi-repo background sweep / file watcher
- Journal markdown files in `~/.gb/journal/`
- Pretty TUI output / colors / spinners (plain text is fine for v1)
- Configuration UI / `gb config` command (edit TOML directly)
- Claude API direct integration (we are MCP-first; API integration is v3)
- Any team / shared / network feature

---

## 14. Open questions (decide as we hit them)

- **OS support**: macOS-first definitely. Linux should work for free. Windows: out of scope unless someone asks.
- **Indexing scope per repo**: all branches, or current branch only? *Tentative answer: all reachable commits via `git log --all`.*
- **Author filter default**: should `search_work` default to the current git user, or all authors? *Tentative: all authors, with current user as a CLI default.*
- **Diff content storage**: store full diffs in SQLite (size!) or just stats + paths? *Tentative: stats + paths only for v1. LLM can request diff via a follow-up tool in v2 if needed.*
- **Hook auto-install**: do we install the post-commit hook on `gb init`, or leave it manual? *Tentative: print a one-liner the user can copy. Auto-install in v2.*

---

## 15. Decisions log

Append-only. Each decision lives forever so we don't re-litigate.

| Date | Decision | Why |
|---|---|---|
| 2026-05-07 | **Personal-first, not team-first.** No shared corpus in v1. | Team is fragmented across 9 stacks; shared corpus has near-zero retrieval overlap. Personal value compounds for individuals regardless of stack. |
| 2026-05-07 | **MCP-first, not CLI-first.** MCP into Claude Desktop is the primary UX. | Zero install friction for consumers; uses Claude they already pay for; no API key required. |
| 2026-05-07 | **Python over TypeScript.** | Future versions will need local AI processing (embeddings, reranking, enrichment). Python ecosystem dominates. Modern `uv`/`pipx` makes distribution acceptable. |
| 2026-05-07 | **No enrichment in v1.** Raw commit records only. | Removes Ollama dependency from v1. Lets us validate retrieval quality before adding cost. |
| 2026-05-07 | **One MCP tool in v1: `search_work`.** | Resist multi-tool surface until the one tool is genuinely good. |
| 2026-05-07 | **SQLite FTS5 for v1 retrieval.** | Built into stdlib SQLite, BM25 by default, zero extra deps. Vector search added in v2. |
