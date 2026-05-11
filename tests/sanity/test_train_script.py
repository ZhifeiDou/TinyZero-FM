"""Invariants for scripts/train_tiny_zero.sh against upstream verl 0.7.1.

Each deprecated batch-size key is migrated to the upstream-recommended
`_per_gpu` suffix to silence deprecation warnings and stay forward-compatible.
"""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "train_tiny_zero.sh"


def test_script_exists():
    assert SCRIPT.exists(), "scripts/train_tiny_zero.sh missing"


def test_entrypoint_is_main_ppo():
    body = SCRIPT.read_text()
    assert "python3 -m verl.trainer.main_ppo" in body, (
        "train_tiny_zero.sh no longer invokes verl.trainer.main_ppo"
    )


def test_no_deprecated_actor_ppo_micro_batch_size():
    body = SCRIPT.read_text()
    assert "actor_rollout_ref.actor.ppo_micro_batch_size=" not in body, (
        "deprecated key actor_rollout_ref.actor.ppo_micro_batch_size still present; "
        "migrate to actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu"
    )
    assert "actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=" in body, (
        "migration target actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu missing"
    )


def test_no_deprecated_rollout_log_prob_micro_batch_size():
    body = SCRIPT.read_text()
    assert "actor_rollout_ref.rollout.log_prob_micro_batch_size=" not in body, (
        "deprecated key actor_rollout_ref.rollout.log_prob_micro_batch_size still present; "
        "migrate to log_prob_micro_batch_size_per_gpu"
    )
    assert "actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu=" in body


def test_no_deprecated_ref_log_prob_micro_batch_size():
    body = SCRIPT.read_text()
    assert "actor_rollout_ref.ref.log_prob_micro_batch_size=" not in body, (
        "deprecated key actor_rollout_ref.ref.log_prob_micro_batch_size still present; "
        "migrate to log_prob_micro_batch_size_per_gpu"
    )
    assert "actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu=" in body


def test_no_deprecated_critic_ppo_micro_batch_size():
    body = SCRIPT.read_text()
    assert "critic.ppo_micro_batch_size=" not in body, (
        "deprecated key critic.ppo_micro_batch_size still present; "
        "migrate to critic.ppo_micro_batch_size_per_gpu"
    )
    assert "critic.ppo_micro_batch_size_per_gpu=" in body
