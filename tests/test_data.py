"""数据层单元测试：二元特征、噪声过滤、上下文字段。"""
import csv
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import data as D


def test_bigram_vocab():
    texts = [{"text": "资料免费领", "label": "ad"}, {"text": "图书馆自习", "label": "normal"}]
    X, y, vocab, labels = D.build_text_matrix(texts)
    assert "资料" in vocab and "免费" in vocab
    assert X.shape == (2, len(vocab))


def test_noise_filter():
    inter = [
        {"user_id": "u0001", "item_id": "i0001", "is_noise": "0"},
        {"user_id": "u0001", "item_id": "i0002", "is_noise": "1"},
    ]
    R = D.build_matrix_clean(inter, 1, 2)
    assert R.sum() == 1


def test_context_fields():
    path = os.path.join(ROOT, "data", "context.csv")
    with open(path, encoding="utf-8") as f:
        row = next(csv.DictReader(f))
    assert "is_weekend" in row and "is_evening" in row
