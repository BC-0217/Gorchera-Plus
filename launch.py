"""Entry point for source installs and Windows bundles."""
from pathlib import Path
import sys

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from gplus import __version__
from gplus.__main__ import main

if __name__ == "__main__":
    interactive = len(sys.argv) == 1 and getattr(sys, "frozen", False)
    try:
        if interactive:
            print(f"\n  GORCHERA PLUS   /   {__version__}    |    Standalone MCP")
            print("  " + "=" * 62)
            print("  [1] Codex     [2] Claude Code     [3] Export MCP JSON")
            print("  " + "-" * 62)
            print("  OPTIONAL   GorcheraProviders.exe  |  Visual worker dashboard")
            print("  No GUI required. Use 'profile init --help' for CLI setup.")
            print("  " + "=" * 62)
            choice = input("  Choose 1-3 or press Enter to quit: ").strip()
            if choice not in ("1", "2", "3"):
                sys.exit(0)
            sys.argv.extend(["install", {"1":"codex","2":"claude","3":"json"}[choice]])
            mode = input("Worker: Enter local checks / 1 Codex / 2 Claude Code / 3 Gemini / 4 agy: ").strip()
            if mode:
                providers = {"1":"codex","2":"claude","3":"gemini","4":"agy"}
                if mode not in providers:
                    raise ValueError("Unknown worker; nothing installed")
                model = input("Exact worker model ID: ").strip()
                if input("Jobs send goals to this provider and may incur charges. Type YES to enable: ") != "YES":
                    sys.exit(0)
                sys.argv.extend(["--provider", providers[mode],"--model",model])
        sys.exit(main())
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        if interactive and sys.stdin.isatty():
            input("Press Enter to close.")
