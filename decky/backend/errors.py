"""Failed update step guidance, in parity with bazzite_portal/core/errors.py.

Keep the patterns and their order identical to Portal's _error_category so the
panel and the desktop show the same message. Raw UUPD output never reaches the
panel: an unrecognized failure gets the generic message and stays in the logs.
"""
import re

from . import messages as text

_SPACE_ERROR = re.compile(
    # Native ENOSPC, bootc preflight, and libostree reserve/delta failures.
    r"\b(?:no space left on device|ENOSPC|insufficient free space for)\b"
    r"|\bmin-free-space-(?:percent '[0-9]+%'|size [0-9]+MB) would be exceeded\b"
    r"|\bDelta requires [^\n]+ free space, but only [^\n]+ available\b",
    re.IGNORECASE,
)
_CONNECTION_ERROR = re.compile(
    r"\b(?:could not resolve (?:host|hostname)|name or service not known|"
    r"temporary failure in name resolution|no route to host|host is unreachable|"
    r"network is unreachable|connection refused|connection reset by peer|"
    r"connection was closed|connection closed unexpectedly|could not connect to server)\b",
    re.IGNORECASE,
)
_SERVER_BUSY = re.compile(
    r"\b(?:Server returned HTTP\s+(?:429|500|503)|"
    r"Server returned status\s+(?:429|500|503))\b",
    re.IGNORECASE,
)
_REPOSITORY_METADATA_UNAVAILABLE = re.compile(
    r"\b(?:Cannot download repomd\.xml: .*All mirrors were tried|"
    r"Cannot download [^\n]+: All mirrors were tried|"
    r"No more mirrors to try - All mirrors were already tried without success|"
    r"Cannot download, all mirrors were already tried without success)\b",
    re.IGNORECASE,
)
_LAYER_CONFLICT = re.compile(
    r"\b(?:nothing provides .+ needed by .+|cannot install both .+ and .+|"
    r"package .+ conflicts with .+ provided by .+|"
    r"package .+ requires .+, but none of the providers can be installed)\b",
    re.IGNORECASE,
)
_CHECKSUM_FAILURE = re.compile(
    r"\b(?:corrupted (?:metadata )?(?:object|file); checksum expected=['\"]?|"
    r"checksum mismatch [^\n]+|"
    r"zchunk header checksum didn't match expected checksum)\b",
    re.IGNORECASE,
)
_SIGNATURE_FAILURE = re.compile(
    r"\b(?:Can't check signature: public key not found|BAD signature|Key revoked|Expired signature)\b",
    re.IGNORECASE,
)
# rpm-ostree lists requested layered packages that no enabled repository
# provides, e.g. "error: Packages not found: coolercontrol, foo".
_PACKAGE_NAME = r"[\w.+:@~/()-]{1,128}"
_PACKAGES_NOT_FOUND = re.compile(rf"\bPackages not found: ({_PACKAGE_NAME}(?:, {_PACKAGE_NAME})*)")
_MAX_LISTED_PACKAGES = 5
_PORTAL_MESSAGES = frozenset({text.STEP_FAILED, text.STEP_REPORTED_FAILURE})


def _category(evidence):
    if _SPACE_ERROR.search(evidence):
        return text.STEP_NO_SPACE.format(minimum_free_space="3%")
    if _SIGNATURE_FAILURE.search(evidence):
        return text.STEP_SIGNATURE
    if _CHECKSUM_FAILURE.search(evidence):
        return text.STEP_CHECKSUM
    if _LAYER_CONFLICT.search(evidence):
        return text.STEP_LAYER_CONFLICT
    if _SERVER_BUSY.search(evidence):
        return text.STEP_SERVER_BUSY
    if _CONNECTION_ERROR.search(evidence):
        return text.STEP_CONNECTION
    if _REPOSITORY_METADATA_UNAVAILABLE.search(evidence):
        return text.STEP_REPOSITORY
    # Last, so a network or repository failure that hid the packages wins.
    missing = _PACKAGES_NOT_FOUND.search(evidence)
    if missing:
        names = list(dict.fromkeys(missing[1].split(", ")))
        listed = ", ".join(names[:_MAX_LISTED_PACKAGES]) + (", …" if len(names) > _MAX_LISTED_PACKAGES else "")
        return text.STEP_PACKAGES_NOT_FOUND.format(packages=listed)
    return None


def step_error(module):
    """Text for a step's error field, matching the desktop's failed-step row."""
    status = module.get("status")
    raw = module.get("error")
    if status != "failed" and not raw:
        return raw
    detail = str(raw or module.get("detail") or "").strip()
    logs = module.get("logs") if status == "failed" else ()
    logs = logs if isinstance(logs, (list, tuple)) else ()
    evidence = "\n".join([detail, *(line for line in logs if isinstance(line, str))])
    # Portal-written step messages pass through, as they do on the desktop.
    return _category(evidence) or (detail if detail in _PORTAL_MESSAGES else text.STEP_FAILED)
