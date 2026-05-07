# gb

> Your engineering work, finally answerable in the AI you already use.

`gb` is a local-first context layer for engineers. It indexes your git history into a searchable database and exposes it to Claude (Desktop / Code) via [MCP](https://modelcontextprotocol.io). Your existing Claude becomes Claude-that-knows-your-work.

**No API key. No cloud. No data leaves your laptop except via your own Claude.**

---

## Status: pre-v1 (scaffold)

This repo is currently a scaffold. Functionality lands incrementally per [`PLAN.md`](./PLAN.md).

Read `PLAN.md` before contributing or making changes. It's the contract.

---

## What it will do (v1)

```bash
pipx install gb
gb init ~/code/my-repo
gb index
gb mcp --print-config              # paste the snippet into Claude Desktop config
```

Then, in Claude Desktop:

> **You:** What did I work on this week?
>
> **Claude:** *(uses the `search_work` MCP tool)* You spent Monday and Tuesday on the Stripe webhook retry logic in `payments-api`, finishing PR #482. Wednesday you migrated auth from session cookies to JWT (commit `a3f9c2`). Thursday and Friday were infra…

That's the product.

---

## What it explicitly is not

- ❌ Not a code generator. Use Cursor / Claude Code for that.
- ❌ Not a team chatbot. v1 is single-user, on your laptop.
- ❌ Not a SaaS. There is no server. There is no signup.
- ❌ Not stack-specific. It works on any language because it's about git, not code semantics.

See `PLAN.md` § 5 for the full non-goals list and § 13 for what's explicitly deferred.

---

## Why this exists

Engineers already have Claude / GPT / Gemini. Those models reason brilliantly over context they're given. They have **zero way to find your context.**

- `git log --grep` is keyword-only.
- Pasting diffs into a chat every time is a tax nobody pays consistently.
- Six months from now, "why did I do this?" has no good answer in any tool.

`gb` does the boring, durable work of capturing and indexing. Your AI does the synthesis. You bring whichever AI you want.

---

## Design choices, in one paragraph

Python, because future versions need local AI processing (embeddings, enrichment, reranking) and Python's ecosystem dominates there. SQLite + FTS5 for v1 retrieval because BM25 is built in and zero extra deps. MCP-first surface because every engineer with a Claude Pro subscription can connect a local MCP server with three lines of config and no API key. Personal-first scope because the target team is fragmented across 9 stacks and a shared corpus would have near-zero retrieval overlap; team mode comes in v4 once individuals are using v1.

Full reasoning in `PLAN.md` § 15 (decisions log).

---

## Development

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync                     # install deps into .venv
uv run gb --help            # run the CLI
uv run pytest               # run tests
```

To initialize git tracking (not done automatically by the scaffold):

```bash
git init && git add -A && git commit -m "Initial scaffold"
```

---

## Layout

```
gb/
├── PLAN.md                 # the contract
├── README.md               # you are here
├── pyproject.toml
├── src/gb/
│   ├── __init__.py
│   ├── cli.py              # typer-based CLI entrypoint
│   ├── config.py           # ~/.gb/config.toml read/write
│   ├── indexer/
│   │   ├── git_walker.py   # parse git log
│   │   └── store.py        # SQLite schema + upserts
│   ├── retrieval/
│   │   ├── bm25.py         # FTS5 BM25 search
│   │   └── hybrid.py       # rank fusion (v2: + vector)
│   ├── mcp_server.py       # FastMCP server, exposes search_work
│   └── models.py           # Pydantic models
└── tests/                  # added in session 2+
```

---

## License

TBD.
