"""MCP server — exposes gb's retrieval to Claude Desktop / Code via stdio.

v1 surface: a single tool, `search_work`. Resist adding more until that one is
genuinely good. See PLAN.md § 9 and § 13.

To be implemented in session 4.
"""

from __future__ import annotations

import json

# FastMCP is imported lazily inside run_stdio() so the CLI doesn't pay the
# import cost for commands that don't use it.


def run_stdio() -> None:
    """Start the MCP server on stdio. This is what Claude Desktop spawns."""
    raise NotImplementedError("Implemented in session 4 — see PLAN.md § 11")


def print_claude_desktop_config() -> None:
    """Print a JSON snippet the user can paste into claude_desktop_config.json."""
    snippet = {
        "mcpServers": {
            "gb": {
                "command": "gb",
                "args": ["mcp"],
            }
        }
    }
    print("Add this to ~/Library/Application Support/Claude/claude_desktop_config.json")
    print("(or merge it into your existing 'mcpServers' block):\n")
    print(json.dumps(snippet, indent=2))
    print("\nThen fully quit and reopen Claude Desktop.")
