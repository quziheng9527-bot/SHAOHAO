#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A9 resident storage boundary guard.

Purpose:
- make long-running A9 resident storage bounded by default;
- keep the latest valid checkpoints, recovery pointers, ledgers and experience data;
- archive cold traces/checkpoints only after lossless gzip + SHA-256 verification;
- enforce a total-capacity ceiling, not merely a file relocation;
- fail safe on low disk instead of continuing into ENOSPC and restart loops.

This module is a storage/operations guard only. It does not change V1, native
dynamics, perturbation mapping, identity, or checkpoint payload schema.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0"
CHECKPOINT_RE = re.compile(r"a9_resident_cp_(\d{10,})\.json$")
TRACE_RE = re.compile(r"segment_(\d{10,})")

DEFAULT_POLICY: Dict[str, Any] = {
    "version": VERSION,
    "default_run_mode": "on_demand",
    "allow_continuous_dynamics": False,
    "accepted_checkpoint_schemas": ["a9-full-resume-checkpoint-v1"],
    "capacity": {
        "min_free_bytes": 5 * 1024**3,
        "critical_free_bytes": 2 * 1024**3,
        "max_used_percent": 90,
        "max_managed_bytes": 10 * 1024**3,
        "max_archive_bytes": 3 * 1024**3,
    },
    "retention": {
        "keep_checkpoints": 200,
        "keep_traces": 50,
        "keep_archived_checkpoints": 100,
        "keep_archived_traces": 500,
        "hot_window_steps": 50000,
        "milestone_globs": ["*milestone*.json", "mdgeom_task_checkpoint_step*.json"],
        "archive_batch": 5,
    },
    "offload": {
        "enabled": False,
        "dir": "",
        "require_different_filesystem": True,
        "allow_same_device_for_testing": False,
        "verify_before_delete": True,
    },
    "layout": {
        "checkpoint_glob": "a9_resident_cp_*.json",
        "trace_glob": "a9_resident/traces/segment_*.jsonl",
        "archive_dir": "a9_resident/archive",
        "ledger_globs": [
            "a9_resident/*_ledger.jsonl",
            "a9_resident/experience*.jsonl",
            "a9_resident/task_experience*.jsonl",
            "a9_resident/verified_*.json",
        ],
    },
    "safe_stop": {
        "write_status": True,
        "status_file": "a9_resident_status.json",
        "restart_policy": "manual",
    },
}


class StorageBoundaryError(RuntimeError):
    """Raised when a requested run mode or storage action violates policy."""


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def load_policy(root: Path, config_path: Optional[Path] = None) -> Dict[str, Any]:
    path = Path(config_path) if config_path else Path(root) / "a9_storage_policy.json"
    override: Dict[str, Any] = {}
    if path.exists():
        override = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(override, dict):
            raise StorageBoundaryError(f"storage policy must be a JSON object: {path}")
    return _merge(DEFAULT_POLICY, override)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_gzip_plain(path: Path) -> str:
    h = hashlib.sha256()
    with gzip.open(Path(path), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def filesystem_id(path: Path) -> int:
    return os.stat(str(path)).st_dev


def _atomic_write_json(path: Path, obj: Any) -> bool:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)
        return True
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def _append_jsonl(path: Path, record: Dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _read_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                rows.append(obj)
        except Exception:
            continue
    return rows


def _size(paths: Iterable[Path]) -> int:
    total = 0
    for path in paths:
        try:
            if path.is_file():
                total += path.stat().st_size
        except OSError:
            continue
    return total


@dataclass
class Decision:
    ok: bool
    action: str
    reason: str = ""
    details: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {"ok": bool(self.ok), "action": self.action, "reason": self.reason, "details": self.details}


class StorageGuard:
    """Bounded retention/offload guard for one A9 resident root."""

    def __init__(self, root: Path, policy: Optional[Dict[str, Any]] = None,
                 config_path: Optional[Path] = None) -> None:
        self.root = Path(root).resolve()
        self.policy = policy or load_policy(self.root, config_path)
        self.config_path = Path(config_path) if config_path else self.root / "a9_storage_policy.json"

    # ---------- basic policy/path helpers ----------

    def resolve(self, value: str) -> Path:
        path = Path(value).expanduser()
        return path.resolve() if path.is_absolute() else (self.root / path).resolve()

    @property
    def archive_root(self) -> Path:
        return self.resolve(self.policy["layout"]["archive_dir"])

    @property
    def offload_root(self) -> Optional[Path]:
        value = str(self.policy["offload"].get("dir") or "").strip()
        return self.resolve(value) if value else None

    def assert_run_mode(self, requested: Optional[str] = None) -> str:
        mode = requested or str(self.policy.get("default_run_mode", "on_demand"))
        if mode not in ("on_demand", "continuous"):
            raise StorageBoundaryError(f"unknown run mode: {mode}")
        if mode == "continuous" and not self.policy.get("allow_continuous_dynamics", False):
            raise StorageBoundaryError("continuous dynamics is not allowed by storage policy")
        return mode

    def disk_usage(self) -> Dict[str, int]:
        usage = shutil.disk_usage(str(self.root))
        return {"total": usage.total, "used": usage.used, "free": usage.free}

    def preflight(self) -> Decision:
        usage = self.disk_usage()
        cap = self.policy["capacity"]
        free = int(usage["free"])
        used_percent = 100.0 * int(usage["used"]) / max(1, int(usage["total"]))
        if free <= int(cap["critical_free_bytes"]):
            return Decision(False, "SAFE_STOP_CRITICAL", "free space at or below critical reserve", usage)
        if free < int(cap["min_free_bytes"]):
            return Decision(False, "SAFE_STOP_RESERVE", "free space below configured reserve", usage)
        if used_percent > float(cap["max_used_percent"]):
            return Decision(False, "SAFE_STOP_USAGE", "disk usage above configured maximum", usage)
        return Decision(True, "OK", "storage preflight passed", usage)

    def record_safe_stop(self, decision: Decision) -> bool:
        cfg = self.policy["safe_stop"]
        if not cfg.get("write_status", True):
            return False
        status_path = self.resolve(str(cfg.get("status_file") or "a9_resident_status.json"))
        try:
            current = json.loads(status_path.read_text(encoding="utf-8-sig")) if status_path.exists() else {}
            if not isinstance(current, dict):
                current = {}
        except Exception:
            current = {}
        current.update({
            "running": False,
            "storage_state": "SAFE_STOPPED",
            "storage_reason": decision.reason or decision.action,
            "storage_action": decision.action,
            "storage_stopped_at": _now(),
            "storage_details": decision.details,
            "restart_policy": cfg.get("restart_policy", "manual"),
        })
        return _atomic_write_json(status_path, current)

    # ---------- inventory and validation ----------

    def _glob(self, pattern: str) -> List[Path]:
        return sorted(self.root.glob(pattern))

    def inventory(self) -> Dict[str, Any]:
        layout = self.policy["layout"]
        checkpoints = [p for p in self._glob(layout["checkpoint_glob"]) if p.is_file()]
        traces = [p for p in self._glob(layout["trace_glob"]) if p.is_file()]
        ledgers: List[Path] = []
        for pattern in layout.get("ledger_globs", []):
            ledgers.extend(p for p in self._glob(pattern) if p.is_file())
        archive_root = self.archive_root
        archives: List[Path] = []
        indexes: List[Path] = []
        if archive_root.exists():
            archives.extend(p for p in archive_root.rglob("*.gz") if p.is_file())
            indexes.extend(p for p in archive_root.rglob("*_index.jsonl") if p.is_file())
        return {
            "checkpoints": sorted(set(checkpoints)),
            "traces": sorted(set(traces)),
            "ledgers": sorted(set(ledgers)),
            "archives": sorted(set(archives)),
            "indexes": sorted(set(indexes)),
            "config": self.config_path if self.config_path.exists() else None,
            "status": self.resolve(str(self.policy["safe_stop"].get("status_file") or "a9_resident_status.json")),
        }

    def validate_checkpoint(self, path: Path) -> Tuple[bool, Dict[str, Any]]:
        path = Path(path)
        info: Dict[str, Any] = {"path": str(path)}
        try:
            size = path.stat().st_size
            info["bytes"] = size
            if size < 64:
                info["error"] = "checkpoint too small or incomplete"
                return False, info
            obj = json.loads(path.read_text(encoding="utf-8-sig"))
            schema = obj.get("schema")
            step = obj.get("step")
            info["schema"] = schema
            info["step"] = step
            if schema not in self.policy.get("accepted_checkpoint_schemas", []):
                info["error"] = "unaccepted checkpoint schema"
                return False, info
            if not isinstance(step, int) or step < 0:
                info["error"] = "missing or invalid step"
                return False, info
            return True, info
        except Exception as exc:
            info["error"] = f"{type(exc).__name__}: {exc}"
            return False, info

    @staticmethod
    def checkpoint_step(path: Path) -> Optional[int]:
        match = CHECKPOINT_RE.search(Path(path).name)
        return int(match.group(1)) if match else None

    @staticmethod
    def trace_step(path: Path) -> Optional[int]:
        match = TRACE_RE.search(Path(path).name)
        return int(match.group(1)) if match else None

    def _status_step(self) -> int:
        status_path = self.resolve(str(self.policy["safe_stop"].get("status_file") or "a9_resident_status.json"))
        try:
            obj = json.loads(status_path.read_text(encoding="utf-8-sig"))
            return int(obj.get("step", 0) or 0)
        except Exception:
            return 0

    def _configured_checkpoint(self) -> Optional[Path]:
        cfg = self.root / "a9_resident_config.json"
        try:
            obj = json.loads(cfg.read_text(encoding="utf-8-sig"))
            value = obj.get("start_checkpoint")
            return self.resolve(str(value)) if value else None
        except Exception:
            return None

    def protected_paths(self, current_step: int = 0, inv: Optional[Dict[str, Any]] = None) -> SetLike:
        inv = inv or self.inventory()
        protected: set = set()
        ret = self.policy["retention"]
        valid: List[Tuple[int, Path]] = []
        for path in inv["checkpoints"]:
            ok, _ = self.validate_checkpoint(path)
            step = self.checkpoint_step(path)
            if ok and step is not None:
                valid.append((step, path))
        keep_cp = max(0, int(ret["keep_checkpoints"]))
        if keep_cp:
            for _, path in sorted(valid)[-keep_cp:]:
                protected.add(path.resolve())
        for path in (self._configured_checkpoint(),):
            if path and path.exists():
                protected.add(path.resolve())
        status_cp = inv.get("status")
        if status_cp and status_cp.exists():
            try:
                obj = json.loads(status_cp.read_text(encoding="utf-8-sig"))
                value = obj.get("checkpoint")
                if value:
                    protected.add(self.resolve(str(value)))
            except Exception:
                pass
        for pattern in ret.get("milestone_globs", []):
            for path in self._glob(pattern):
                protected.add(path.resolve())
        for path in inv["ledgers"]:
            protected.add(path.resolve())
        for path in (inv.get("config"), inv.get("status"), self.config_path):
            if path and path.exists():
                protected.add(path.resolve())
        for name in ("a9_resident_config.json", "input_events.jsonl"):
            path = self.root / name
            if path.exists():
                protected.add(path.resolve())

        traces: List[Tuple[int, Path]] = []
        for path in inv["traces"]:
            step = self.trace_step(path)
            if step is not None:
                traces.append((step, path))
        keep_tr = max(0, int(ret["keep_traces"]))
        if keep_tr:
            for _, path in sorted(traces)[-keep_tr:]:
                protected.add(path.resolve())
        step_now = int(current_step or self._status_step())
        cutoff = step_now - int(ret.get("hot_window_steps", 0))
        for step, path in traces:
            if step >= cutoff > 0:
                protected.add(path.resolve())
        return protected


# Type alias kept loose for Python 3.8 compatibility.
SetLike = set


def _indexed_sources(index_path: Path) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for row in _read_jsonl(index_path):
        source = row.get("source")
        if source:
            out[str(source)] = row
    return out


class StorageGuardPruner(StorageGuard):
    """Archive/offload implementation separated for clarity."""

    def _archive_index(self, kind: str) -> Path:
        return self.archive_root / f"{kind}_index.jsonl"

    def _archive_file(self, src: Path, kind: str) -> Dict[str, Any]:
        src = Path(src)
        archive_dir = self.archive_root / kind
        archive_dir.mkdir(parents=True, exist_ok=True)
        raw_sha = sha256_file(src)
        raw_size = src.stat().st_size
        dst = archive_dir / (src.name + ".gz")
        existing_index = _indexed_sources(self._archive_index(kind)).get(str(src))
        if dst.exists():
            try:
                if sha256_gzip_plain(dst) == raw_sha:
                    return {"source": str(src), "archive": str(dst), "verified": True,
                            "already_archived": True, "source_bytes": raw_size}
            except Exception:
                pass
            dst = archive_dir / f"{src.name}.{int(time.time())}.gz"
        tmp = dst.with_name(dst.name + ".tmp")
        try:
            with src.open("rb") as fin, gzip.open(tmp, "wb", compresslevel=6) as fout:
                shutil.copyfileobj(fin, fout, length=1 << 20)
            if sha256_gzip_plain(tmp) != raw_sha:
                raise StorageBoundaryError(f"lossless verification failed for {src.name}")
            os.replace(tmp, dst)
        finally:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
        record = {
            "source": str(src),
            "name": src.name,
            "source_bytes": raw_size,
            "source_sha256": raw_sha,
            "archive": str(dst),
            "archive_bytes": dst.stat().st_size,
            "archive_sha256": sha256_file(dst),
            "lossless_verified": True,
            "original_preserved": False,
            "method": "gzip:6+sha256",
            "time": _now(),
        }
        if existing_index is None:
            _append_jsonl(self._archive_index(kind), record)
        return {**record, "verified": True, "already_archived": False}

    def _offload(self, paths: Sequence[Path], dry_run: bool) -> Dict[str, Any]:
        cfg = self.policy["offload"]
        result: Dict[str, Any] = {"offloaded": 0, "bytes": 0, "errors": []}
        if not paths:
            return result
        if not cfg.get("enabled"):
            result["errors"].append("offload disabled")
            return result
        dest_root = self.offload_root
        if not dest_root:
            result["errors"].append("offload.dir not configured")
            return result
        root_dev = filesystem_id(self.root)
        try:
            dest_dev = filesystem_id(dest_root if dest_root.exists() else dest_root.parent)
        except OSError as exc:
            result["errors"].append(f"offload dir unavailable: {exc}")
            return result
        if dest_dev == root_dev and cfg.get("require_different_filesystem", True) \
                and not cfg.get("allow_same_device_for_testing", False):
            result["errors"].append("offload dir is on the same filesystem")
            return result
        if not dry_run:
            dest_root.mkdir(parents=True, exist_ok=True)
        index = dest_root / "a9_offload_index.jsonl"
        for path in paths:
            path = Path(path)
            if not path.exists():
                continue
            dest = dest_root / path.name
            if dest.exists():
                try:
                    if sha256_file(dest) == sha256_file(path) and dest.stat().st_size == path.stat().st_size:
                        if not dry_run:
                            path.unlink(missing_ok=True)
                        result["offloaded"] += 1
                        result["bytes"] += path.stat().st_size if path.exists() else dest.stat().st_size
                        continue
                except OSError:
                    pass
                dest = dest_root / f"{path.name}.{int(time.time())}"
            size = path.stat().st_size
            if dry_run:
                result["offloaded"] += 1
                result["bytes"] += size
                continue
            tmp = dest.with_name(dest.name + ".tmp")
            try:
                shutil.copy2(path, tmp)
                if sha256_file(tmp) != sha256_file(path) or tmp.stat().st_size != size:
                    raise StorageBoundaryError(f"offload verification failed for {path.name}")
                os.replace(tmp, dest)
                _append_jsonl(index, {
                    "source": str(path), "destination": str(dest), "bytes": size,
                    "sha256": sha256_file(dest), "time": _now(),
                })
                path.unlink(missing_ok=True)
                result["offloaded"] += 1
                result["bytes"] += size
            except Exception as exc:
                result["errors"].append(f"{path.name}: {type(exc).__name__}: {exc}")
            finally:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass
        return result

    def _archive_over_cap(self, paths: Sequence[Path], keep: int, dry_run: bool) -> List[Path]:
        ordered = sorted(paths, key=lambda p: (p.stat().st_mtime if p.exists() else 0, p.name))
        return ordered[:max(0, len(ordered) - keep)]

    def prune(self, current_step: int = 0, apply: bool = False) -> Decision:
        dry_run = not apply

        def stop(action: str, reason: str, details: Dict[str, Any]) -> Decision:
            decision = Decision(False, action, reason, details)
            if apply:
                decision.details["status_written"] = self.record_safe_stop(decision)
            return decision

        pre = self.preflight()
        if not pre.ok:
            return stop("SAFE_STOP_PREFLIGHT", pre.reason, pre.details)

        inv = self.inventory()
        protected = self.protected_paths(current_step, inv)
        ret = self.policy["retention"]
        batch = max(1, int(ret.get("archive_batch", 5)))
        stats: Dict[str, Any] = {
            "dry_run": dry_run,
            "protected_files": len(protected),
            "archived": 0,
            "archive_bytes": 0,
            "deleted_sources": 0,
            "offloaded": 0,
            "offloaded_bytes": 0,
            "errors": [],
        }

        kind_map = (("checkpoints", inv["checkpoints"]), ("traces", inv["traces"]))
        for kind, candidates in kind_map:
            indexed = _indexed_sources(self._archive_index(kind))
            todo = [p for p in candidates
                    if p.resolve() not in protected and str(p) not in indexed]
            for path in todo[:batch]:
                if dry_run:
                    stats["archived"] += 1
                    stats["archive_bytes"] += path.stat().st_size if path.exists() else 0
                    continue
                try:
                    record = self._archive_file(path, kind)
                    if record.get("verified"):
                        path.unlink(missing_ok=True)
                        stats["archived"] += 1
                        stats["deleted_sources"] += 1
                        stats["archive_bytes"] += int(record.get("source_bytes", 0))
                except Exception as exc:
                    stats["errors"].append(f"{path.name}: {type(exc).__name__}: {exc}")

        inv2 = self.inventory()
        cp_archives = [p for p in inv2["archives"] if p.parent.name == "checkpoints"]
        tr_archives = [p for p in inv2["archives"] if p.parent.name == "traces"]
        to_offload = self._archive_over_cap(cp_archives, int(ret["keep_archived_checkpoints"]), dry_run)
        to_offload += self._archive_over_cap(tr_archives, int(ret["keep_archived_traces"]), dry_run)

        managed_bytes = _size(inv2["checkpoints"] + inv2["traces"] + inv2["archives"] + inv2["indexes"])
        cap = int(self.policy["capacity"]["max_managed_bytes"])
        archive_cap = int(self.policy["capacity"]["max_archive_bytes"])
        archive_bytes_now = _size(inv2["archives"] + inv2["indexes"])
        if archive_bytes_now > archive_cap:
            need = archive_bytes_now - archive_cap
            for path in sorted(inv2["archives"], key=lambda p: (p.stat().st_mtime, p.name)):
                if need <= 0:
                    break
                if path not in to_offload:
                    to_offload.append(path)
                need -= path.stat().st_size

        if managed_bytes > cap:
            need = managed_bytes - cap
            by_age = sorted(inv2["archives"], key=lambda p: (p.stat().st_mtime, p.name))
            for path in by_age:
                if need <= 0:
                    break
                if path not in to_offload:
                    to_offload.append(path)
                need -= path.stat().st_size

        off: Optional[Dict[str, Any]] = None
        if to_offload:
            off = self._offload(to_offload, dry_run)
            stats["offloaded"] = int(off["offloaded"])
            stats["offloaded_bytes"] = int(off["bytes"])
            stats["errors"].extend(off["errors"])

        inv3 = self.inventory()
        final_managed = _size(inv3["checkpoints"] + inv3["traces"] + inv3["archives"] + inv3["indexes"])
        archive_bytes = _size(inv3["archives"] + inv3["indexes"])
        final_usage = self.disk_usage()
        details = {
            **stats,
            "managed_bytes": final_managed,
            "managed_limit_bytes": cap,
            "archive_bytes": archive_bytes,
            "archive_limit_bytes": int(self.policy["capacity"]["max_archive_bytes"]),
            "disk": final_usage,
        }
        if off and off.get("errors") and (final_managed > cap or archive_bytes > int(self.policy["capacity"]["max_archive_bytes"])):
            return stop("SAFE_STOP_OFFLOAD_FAILED",
                        "capacity ceiling cannot be met; offload unavailable or failed", details)
        post = self.preflight()
        if not post.ok:
            return stop("SAFE_STOP_POST_PRUNE", post.reason, details)
        return Decision(True, "PRUNED", "storage bounded and retention policy applied", details)

    def recovery_report(self) -> Dict[str, Any]:
        inv = self.inventory()
        valid: List[Tuple[int, Path, Dict[str, Any]]] = []
        zero_or_invalid: List[Dict[str, Any]] = []
        for path in inv["checkpoints"]:
            ok, info = self.validate_checkpoint(path)
            if ok:
                valid.append((int(info["step"]), path, info))
            else:
                zero_or_invalid.append(info)
        valid.sort(key=lambda row: row[0])
        configured = self._configured_checkpoint()
        configured_info: Dict[str, Any] = {}
        if configured:
            ok, info = self.validate_checkpoint(configured)
            configured_info = {**info, "valid": ok}
        latest = valid[-1] if valid else None
        return {
            "latest_valid": {
                "step": latest[0], "path": str(latest[1]), "schema": latest[2].get("schema"),
            } if latest else None,
            "configured_start": configured_info,
            "configured_matches_latest": bool(latest and configured and configured.resolve() == latest[1].resolve()),
            "valid_checkpoints": len(valid),
            "invalid_checkpoints": zero_or_invalid,
            "note": "report only; this tool never rewrites start_checkpoint or checkpoint payloads",
        }


def _json_default(obj: Any) -> Any:
    if isinstance(obj, Path):
        return str(obj)
    raise TypeError(f"not JSON serializable: {type(obj).__name__}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="A9 bounded storage guard")
    sub = parser.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=".", help="A9 resident root")
    common.add_argument("--config", default="", help="optional policy JSON path")

    check = sub.add_parser("check", parents=[common])
    check.add_argument("--mode", default="", help="requested run mode: on_demand or continuous")
    check.set_defaults(fn="check")

    prune = sub.add_parser("prune", parents=[common])
    prune.add_argument("--apply", action="store_true", help="actually archive/offload; default is dry-run")
    prune.add_argument("--current-step", type=int, default=0)
    prune.set_defaults(fn="prune")

    recovery = sub.add_parser("recovery", parents=[common])
    recovery.set_defaults(fn="recovery")

    stop = sub.add_parser("safe-stop", parents=[common])
    stop.add_argument("--reason", default="operator_request")
    stop.set_defaults(fn="safe-stop")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    config_path = Path(args.config).resolve() if args.config else None
    guard = StorageGuardPruner(root, config_path=config_path)
    try:
        if args.fn == "check":
            guard.assert_run_mode(args.mode or None)
            result = {
                "version": VERSION,
                "root": str(root),
                "mode": args.mode or guard.policy.get("default_run_mode"),
                "preflight": guard.preflight().as_dict(),
                "recovery": guard.recovery_report(),
                "inventory": {k: len(v) if isinstance(v, list) else bool(v)
                              for k, v in guard.inventory().items()},
            }
        elif args.fn == "prune":
            decision = guard.prune(current_step=args.current_step, apply=args.apply)
            if args.apply and not decision.ok:
                decision.details["status_written"] = guard.record_safe_stop(decision)
            result = decision.as_dict()
        elif args.fn == "recovery":
            result = guard.recovery_report()
        else:
            decision = Decision(False, "SAFE_STOP", args.reason, {"manual": True})
            decision.details["status_written"] = guard.record_safe_stop(decision)
            result = decision.as_dict()
        print(json.dumps(result, ensure_ascii=False, indent=2, default=_json_default))
        return 0 if result.get("ok", True) else 2
    except StorageBoundaryError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 3


if __name__ == "__main__":
    sys.exit(main())
