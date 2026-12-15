import random

import pytest

import modules.Reborn as reborn


def test_checkarg_parsing():
    assert reborn.checkarg(["123"]) == 123
    assert reborn.checkarg(["abc"]) is None
    assert reborn.checkarg(["0" * 21]) is None
    assert reborn.checkarg(["1", "2"]) is None
    seed = reborn.checkarg([])
    assert isinstance(seed, int)
    assert 0 <= seed <= 100000


def test_random_all_is_deterministic_with_seed(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(reborn, "prob_list", [{"name": "测试国", "weight": "1"}])
    first = reborn.random_all(random.Random(42))
    second = reborn.random_all(random.Random(42))
    assert first == second


def test_random_all_can_succeed_and_fail(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(reborn, "prob_list", [{"name": "测试国", "weight": "1"}])
    results = [reborn.random_all(random.Random(seed)) for seed in range(50)]
    assert any("投胎成功" in result for result in results)
    assert any("投胎失败" in result for result in results)
