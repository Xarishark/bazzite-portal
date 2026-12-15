"""Decky wire data: compact status and on-demand incremental logs."""
import re
from secrets import token_hex

from .errors import step_error

LOG_KEYS = ("logs", "rollback_logs", "cancel_logs", "channel_logs", "cache_logs")
MODULE_FIELDS = {"id", "name", "status", "detail", "error", "fraction", "source"}
# Brew names UUPD skipped for needing sudo; same bounds as the Portal model.
MAX_MANUAL_PACKAGES = 32
_BREW_NAME = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_+@.-]{0,127}(?:/[a-zA-Z0-9_][a-zA-Z0-9_+@.-]{0,127}){0,2}")
MANAGEMENT_FIELDS = {"known", "error", "summary", "cancel_target", "channel_status"}


def _module(module, steps):
    compact = {name: value for name, value in module.items() if name in MODULE_FIELDS}
    if steps and ("error" in module or module.get("status") == "failed"):
        # Same guidance as the desktop rows; raw UUPD output stays in the logs.
        compact["error"] = step_error(module)
    manual = module.get("manual") if steps else None
    if isinstance(manual, list):
        names = [name for name in manual if isinstance(name, str) and _BREW_NAME.fullmatch(name)]
        if names:
            compact["manual"] = list(dict.fromkeys(names))[:MAX_MANUAL_PACKAGES]
    return compact


def compact_state(state):
    """Keep raw worker data for validation, never send its histories to Decky."""
    result = dict(state)
    snapshot = state.get("snapshot")
    if isinstance(snapshot, dict):
        snapshot = {key: value for key, value in snapshot.items()
                    if key != "logs" and not key.endswith("_logs")}
        for key in ("modules", "module_plan"):
            if isinstance(snapshot.get(key), list):
                snapshot[key] = [_module(module, key == "modules") for module in snapshot[key] if isinstance(module, dict)]
        if isinstance(snapshot.get("management"), dict):
            snapshot["management"] = {key: value for key, value in snapshot["management"].items()
                                      if key in MANAGEMENT_FIELDS}
        result["snapshot"] = snapshot
    return result


def _overlap(previous, current):
    """Longest old suffix matching the new prefix, including journal rotation."""
    # Prefix-function matching is linear even for thousands of repeated lines.
    values = current + [None] + previous
    lengths = [0] * len(values)
    for index in range(1, len(values)):
        matched = lengths[index - 1]
        while matched and values[index] != values[matched]:
            matched = lengths[matched - 1]
        if values[index] == values[matched]:
            matched += 1
        lengths[index] = matched
    return lengths[-1] if lengths else 0


class LogReader:
    """One bounded previous view; stale/reopened clients receive a fresh reset."""
    def __init__(self):
        self.cursor = None
        self.sections = {}

    def read(self, snapshot, cursor):
        snapshot = snapshot or {}
        patches, sections = {}, {}
        reset = cursor is None or cursor != self.cursor
        for key in LOG_KEYS:
            kind = key.removesuffix("_logs")
            identity = ((snapshot.get("service"), snapshot.get("run")) if key == "logs" else
                        (snapshot.get(kind + "_unit"), snapshot.get(kind + "_invocation")))
            lines = snapshot.get(key)
            current = [line for line in lines if isinstance(line, str)] if isinstance(lines, list) else []
            old_identity, previous = self.sections.get(key, (None, []))
            sections[key] = (identity, current)
            if reset or old_identity != identity:
                patches[key] = {"reset": True, "remove": 0, "lines": current}
            elif previous != current:
                overlap = _overlap(previous, current)
                patches[key] = {"reset": False, "remove": len(previous) - overlap,
                                "lines": current[overlap:]}
        self.sections = sections
        self.cursor = token_hex(16)
        return {"cursor": self.cursor, "sections": patches}
