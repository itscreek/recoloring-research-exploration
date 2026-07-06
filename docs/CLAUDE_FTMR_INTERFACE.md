# FTMR oracle interface for Claude Code

Use `ftmr_check` as the only finite-graph oracle for CP, CV, and NCE.

This document specifies the C++ CLI, the C++ testable library behind the CLI, and the Python wrapper used by research scripts.

## C++ CLI

The CLI is built inside the FTMR repository:

```bash
cmake -S FTMR -B FTMR/build
cmake --build FTMR/build
```

The binary path from the `experiment/` workspace root is:

```bash
./FTMR/build/tools/ftmr_check
```

### Inline JSON

```bash
./FTMR/build/tools/ftmr_check --json '{"num_vertices":3,"edges":[[0,1],[1,2]]}'
```

### File input

```bash
./FTMR/build/tools/ftmr_check --json-file graph.json
```

### Standard input

```bash
cat graph.json | ./FTMR/build/tools/ftmr_check --stdin
```

### Input format

The canonical input format is directed edge-list JSON:

```json
{
  "num_vertices": 3,
  "edges": [[0, 1], [1, 2]]
}
```

Aliases are accepted:

```json
{"n": 3, "arcs": [[0, 1], [1, 2]]}
```

Vertex IDs are zero-based integers in `[0, num_vertices)`.

### Output format

Success:

```json
{
  "ok": true,
  "input_format": "directed-edge-list-json",
  "num_vertices": 3,
  "num_edges": 2,
  "conditions": {
    "CP": true,
    "CV": true,
    "NCE": true
  },
  "accepted": true
}
```

Error:

```json
{
  "ok": false,
  "error": {
    "code": "INVALID_JSON_GRAPH",
    "message": "missing required field: edges"
  }
}
```

## Python wrapper

For Python research scripts, prefer the wrapper in:

```bash
tools/ftmr.py
```

The wrapper delegates to the same CLI binary:

```bash
./FTMR/build/tools/ftmr_check
```

Example:

```python
from tools.ftmr import check_edges

result = check_edges(
    num_vertices=3,
    edges=[(0, 1), (1, 2)],
)

print(result.CP, result.CV, result.NCE, result.accepted)
```

Returned fields:

```python
result.ok
result.num_vertices
result.num_edges
result.CP
result.CV
result.NCE
result.accepted
```

## Exhaustive Search
You can do exhaustive search on polytrees when the number of vertices is smaller than 13 using `FTMR/example/find_tractable_polytrees.sh`. This shell script checks whether digraphs satisfied the conditions (CP), (CV), (NCE) for all polytrees.

### Usage
```bash
./FTMR/example/find_tractable_polytrees.sh <num_vertices> [--save types] [--save-dir dir]
```

Options:

- save: Save graphs satisfied specified conditon. Output format is dot. P=(CP), V=(CV), N=(NCE), O=None of them matched.

- save-dir: Specify a directry to save graphs.

Example:
```
./FTMR/example/find_tractable_polytrees.sh 11 --save O --save-dir data/
```