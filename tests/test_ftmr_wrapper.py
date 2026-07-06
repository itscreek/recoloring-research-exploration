import json
import os
import stat
import subprocess
from pathlib import Path

import pytest

from tools.ftmr import FTMRResult, check_edges


def make_fake_ftmr_check(tmp_path: Path, body: str) -> Path:
    script = tmp_path / "fake_ftmr_check.py"
    script.write_text(body)
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return script


def test_check_edges_invokes_cli_and_returns_result(tmp_path: Path):
    calls_file = tmp_path / "calls.json"
    fake = make_fake_ftmr_check(
        tmp_path,
        f'''#!/usr/bin/env python3
import json
import sys
from pathlib import Path

assert sys.argv[1] == "--json"
payload = json.loads(sys.argv[2])
Path({str(calls_file)!r}).write_text(json.dumps(payload, separators=(",", ":")))
print(json.dumps({{
    "ok": True,
    "input_format": "directed-edge-list-json",
    "num_vertices": payload["num_vertices"],
    "num_edges": len(payload["edges"]),
    "conditions": {{"CP": True, "CV": False, "NCE": True}},
    "accepted": False,
}}))
''',
    )

    result = check_edges(3, [(0, 1), [1, 2]], binary=fake)

    assert result == FTMRResult(
        ok=True,
        num_vertices=3,
        num_edges=2,
        CP=True,
        CV=False,
        NCE=True,
        accepted=False,
    )
    assert json.loads(calls_file.read_text()) == {
        "num_vertices": 3,
        "edges": [[0, 1], [1, 2]],
    }


def test_check_edges_raises_when_cli_reports_error(tmp_path: Path):
    fake = make_fake_ftmr_check(
        tmp_path,
        '''#!/usr/bin/env python3
import json
print(json.dumps({
    "ok": False,
    "error": {"code": "INVALID_JSON_GRAPH", "message": "bad graph"},
}))
''',
    )

    with pytest.raises(RuntimeError, match="ftmr_check failed"):
        check_edges(2, [(0, 2)], binary=fake)


def test_check_edges_raises_when_cli_returns_non_json(tmp_path: Path):
    fake = make_fake_ftmr_check(
        tmp_path,
        '''#!/usr/bin/env python3
print("not json")
''',
    )

    with pytest.raises(RuntimeError, match="did not return JSON"):
        check_edges(1, [], binary=fake)


def test_check_edges_accepts_pathlike_binary(tmp_path: Path):
    fake = make_fake_ftmr_check(
        tmp_path,
        '''#!/usr/bin/env python3
import json
print(json.dumps({
    "ok": True,
    "num_vertices": 0,
    "num_edges": 0,
    "conditions": {"CP": True, "CV": True, "NCE": True},
    "accepted": True,
}))
''',
    )

    result = check_edges(0, [], binary=Path(fake))

    assert result.ok is True
    assert result.accepted is True
    assert result.CP is True
    assert result.CV is True
    assert result.NCE is True


def test_check_edges_propagates_missing_binary_as_file_not_found(tmp_path: Path):
    missing = tmp_path / "missing-ftmr-check"

    with pytest.raises(FileNotFoundError):
        check_edges(1, [], binary=missing)
