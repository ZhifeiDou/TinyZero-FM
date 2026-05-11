"""Repo-layout invariants for the post-upstream-verl change.

After this change ships, the repo no longer vendors verl or its example/test
suites. These assertions catch accidental reintroduction.
"""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_vendored_verl_directory_gone():
    assert not (REPO_ROOT / "verl").exists(), (
        "verl/ directory still exists; upstream verl should be a pip dependency, not vendored"
    )


def test_setup_py_gone():
    assert not (REPO_ROOT / "setup.py").exists(), "setup.py should be deleted"


def test_pyproject_does_not_declare_verl_package():
    pyproject = (REPO_ROOT / "pyproject.toml").read_text()
    assert 'name = "verl"' not in pyproject, (
        "pyproject.toml still declares this repo as the `verl` package"
    )
    assert "verl/version/version" not in pyproject, (
        "pyproject.toml still points its dynamic version at verl/version/version"
    )


def test_vendored_upstream_examples_gone():
    examples = REPO_ROOT / "examples"
    for sub in ("split_placement", "ppo_trainer", "grpo_trainer", "sft", "ray", "generation"):
        assert not (examples / sub).exists(), (
            f"examples/{sub}/ still exists; should be deleted as vendored upstream example"
        )


def test_vendored_data_preprocess_scripts_gone():
    dp = REPO_ROOT / "examples" / "data_preprocess"
    for name in ("arth.py", "gsm8k.py", "full_hh_rlhf.py", "math_dataset.py"):
        assert not (dp / name).exists(), (
            f"examples/data_preprocess/{name} still exists; should be deleted"
        )


def test_tinyzero_data_preprocess_scripts_kept():
    dp = REPO_ROOT / "examples" / "data_preprocess"
    for name in ("countdown.py", "multiply.py", "hellaswag.py"):
        assert (dp / name).exists(), f"examples/data_preprocess/{name} is missing"


def test_vendored_tests_gone():
    tests = REPO_ROOT / "tests"
    for sub in ("e2e", "gpu_utility", "model", "ray", "rollout", "utility", "verl"):
        assert not (tests / sub).exists(), (
            f"tests/{sub}/ still exists; should be deleted as vendored upstream test suite"
        )
    for fname in ("__init__.py",):
        assert not (tests / fname).exists(), f"tests/{fname} still exists; should be deleted"
    for fname in ("check_license.py", "test_import.py"):
        assert not (tests / "sanity" / fname).exists(), (
            f"tests/sanity/{fname} still exists; was a vendored upstream test"
        )
