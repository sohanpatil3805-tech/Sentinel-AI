import shutil

from src.config import PROJECT_ROOT
from src.provenance import code_fingerprint


def test_fingerprint_is_stable_and_detects_any_code_change(tmp_path):
    root = tmp_path / "proj"
    shutil.copytree(PROJECT_ROOT / "src", root / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(PROJECT_ROOT / "run.py", root / "run.py")
    a, b = code_fingerprint(root), code_fingerprint(root)
    assert a == b and a["code_files"] > 10 and a["protocol_sha256"] is None
    (root / "src" / "metrics.py").write_text((root / "src" / "metrics.py").read_text() + "\n# edit\n")
    assert code_fingerprint(root)["code_sha256"] != a["code_sha256"]
    (root / "protocol").mkdir()
    (root / "protocol" / "protocol.json").write_text("{}")
    assert code_fingerprint(root)["protocol_sha256"] is not None
