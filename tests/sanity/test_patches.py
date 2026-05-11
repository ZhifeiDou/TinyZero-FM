"""patches/ directory invariants (spec R8)."""
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parents[2]
PATCHES = REPO_ROOT / "patches"


def test_no_obsolete_patches_remain():
    """R8.S2: Obsolete patches are removed.

    For this change, the only previously-present patch
    (`megatron_v4.patch`) was deleted because the megatron training
    backend is not used by TinyZero countdown training (FSDP backend).
    """
    if not PATCHES.exists():
        return  # vacuously satisfied
    obsolete = PATCHES / "megatron_v4.patch"
    assert not obsolete.exists(), (
        "patches/megatron_v4.patch reappeared; it was deleted because TinyZero "
        "countdown training does not use the megatron backend"
    )


def test_each_retained_patch_is_documented():
    """R8.S1: Each retained patch has a header comment with upstream target."""
    if not PATCHES.exists():
        return  # vacuously satisfied
    for patch_path in PATCHES.glob("*.patch"):
        head = patch_path.read_text(encoding="utf-8", errors="ignore")[:1000]
        # Header must reference an upstream version or issue/PR for traceability.
        assert re.search(r"(verl|upstream).*(v\d|#\d+|http)", head, re.IGNORECASE), (
            f"patches/{patch_path.name} is missing a header comment naming the "
            f"upstream version it targets and the issue/PR it tracks"
        )
