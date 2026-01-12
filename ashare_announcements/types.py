from __future__ import annotations

import importlib.util
import os
import sysconfig

_stdlib_types_path = os.path.join(sysconfig.get_paths()["stdlib"], "types.py")
_spec = importlib.util.spec_from_file_location("_stdlib_types", _stdlib_types_path)
if _spec is None or _spec.loader is None:
    raise ImportError("无法加载标准库 types 模块")
_stdlib_types = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_stdlib_types)

for _k in dir(_stdlib_types):
    if _k.startswith("__") and _k not in {"__all__", "__doc__"}:
        continue
    globals()[_k] = getattr(_stdlib_types, _k)
