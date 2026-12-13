"""Gen AI Router のジョブを、まとめて投げて結果を保存する小さなクライアント。

使い方（ライブラリ）:
    from genai import run_jobs
    run_jobs([{"name": "x", "task": "image.generate", "model": "...", "params": {...}, "out": "path.png"}])

- out がすでにあるジョブは飛ばす（作り直すときはファイルを消す）。
- 結果の JSON（seed など）は out と同じ場所に .json で残す。
- inputs の中の {"file": "path"} は、先にアセットとして登録して {"asset": id} に置き換える。
"""
import json
import os
import sys
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = os.environ.get("GENAI_BASE", "http://127.0.0.1:8100")
_asset_cache = {}

MIME = {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
        ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".flac": "audio/flac"}


def _req(method, path, body=None, ctype="application/json", timeout=120):
    data = None
    if body is not None:
        data = body if isinstance(body, (bytes, bytearray)) else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    return raw


def upload(path):
    path = os.path.abspath(path)
    st = os.stat(path)
    key = (path, st.st_mtime, st.st_size)
    if key in _asset_cache:
        return _asset_cache[key]
    ext = os.path.splitext(path)[1].lower()
    with open(path, "rb") as f:
        raw = _req("POST", "/api/v1/assets", f.read(), MIME.get(ext, "application/octet-stream"))
    aid = json.loads(raw)["id"]
    _asset_cache[key] = aid
    return aid


def _resolve_inputs(obj):
    if isinstance(obj, dict):
        if set(obj.keys()) >= {"file"}:
            out = {"asset": upload(obj["file"])}
            if "label" in obj:
                out["label"] = obj["label"]
            return out
        return {k: _resolve_inputs(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_resolve_inputs(v) for v in obj]
    return obj


def submit(task, model, params=None, inputs=None, priority=None):
    body = {"task": task, "model": model, "params": params or {}}
    if inputs:
        body["inputs"] = _resolve_inputs(inputs)
    if priority:
        body["priority"] = priority
    raw = _req("POST", "/api/v1/jobs", body)
    return json.loads(raw)["id"]


def get(job_id):
    return json.loads(_req("GET", f"/api/v1/jobs/{job_id}"))


def wait(job_id, poll=2.0, timeout=3600):
    t0 = time.time()
    while True:
        d = get(job_id)
        if d["status"] in ("succeeded", "failed", "cancelled"):
            return d
        if time.time() - t0 > timeout:
            raise TimeoutError(job_id)
        time.sleep(poll)


def download(asset_id, path):
    raw = _req("GET", f"/api/v1/assets/{asset_id}", timeout=300)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(raw)
    os.replace(tmp, path)


def run_one(job, retries=2, log=print):
    out = job["out"]
    if os.path.exists(out):
        return {"name": job.get("name"), "skipped": True}
    last = None
    for attempt in range(retries + 1):
        params = dict(job.get("params") or {})
        if attempt > 0 and "seed" in params and job.get("reseed_on_fail", True):
            params["seed"] = params["seed"] + 1000 * attempt
        try:
            jid = submit(job["task"], job["model"], params, job.get("inputs"), job.get("priority"))
            d = wait(jid)
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            log(f"[err] {job.get('name')}: {last}")
            time.sleep(3)
            continue
        if d["status"] == "succeeded" and d.get("outputs"):
            download(d["outputs"][0]["asset"], out)
            meta = {"name": job.get("name"), "job": jid, "task": job["task"], "model": job["model"],
                    "params": params, "result": d.get("result"),
                    "seed": (d.get("provenance") or {}).get("seed"), "timings": d.get("timings"),
                    "asset": d["outputs"][0]["asset"]}
            with open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=1)
            log(f"[ok] {job.get('name')} ({(d.get('timings') or {}).get('run_ms')} ms)")
            return meta
        last = d.get("error")
        log(f"[fail] {job.get('name')}: {last}")
        if "seed" not in params:
            pass
    return {"name": job.get("name"), "error": last}


def run_jobs(jobs, workers=4, log=print):
    todo = [j for j in jobs if not os.path.exists(j["out"])]
    log(f"jobs: {len(jobs)} total, {len(todo)} to run")
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for r in ex.map(lambda j: run_one(j, log=log), todo):
            results.append(r)
    errs = [r for r in results if r.get("error")]
    log(f"done: {len(results) - len(errs)} ok, {len(errs)} failed")
    for e in errs:
        log(f"  failed: {e['name']}: {e['error']}")
    return results


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    jobs = json.load(open(sys.argv[1], encoding="utf-8"))
    run_jobs(jobs, workers=int(sys.argv[2]) if len(sys.argv) > 2 else 4)
