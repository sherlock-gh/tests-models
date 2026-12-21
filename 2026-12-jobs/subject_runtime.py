"""Fail-closed admission for the jobs Hermes integration.

Test 3's worker only implements its own gate/P/C broker contracts. It must not
be launched with a jobs task until the jobs-specific isolation and lifecycle
are implemented and verified. This module performs no inference or I/O to hosts.
"""
import sys
from pathlib import Path

COMPARISON = Path(__file__).resolve().parents[1] / '2026-12-comparison'
if str(COMPARISON) not in sys.path:
    sys.path.insert(0, str(COMPARISON))

from comparison import gates, runtime


class Blocked(RuntimeError):
    """Execution is unavailable; not a model failure."""


# Do not make these caller-configurable: these are implementation gaps, not
# permissions an operator can assert away with a manifest or command flag.
BLOCKERS = (
    'jobs-specific isolated Hermes broker and submission/checker lifecycle not implemented',
    'before/after engine, model and context verification not integrated',
    'jobs watchdog recovery, completion-token accounting and fault retry not integrated',
    'smoke material staging, web traces and sponsor/setup freeze gates not integrated',
)


def validate_setup(setup, options):
    """Apply test 3's discovered-constructor validation, without invoking Hermes."""
    return runtime.checked_tuning_kwargs(setup, options)


def validate_identity(text, model, engine):
    """Use test 3's inferctl parser; never infer a model or engine from defaults."""
    identity = gates.identity(text)
    if identity['model'] != model or identity['engine'] != engine:
        raise Blocked('served model or engine does not match requested setup')
    return identity


def run_real():
    # In particular, do not call gates.controller, telemetry, the Hermes
    # launcher, or touch material before all mandatory integration exists.
    raise Blocked('real Hermes execution blocked: ' + '; '.join(BLOCKERS))
