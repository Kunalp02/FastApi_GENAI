# backend/utils/tool_loader.py
import importlib.util
import pkgutil
from pathlib import Path
from typing import List, Dict, Any, Callable

TOOL_ATTR = "__tool_name__"

def _load_module_from_path(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def load_tools(tools_dir: Path) -> List[Dict[str, Any]]:
    """
    Scans the tools directory and returns a list of tool descriptors:
      {"name": <str>, "func": <callable>, "description": <str>}
    """
    tools = []
    tools_dir = Path(tools_dir)
    if not tools_dir.exists():
        return tools
    for p in tools_dir.glob("*.py"):
        if p.name == "__init__.py":
            continue
        try:
            mod = _load_module_from_path(p)
            for attr in dir(mod):
                obj = getattr(mod, attr)
                if callable(obj) and getattr(obj, TOOL_ATTR, None):
                    name = getattr(obj, TOOL_ATTR)
                    desc = getattr(obj, "__doc__", "") or ""
                    tools.append({"name": name, "func": obj, "description": desc})
        except Exception:
            continue
    return tools

def tool(name: str):
    """
    Decorator to mark functions as tools. Usage:
    @tool("fetch_trade_data")
    def fetch_trade_data(...): ...
    """
    def deco(fn):
        setattr(fn, TOOL_ATTR, name)
        return fn
    return deco

def run_tool_by_name(tools_list, name: str, args: dict):
    for t in tools_list:
        if t["name"] == name:
            fn = t["func"]
            try:
                # if args is mapping, call with kwargs
                if args:
                    return fn(**args)
                return fn()
            except TypeError:
                # fallback: try passing raw string if needed
                if isinstance(args, dict) and len(args) == 1:
                    return fn(list(args.values())[0])
                raise
    raise ValueError(f"Tool {name} not found")
