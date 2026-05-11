"""README install-section invariants for the post-upstream-verl change."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
README = REPO_ROOT / "README.md"


def test_readme_does_not_instruct_local_verl_install():
    body = README.read_text(encoding="utf-8")
    install_section_end = body.find("## Countdown task")
    assert install_section_end > 0, "Could not locate '## Countdown task' section"
    install_section = body[:install_section_end]
    assert "pip install -e ." not in install_section, (
        "README still instructs `pip install -e .` for verl; this fork no longer "
        "ships verl as a local package"
    )


def test_readme_pins_verl_by_name():
    """README mentions the verl pin that matches requirements.txt.

    Version-agnostic: reads the pin from requirements.txt so a future
    bump doesn't require editing this test.
    """
    import re
    body = README.read_text(encoding="utf-8")
    requirements = (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8")
    match = re.search(r"^verl==([\d.]+)\s*$", requirements, re.MULTILINE)
    assert match, "requirements.txt does not pin verl"
    version = match.group(1)
    assert f"verl=={version}" in body, (
        f"README does not show the verl=={version} pin from requirements.txt"
    )


def test_readme_python_version_at_least_3_10():
    body = README.read_text(encoding="utf-8")
    install_section_end = body.find("## Countdown task")
    install_section = body[:install_section_end]
    assert "python=3.9" not in install_section, (
        "README still creates a python=3.9 env; upstream verl 0.7.1 requires >=3.10"
    )
    assert "python=3.10" in install_section or "python>=3.10" in install_section, (
        "README install section does not specify python>=3.10"
    )


def test_readme_does_not_pin_obsolete_vllm():
    body = README.read_text(encoding="utf-8")
    install_section_end = body.find("## Countdown task")
    install_section = body[:install_section_end]
    assert "vllm==0.6.3" not in install_section, (
        "README still pins vllm==0.6.3; upstream verl 0.7.1 requires >=0.8.5"
    )
    assert "vllm==0.5" not in install_section
    assert "vllm==0.4" not in install_section
    assert "vllm==0.3" not in install_section


def test_readme_verl_pin_matches_requirements_txt():
    """R10.S2: README pin for verl is consistent with requirements.txt."""
    import re
    readme = README.read_text(encoding="utf-8")
    requirements = (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8")

    req_match = re.search(r"^verl==([\d.]+)\s*$", requirements, re.MULTILINE)
    assert req_match, "requirements.txt does not pin verl with `verl==X.Y.Z`"
    req_version = req_match.group(1)

    assert f"verl=={req_version}" in readme, (
        f"README does not mention `verl=={req_version}` (the version pinned in "
        f"requirements.txt); the two are out of sync"
    )
