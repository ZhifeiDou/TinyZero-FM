"""Pin invariants for the post-upstream-verl requirements.txt.

These tests guard against regressing the upper bounds that were lifted
when this repo switched from vendored verl 0.1 to upstream verl.
"""
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parents[2]
REQUIREMENTS = REPO_ROOT / "requirements.txt"


def _read_requirements() -> list[str]:
    return [
        line.strip()
        for line in REQUIREMENTS.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def _find(pkg: str) -> str | None:
    pattern = re.compile(rf"^{re.escape(pkg)}([<>=!~,\s\d.]*)?$")
    for line in _read_requirements():
        if pattern.match(line):
            return line
    return None


def test_verl_is_pinned_exactly():
    """verl must be pinned to a specific version, not a range.

    Version-agnostic so future bumps touch only the requirements.txt line.
    """
    import re
    line = _find("verl")
    assert line is not None, "requirements.txt does not declare a `verl` dependency"
    assert re.fullmatch(r"verl==\d+\.\d+\.\d+", line), (
        f"verl pin should be `verl==X.Y.Z` (exact), got: {line!r}"
    )


def test_vllm_lower_bound_at_least_0_8_5():
    line = _find("vllm")
    assert line is not None, "vllm missing from requirements.txt"
    assert "<=0.6.3" not in line, (
        f"vllm still carries the stale <=0.6.3 upper bound: {line!r}"
    )
    assert ">=0.8.5" in line, (
        f"vllm should require >=0.8.5 (upstream verl 0.7.1 minimum), got: {line!r}"
    )


def test_tensordict_lower_bound_at_least_0_8_0():
    line = _find("tensordict")
    assert line is not None, "tensordict missing from requirements.txt"
    assert "<0.6" not in line, (
        f"tensordict still carries the stale <0.6 upper bound: {line!r}"
    )
    assert ">=0.8.0" in line, (
        f"tensordict should require >=0.8.0 (upstream verl 0.7.1 minimum), got: {line!r}"
    )


def test_transformers_upper_bound_lifted():
    line = _find("transformers")
    assert line is not None, "transformers missing from requirements.txt"
    assert "<4.48" not in line, (
        f"transformers still carries the stale <4.48 upper bound: {line!r}"
    )


def test_verl_version_pin_lives_only_in_requirements_txt():
    """R9.S1: A future verl bump is a single-file change.

    The exact `verl==X.Y.Z` pin must appear in requirements.txt and
    nowhere else in code (the README mentions the version informationally
    but does not pin it via a `pip install verl==` command anymore).
    """
    line = _find("verl")
    assert line is not None
    import re
    match = re.match(r"verl==([\d.]+)", line)
    assert match, f"verl pin in requirements.txt is not of form verl==X.Y.Z: {line!r}"
    version = match.group(1)
    pin_string = f"verl=={version}"

    repo_root = REQUIREMENTS.parent
    offenders = []
    for path in repo_root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix in {".py", ".sh", ".toml", ".cfg", ".yaml", ".yml"}:
            if path.resolve() == REQUIREMENTS.resolve():
                continue
            # Skip synergyspec artifacts (they document the choice) and the
            # README (it informationally mentions the pin but doesn't pin via
            # a `pip install verl==` command anymore).
            if "synergyspec" in path.parts:
                continue
            if path.name == "README.md":
                continue
            try:
                if pin_string in path.read_text(encoding="utf-8", errors="ignore"):
                    offenders.append(path.relative_to(repo_root))
            except OSError:
                continue
    assert not offenders, (
        f"verl pin `{pin_string}` appears in files other than requirements.txt: "
        f"{offenders}. A future verl bump should require editing only requirements.txt."
    )
