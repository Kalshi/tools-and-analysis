import json
import sys
from pathlib import Path


def strip_outputs(nb: dict) -> dict:
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    nb["metadata"] = nb.get("metadata", {})
    return nb


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/strip_notebook_output.py <notebook.ipynb>")
        return 2

    path = Path(sys.argv[1])
    nb = json.loads(path.read_text(encoding="utf-8"))
    nb = strip_outputs(nb)
    path.write_text(json.dumps(nb, indent=1) + "\n", encoding="utf-8")
    print(f"Stripped outputs: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
