import json
import subprocess
from pathlib import Path

import pytest


BINARY = Path("./FTMR/build/tools/ftmr_check")


pytestmark = pytest.mark.integration


def require_binary() -> None:
    if not BINARY.exists():
        pytest.skip(f"FTMR CLI is not built: {BINARY}")


def run_cli(*args: str, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    require_binary()
    return subprocess.run(
        [str(BINARY), *args],
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )


def parse_stdout(proc: subprocess.CompletedProcess[str]) -> dict:
    assert proc.stdout, proc.stderr
    return json.loads(proc.stdout)


def test_single_vertex_graph():
    proc = run_cli("--json", '{"num_vertices":1,"edges":[]}')
    data = parse_stdout(proc)

    assert proc.returncode == 0
    assert data["ok"] is True
    assert data["input_format"] == "directed-edge-list-json"
    assert data["num_vertices"] == 1
    assert data["num_edges"] == 0
    assert set(data["conditions"].keys()) == {"CP", "CV", "NCE"}
    assert data["accepted"] == (
        data["conditions"]["CP"] and data["conditions"]["CV"] and data["conditions"]["NCE"]
    )


def test_aliases_n_and_arcs():
    proc = run_cli("--json", '{"n":3,"arcs":[[0,1],[1,2]]}')
    data = parse_stdout(proc)

    assert proc.returncode == 0
    assert data["ok"] is True
    assert data["num_vertices"] == 3
    assert data["num_edges"] == 2


def test_json_file_input(tmp_path: Path):
    graph_file = tmp_path / "graph.json"
    graph_file.write_text('{"num_vertices":2,"edges":[[0,1]]}')

    proc = run_cli("--json-file", str(graph_file))
    data = parse_stdout(proc)

    assert proc.returncode == 0
    assert data["ok"] is True
    assert data["num_vertices"] == 2
    assert data["num_edges"] == 1


def test_stdin_input():
    proc = run_cli("--stdin", input_text='{"num_vertices":2,"edges":[[0,1]]}')
    data = parse_stdout(proc)

    assert proc.returncode == 0
    assert data["ok"] is True
    assert data["num_vertices"] == 2
    assert data["num_edges"] == 1


def test_invalid_endpoint_returns_json_error():
    proc = run_cli("--json", '{"num_vertices":2,"edges":[[0,2]]}')
    data = parse_stdout(proc)

    assert proc.returncode != 0
    assert data["ok"] is False
    assert data["error"]["code"] == "INVALID_JSON_GRAPH"
    assert "out of range" in data["error"]["message"]


def test_missing_edges_returns_json_error():
    proc = run_cli("--json", '{"num_vertices":2}')
    data = parse_stdout(proc)

    assert proc.returncode != 0
    assert data["ok"] is False
    assert data["error"]["code"] == "INVALID_JSON_GRAPH"
    assert "missing required field: edges" in data["error"]["message"]


def test_invalid_json_file_path_returns_json_error():
    proc = run_cli("--json-file", "does-not-exist.json")
    data = parse_stdout(proc)

    assert proc.returncode != 0
    assert data["ok"] is False
    assert data["error"]["code"] == "FILE_READ_ERROR"
