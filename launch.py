"""Entry point for source installs and Windows bundles."""
from pathlib import Path
import sys

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from gplus.__main__ import main

if __name__ == "__main__":
    interactive = len(sys.argv) == 1 and getattr(sys, "frozen", False)
    try:
        if interactive:
            choice = input("Register Gorchera Plus MCP: 1 Codex / 2 Claude Code / 3 Show JSON / Enter Cancel: ")
            if choice not in ("1", "2", "3"):
                sys.exit(0)
            sys.argv.extend(["install", {"1":"codex","2":"claude","3":"json"}[choice]])
            mode = input("Worker: Enter local checks only / 1 Codex / 2 Claude Code: ").strip()
            if mode:
                if mode not in ("1","2"):
                    raise ValueError("Unknown worker; nothing installed")
                model = input("Exact worker model ID: ").strip()
                if input("Jobs send goals to this provider and may incur charges. Type YES to enable: ") != "YES":
                    sys.exit(0)
                sys.argv.extend(["--provider", {"1":"codex","2":"claude"}[mode],"--model",model])
        sys.exit(main())
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        if interactive and sys.stdin.isatty():
            input("Press Enter to close.")
