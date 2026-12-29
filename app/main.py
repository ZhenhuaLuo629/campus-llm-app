"""校园社群大模型推荐与审核平台后端（改造版）。

启动: python app/main.py  ->  http://127.0.0.1:8000
页面: 登录 / 发布 / 推荐流 / 审核反馈

改造点:
  1. 推荐候选过滤由 R[i,j] > 0 修正为 R[i,j] == 0（原实现与注释相反）。
  2. 启动时预计算打分矩阵, 请求阶段只做查表, 不再重复 score(R)。
  3. 增加单请求缓存、批量推荐接口和分阶段 P95 耗时统计。
  4. 审核结果保留结构化证据、重试与降级状态。
"""
import os
import sys
import time

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml"))
sys.path.insert(0, os.path.dirname(__file__))

import data as D  # noqa: E402
import llm_client  # noqa: E402
import recommend as RC  # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = D.load_all(os.path.join(BASE, "data"))
N_U, N_I = len(DATA["users"]), len(DATA["items"])
R = D.build_matrix_cleanup(DATA["inter"], N_U, N_I) if hasattr(D, "build_matrix_cleanup") \
    else D.build_matrix_clean(DATA["inter"], N_U, N_I)
W = np.zeros((N_U, N_U), dtype=np.float32)
for a, b, w in D.social_edges(DATA["social"], N_U):
    W[a, b] = W[b, a] = w

USER_SET = {u["user_id"] for u in DATA["users"]}
ITEM_BY_ID = {it["item_id"]: it for it in DATA["items"]}

app = FastAPI(title="Campus Rec & Moderation")
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "app", "static")), name="static")

ENGINE = {
    "rec": None,
    "score": None,
    "llm": llm_client.LLMClient(),
    "cache": {},
    "reason_cache": {},
    "audit": [],
    "perf": [],
}


def _p95(values):
    if not values:
        return 0.0
    a = np.asarray(values, dtype=float)
    return float(np.percentile(a, 95))


def _record_perf(parts):
    ENGINE["perf"].append(parts)
    if len(ENGINE["perf"]) > 2000:
        del ENGINE["perf"][:len(ENGINE["perf"]) - 2000]


@app.on_event("startup")
def _warm():
    """启动时一次性预计算 ItemKNN 打分矩阵。"""
    t0 = time.perf_counter()
    ENGINE["rec"] = RC.ItemKNN(topk=30).fit(R)
    ENGINE["score"] = ENGINE["rec"].score(R)
    ENGINE["warm_sec"] = round(time.perf_counter() - t0, 4)


@app.get("/", response_class=HTMLResponse)
def index():
    with open(os.path.join(BASE, "app", "static", "index.html"), encoding="utf-8") as f:
        return f.read()


@app.post("/api/login")
def login(body: dict):
    uid = body.get("user_id", "")
    if uid not in USER_SET:
        raise HTTPException(404, "user not found")
    return {"user_id": uid, "name": f"用户{uid[1:]}"}


@app.post("/api/publish")
def publish(body: dict):
    """发布内容: 先过审核, 通过后才进入推荐池。"""
    text = (body.get("text") or "").strip()
    if len(text) < 4:
        raise HTTPException(400, "text too short")
    res = ENGINE["llm"].moderate(text)
    ENGINE["audit"].append({"ts": round(time.time(), 3), "text": text, **res})
    return {"audit": res, "published": res["label"] == "normal"}


def _recommend_one(user_id, k):
    """单用户推荐, 返回 (结果, 阶段耗时毫秒)。"""
    t0 = time.perf_counter()
    ck = f"{user_id}:{k}"
    if ck in ENGINE["cache"]:
        return ENGINE["cache"][ck], {
            "cache_hit": True, "cache_ms": (time.perf_counter() - t0) * 1000,
            "score_ms": 0.0, "filter_ms": 0.0, "reason_ms": 0.0,
            "total_ms": (time.perf_counter() - t0) * 1000,
        }

    t1 = time.perf_counter()
    S = ENGINE["score"]
    score_ms = (time.perf_counter() - t1) * 1000

    t2 = time.perf_counter()
    i = int(user_id[1:]) - 1
    # 原实现写成 R[i,j] > 0, 把已交互内容当成候选；这里修正为未交互候选。
    cand = [j for j in np.argsort(S[i])[::-1] if R[i, j] == 0][:k]
    filter_ms = (time.perf_counter() - t2) * 1000

    t3 = time.perf_counter()
    out = []
    for j in cand:
        it = ITEM_BY_ID[f"i{j + 1:04d}"]
        rk = (user_id, it["item_id"])
        if rk in ENGINE["reason_cache"]:
            reason = ENGINE["reason_cache"][rk]
        else:
            basis = f"与你关注方向相近的《{it['category']}》内容"
            reason = {
                "text": ENGINE["llm"].explain(user_id, it["title"], basis),
                "basis": basis,
                "category": it["category"],
                "score": round(float(S[i, j]), 4),
                "verifiable": True,
            }
            ENGINE["reason_cache"][rk] = reason
        out.append({"item_id": it["item_id"], "title": it["title"],
                    "category": it["category"], "score": round(float(S[i, j]), 4),
                    "reason": reason})
    reason_ms = (time.perf_counter() - t3) * 1000
    ENGINE["cache"][ck] = out
    total_ms = (time.perf_counter() - t0) * 1000
    return out, {"cache_hit": False, "cache_ms": 0.0, "score_ms": score_ms,
                 "filter_ms": filter_ms, "reason_ms": reason_ms, "total_ms": total_ms}


@app.get("/api/recommend")
def recommend(user_id: str, k: int = 10):
    if user_id not in USER_SET:
        raise HTTPException(404, "user not found")
    out, parts = _recommend_one(user_id, k)
    _record_perf(parts)
    return JSONResponse(out)


@app.post("/api/recommend/batch")
def recommend_batch(body: dict):
    """批量推荐: 一次请求处理多个用户, 减少网络往返。"""
    user_ids = body.get("user_ids") or []
    k = int(body.get("k", 10))
    if not user_ids:
        raise HTTPException(400, "user_ids required")
    bad = [u for u in user_ids if u not in USER_SET]
    if bad:
        raise HTTPException(404, f"user not found: {bad[:3]}")
    t0 = time.perf_counter()
    results, parts_list = {}, []
    for uid in user_ids:
        out, parts = _recommend_one(uid, k)
        results[uid] = out
        parts_list.append(parts)
    total_ms = (time.perf_counter() - t0) * 1000
    _record_perf({"cache_hit": any(p["cache_hit"] for p in parts_list),
                  "cache_ms": sum(p["cache_ms"] for p in parts_list),
                  "score_ms": sum(p["score_ms"] for p in parts_list),
                  "filter_ms": sum(p["filter_ms"] for p in parts_list),
                  "reason_ms": sum(p["reason_ms"] for p in parts_list),
                  "total_ms": total_ms})
    return JSONResponse({"results": results, "n_users": len(user_ids), "k": k,
                         "total_ms": round(total_ms, 3)})


@app.get("/api/audit")
def audit(limit: int = 20):
    return ENGINE["audit"][-limit:]


@app.get("/api/stats")
def stats():
    p = ENGINE["perf"]
    return {
        "users": N_U, "items": N_I, "interactions": len(DATA["inter"]),
        "llm_backend": ENGINE["llm"].backend, "llm_model": ENGINE["llm"].model,
        "warm_sec": ENGINE.get("warm_sec"),
        "cache_size": len(ENGINE["cache"]),
        "n_requests": len(p),
        "p95_total_ms": round(_p95([x["total_ms"] for x in p]), 3),
        "p95_score_ms": round(_p95([x["score_ms"] for x in p]), 3),
        "p95_filter_ms": round(_p95([x["filter_ms"] for x in p]), 3),
        "p95_reason_ms": round(_p95([x["reason_ms"] for x in p]), 3),
    }


@app.get("/api/perf")
def perf():
    p = ENGINE["perf"]
    keys = ["cache_ms", "score_ms", "filter_ms", "reason_ms", "total_ms"]
    return {"n": len(p),
            "p95": {k: round(_p95([x[k] for x in p]), 3) for k in keys},
            "mean": {k: round(float(np.mean([x[k] for x in p])) if p else 0.0, 3)
                     for k in keys},
            "cache_hits": sum(1 for x in p if x["cache_hit"])}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
