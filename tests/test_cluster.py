"""聚类模块单元测试：K-Means 收敛、轮廓系数边界与 k 选择。"""
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import cluster as CL


def test_kmeans_converges_and_shapes():
    # 构造两簇明显分离的数据, 保证 k=2 能被稳定识别
    a = np.random.default_rng(0).normal(loc=-5.0, scale=0.2, size=(20, 2))
    b = np.random.default_rng(1).normal(loc=5.0, scale=0.2, size=(20, 2))
    X = np.vstack([a, b])
    labels, C, inertia = CL.kmeans(X, 2, seed=42)
    assert labels.shape == (40,)
    assert C.shape == (2, 2)
    assert set(np.unique(labels)) <= {0, 1}
    # 簇内紧凑: 两个质心距离远大于簇内半径
    assert np.linalg.norm(C[0] - C[1]) > 5.0
    assert inertia >= 0.0


def test_kmeans_history_is_nonincreasing():
    a = np.random.default_rng(0).normal(loc=-5.0, scale=0.2, size=(20, 2))
    b = np.random.default_rng(1).normal(loc=5.0, scale=0.2, size=(20, 2))
    X = np.vstack([a, b])
    _, _, inertia, history = CL.kmeans_with_history(X, 2, seed=42)
    assert len(history) >= 1
    # K-Means 每轮 inertia 不应上升
    assert all(history[i + 1] <= history[i] + 1e-9 for i in range(len(history) - 1))
    assert abs(history[-1] - inertia) < 1e-9


def test_silhouette_bounds_and_single_cluster():
    X = np.random.default_rng(2).normal(size=(30, 2))
    labels, _, _ = CL.kmeans(X, 2, seed=42)
    s = CL.silhouette(X, labels)
    assert -1.0 <= s <= 1.0
    # 只有一个簇时轮廓系数无定义, 约定返回 0
    assert CL.silhouette(X, np.zeros(len(X), dtype=int)) == 0.0


def test_choose_k_returns_requested_candidates():
    X = np.random.default_rng(3).normal(size=(60, 2))
    ks = (2, 3, 4)
    rows = CL.choose_k(X, ks=ks, seed=42)
    assert [r[0] for r in rows] == list(ks)
    assert all(-1.0 <= r[1] <= 1.0 for r in rows)
    assert all(r[2] >= 0.0 for r in rows)
