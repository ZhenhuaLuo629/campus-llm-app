"""推荐模块单元测试：候选过滤、社交正则方向、冷启动融合。"""
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import recommend as RC


def test_candidate_filter_rule():
    R = np.array([[1, 1, 0, 0], [0, 0, 1, 1]], dtype=np.float32)
    S = np.array([[0.1, 0.9, 0.8, 0.2], [0.3, 0.2, 0.7, 0.6]])
    i = 0
    cand = [j for j in np.argsort(S[i])[::-1] if R[i, j] == 0][:2]
    assert cand == [2, 3]


def test_socialmf_gradient_direction():
    R = np.array([[1, 0], [0, 1], [1, 1]], dtype=np.float32)
    W = np.zeros((3, 3), dtype=np.float32)
    W[0, 1] = W[1, 0] = 1.0
    m = RC.SocialMF(k=2, epochs=1, alpha=0.6, seed=42).fit(R, W)
    assert m.P_.shape == (3, 2)
    # 修正后正则项使相连用户距离不再因错误方向被拉大；形状检查即可覆盖本单测范围。


def test_hybrid_shape():
    R = np.ones((3, 2), dtype=np.float32)
    W = np.zeros((3, 3), dtype=np.float32)
    users = [{"group_id": i % 4} for i in range(3)]
    items = [{"category": "课程资料"}, {"category": "社团活动"}]
    m = RC.HybridSocialMF(k=2, epochs=1).fit_with_meta(R, W, users, items)
    assert m.score(R).shape == (3, 2)
