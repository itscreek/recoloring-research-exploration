import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


@dataclass(frozen=True)
class FTMRResult:
    ok: bool
    num_vertices: int
    num_edges: int
    CP: bool
    CV: bool
    NCE: bool
    accepted: bool


def check_edges(
    num_vertices: int,
    edges: Sequence[tuple[int, int]] | Sequence[list[int]],
    binary: str | Path = "./FTMR/build/tools/ftmr_check",
) -> FTMRResult:
    payload = {
        "num_vertices": num_vertices,
        "edges": [[int(u), int(v)] for u, v in edges],
    }

    proc = subprocess.run(
        [str(binary), "--json", json.dumps(payload, separators=(",", ":"))],
        text=True,
        capture_output=True,
        check=False,
    )

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"ftmr_check did not return JSON: exit={proc.returncode}, "
            f"stdout={proc.stdout!r}, stderr={proc.stderr!r}"
        ) from exc

    if not data.get("ok", False):
        raise RuntimeError(f"ftmr_check failed: {data}")

    conditions = data["conditions"]
    return FTMRResult(
        ok=True,
        num_vertices=int(data["num_vertices"]),
        num_edges=int(data["num_edges"]),
        CP=bool(conditions["CP"]),
        CV=bool(conditions["CV"]),
        NCE=bool(conditions["NCE"]),
        accepted=bool(data["accepted"]),
    )
