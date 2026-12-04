#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Isolated synthetic tests for the A9 storage boundary guard.

No real A9 state, identity, checkpoint, history or credential is touched.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a9_storage_guard import DEFAULT_POLICY, StorageBoundaryError, StorageGuardPruner  # noqa: E402


def checkpoint(root: Path, step: int, valid: bool = True) -> Path:
    path = root / f"a9_resident_cp_{step:010d}.json"
    if valid:
        path.write_text(json.dumps({
            "schema": "a9-full-resume-checkpoint-v1",
            "step": step,
            "synthetic_padding": "x" * 128,
        }), encoding="utf-8")
    else:
        path.write_bytes(b"")
    return path


class StorageGuardTests(unittest.TestCase):
    def make_root(self, overrides=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "a9_resident" / "traces").mkdir(parents=True)
        (root / "a9_resident" / "archive").mkdir(parents=True)
        policy = copy.deepcopy(DEFAULT_POLICY)
        policy["capacity"]["min_free_bytes"] = 0
        policy["capacity"]["critical_free_bytes"] = 0
        policy["capacity"]["max_used_percent"] = 100
        for key, value in (overrides or {}).items():
            if isinstance(value, dict) and isinstance(policy.get(key), dict):
                policy[key].update(value)
            else:
                policy[key] = value
        (root / "a9_resident_config.json").write_text(
            json.dumps({"start_checkpoint": str(checkpoint(root, 100))}), encoding="utf-8")
        (root / "a9_resident_status.json").write_text(
            json.dumps({"step": 300, "running": True}), encoding="utf-8")
        return root, policy

    def test_protects_latest_checkpoint_ledger_and_hot_trace(self):
        root, policy = self.make_root({
            "retention": {"keep_checkpoints": 1, "keep_traces": 1, "hot_window_steps": 0},
            "capacity": {"max_managed_bytes": 10**9, "max_archive_bytes": 10**9},
        })
        old_cp = checkpoint(root, 100)
        mid_cp = checkpoint(root, 200)
        latest_cp = checkpoint(root, 300)
        invalid_cp = checkpoint(root, 400, valid=False)
        ledger = root / "a9_resident" / "structured_generation_ledger.jsonl"
        ledger.write_text("experience-must-stay\n", encoding="utf-8")
        traces = []
        for step in (100, 200, 300):
            path = root / "a9_resident" / "traces" / f"segment_{step:010d}.jsonl"
            path.write_bytes(os.urandom(1024))
            traces.append(path)

        guard = StorageGuardPruner(root, policy=policy)
        decision = guard.prune(current_step=300, apply=True)
        self.assertTrue(decision.ok, decision.as_dict())
        self.assertTrue(latest_cp.exists())
        self.assertTrue(old_cp.exists(), "configured recovery checkpoint must be preserved")
        self.assertTrue(ledger.exists())
        self.assertTrue(traces[-1].exists())
        self.assertFalse(mid_cp.exists())
        self.assertFalse(invalid_cp.exists())
        self.assertGreaterEqual(decision.details["archived"], 3)
        report = guard.recovery_report()
        self.assertEqual(report["latest_valid"]["step"], 300)

    def test_capacity_ceiling_stops_instead_of_infinite_growth(self):
        root, policy = self.make_root({
            "retention": {"keep_checkpoints": 0, "keep_traces": 0, "hot_window_steps": 0},
            "capacity": {"max_managed_bytes": 1000, "max_archive_bytes": 1000},
        })
        trace = root / "a9_resident" / "traces" / "segment_0000000100.jsonl"
        trace.write_bytes(os.urandom(4096))
        config_before = (root / "a9_resident_config.json").read_bytes()
        guard = StorageGuardPruner(root, policy=policy)
        decision = guard.prune(current_step=300, apply=True)
        self.assertFalse(decision.ok)
        self.assertIn(decision.action, ("SAFE_STOP_OFFLOAD_FAILED", "SAFE_STOP_POST_PRUNE"))
        self.assertEqual((root / "a9_resident_config.json").read_bytes(), config_before)
        status = json.loads((root / "a9_resident_status.json").read_text(encoding="utf-8"))
        self.assertEqual(status["storage_state"], "SAFE_STOPPED")
        self.assertFalse(status["running"])

    def test_offload_requires_different_filesystem_by_default(self):
        root, policy = self.make_root({
            "retention": {"keep_checkpoints": 0, "keep_traces": 0, "hot_window_steps": 0},
            "capacity": {"max_managed_bytes": 1000, "max_archive_bytes": 1000},
        })
        policy["offload"] = {
            "enabled": True,
            "dir": str(root / "offload"),
            "require_different_filesystem": True,
            "allow_same_device_for_testing": False,
        }
        trace = root / "a9_resident" / "traces" / "segment_0000000100.jsonl"
        trace.write_bytes(os.urandom(4096))
        guard = StorageGuardPruner(root, policy=policy)
        decision = guard.prune(current_step=300, apply=True)
        self.assertFalse(decision.ok)
        self.assertEqual(decision.action, "SAFE_STOP_OFFLOAD_FAILED")

        policy["offload"]["allow_same_device_for_testing"] = True
        decision2 = guard.prune(current_step=300, apply=True)
        self.assertTrue(decision2.ok, decision2.as_dict())
        offloaded = list((root / "offload").glob("*.gz"))
        self.assertEqual(len(offloaded), 1)

    def test_enospc_preflight_never_changes_recovery_pointer(self):
        root, policy = self.make_root({"capacity": {"min_free_bytes": 10**15}})
        valid_cp = checkpoint(root, 100)
        before = valid_cp.read_bytes()
        config_before = (root / "a9_resident_config.json").read_bytes()
        guard = StorageGuardPruner(root, policy=policy)
        decision = guard.preflight()
        self.assertFalse(decision.ok)
        guard.record_safe_stop(decision)
        self.assertEqual(valid_cp.read_bytes(), before)
        self.assertEqual((root / "a9_resident_config.json").read_bytes(), config_before)
        status = json.loads((root / "a9_resident_status.json").read_text(encoding="utf-8"))
        self.assertEqual(status["storage_action"], decision.action)

    def test_default_mode_is_on_demand(self):
        root, policy = self.make_root()
        guard = StorageGuardPruner(root, policy=policy)
        self.assertEqual(guard.assert_run_mode(), "on_demand")
        with self.assertRaises(StorageBoundaryError):
            guard.assert_run_mode("continuous")
        policy["allow_continuous_dynamics"] = True
        self.assertEqual(guard.assert_run_mode("continuous"), "continuous")


if __name__ == "__main__":
    unittest.main(verbosity=2)
