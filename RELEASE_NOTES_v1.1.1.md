# R151 v1.1.1 — Public Platform Repair

This is a repair release; v1.1.0 and its tag are retained.

- Added `A9_PUBLIC_PLATFORM_20261201.zip` with the packaged existing subsystem sources and
  explicit runnable/missing/restricted status.
- Added MCP wheel.
- Fixed `repro/cases/verify.py` path, spec hash, R150/v1.0.0 links and checksum manifests.
- R151 core unchanged: d7bea02090e9c6b3f284797f618da58d40f9d83c00a16bd2032254b620a01772.
- Clean tests: repro 10/10; R151 run/calc/save/restore; minimal core 200 steps; hetero CPU; MCP
  install/initialize/tools/list.
- Studio requires external Gradio; netstatus/coref/vision/Guanxiang are explicitly marked
  unavailable/restricted.
