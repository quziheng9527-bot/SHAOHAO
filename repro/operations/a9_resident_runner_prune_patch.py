#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reference integration points for a9_resident_runner.py.

This file is intentionally not a standalone runner. It shows the minimal
storage-boundary integration for operators applying the fix to a private copy
of the resident runner. It does not modify V1, native dynamics, or payload
schema.

Paste points:
1. after `HERE=...` and before the runner imports:
       from a9_storage_guard import StorageGuardPruner, StorageBoundaryError
       GUARD = StorageGuardPruner(HERE)
2. inside main(), after `write_status` is defined:
       storage_mode_gate()
3. at the top of each resident loop iteration and before final cp_save:
       if not storage_preflight_or_stop(write_status):
           return
4. replace `def prune(): pass` with the `prune()` below.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable

from a9_storage_guard import StorageGuardPruner, StorageBoundaryError

ROOT = Path(__file__).resolve().parent
GUARD = StorageGuardPruner(ROOT)


def storage_mode_gate() -> str:
    """Default to on-demand; continuous dynamics needs explicit opt-in."""
    requested = os.environ.get("A9_RUN_MODE") or None
    return GUARD.assert_run_mode(requested)


def storage_preflight_or_stop(write_status: Callable[..., Any]) -> bool:
    """Stop before writing when the configured capacity boundary is reached."""
    decision = GUARD.preflight()
    if decision.ok:
        return True
    GUARD.record_safe_stop(decision)
    write_status(False, storage_state="SAFE_STOPPED", storage_reason=decision.reason,
                 storage_action=decision.action)
    print("RESIDENT_SAFE_STOPPED_STORAGE", decision.action, decision.reason, flush=True)
    return False


def prune() -> bool:
    """Bounded replacement for the previous no-op prune().

    `run` and `write_status` are existing locals in a9_resident_runner.main().
    This function keeps the existing checkpoint/trace write path untouched.
    """
    decision = GUARD.prune(current_step=int(run.step), apply=True)
    if decision.ok:
        return True
    GUARD.record_safe_stop(decision)
    write_status(False, storage_state="SAFE_STOPPED", storage_reason=decision.reason,
                 storage_action=decision.action)
    print("RESIDENT_PRUNE_SAFE_STOPPED", decision.action, decision.reason, flush=True)
    return False
