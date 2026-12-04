"""Game Studio Pro Max: one offline CLI entry point.

Dispatches only fixed local modules. Does not launch clients or infer approval.
"""
import importlib
import sys

# Keep all legacy module CLIs available; no second implementation of their logic.
COMMANDS = {
    "install": ("studio_setup", ("install",), "Preview/apply project setup"),
    "update": ("studio_setup", ("update",), "Preview/apply managed updates"),
    "doctor": ("studio_setup", ("doctor",), "Read-only local diagnostics"),
    "delegation": ("studio_delegation", (), "Advise a budget-aware hybrid execution mode"),
    "director": ("studio_director", (), "Propose a task and specialist"),
    "tasks": ("studio_tasks", (), "Explicit task lifecycle"),
    "checkpoint": ("studio_checkpoint", (), "Save/resume compact checkpoints"),
    "context": ("studio_context", (), "Local text index (use private DB)"),
    "pack": ("studio_pack", (), "Build bounded context"),
    "context-route": ("studio_context_router", (), "Suggest relevant context"),
    "intelligence": ("studio_intelligence", (), "Recommend native capability"),
    "catalog": ("studio_native_catalog", (), "Import/discover native metadata"),
    "dispatch": ("studio_dispatch", (), "Prepare/inspect a native dispatch"),
    "budget": ("studio_budget", (), "Local token accounting"),
    "memory": ("studio_memory", (), "Reviewed project memory"),
    "parallel": ("studio_parallel", (), "Supervised wave proposals"),
    "benchmark": ("studio_benchmark", (), "Public data-only game studio benchmark"),
    "calibration": ("studio_calibration", (), "Plan and report matched offline calibration"),
    "optimization": ("studio_optimization", (), "Reviewed pilot observations"),
    "runtime": ("studio_runtime", (), "Plan/reserve/settle supervised waves"),
    "t0": ("studio_t0", (), "Bounded deterministic controller operations"),
    "controller": ("studio_execution_controller", (), "Bind and replay scoped native turn control"),
    "monitor": ("studio_execution_monitor", (), "Inspect native execution stop thresholds"),
    "telemetry": ("studio_telemetry", (), "Inspect private native usage evidence"),
    "bridge": ("studio_host_bridge", (), "Portable native handoffs/receipts"),
    "atlas": ("studio_atlas", (), "Search design library"),
    "compose": ("studio_composer", (), "Compose game design proposal"),
    "integrate": ("studio_integrate", (), "Propose Godot integration"),
    "simulate": ("studio_simulate", (), "Deterministic simulations"),
    "experiments": ("studio_experiments", (), "Sensitivity experiments"),
    "combat-physics": ("studio_combat_physics", (), "Combat/trajectory experiments"),
    "godot-check": ("studio_godot_check", (), "Run local Godot checks explicitly"),
    "plugins": ("studio_plugins", (), "Advisory tool registry"),
    "mcp": ("studio_mcp", (), "Read-only stdio server"),
}


def help_text():
    lines = ["Game Studio Pro Max — supervised local CLI",
             "Usage: python -m tools.studio COMMAND [arguments]",
             "Use COMMAND --help for its existing options.", "", "Commands:"]
    lines.extend("  %-17s %s" % (name, entry[2]) for name, entry in COMMANDS.items())
    lines.extend(["", "No automatic execution or approval. Native clients remain separate."])
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args == ["--help"] or args == ["-h"]:
        print(help_text())
        return 0
    command, *rest = args
    if command not in COMMANDS:
        print("Unknown Studio command: " + command, file=sys.stderr)
        return 2
    module, prefix, _ = COMMANDS[command]
    old = sys.argv
    try:
        sys.argv = ["python -m tools.studio " + command, *prefix, *rest]
        return importlib.import_module("tools." + module).main()
    finally:
        sys.argv = old


if __name__ == "__main__":
    raise SystemExit(main())
