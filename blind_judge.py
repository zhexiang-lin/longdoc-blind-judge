#!/usr/bin/env python3
"""Multi-persona blind rubric evaluation with Grok 4.7 prefix caching."""
import argparse, json, os, statistics, urllib.request

API_URL = os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1") + "/responses"
MODEL = os.environ.get("XAI_MODEL", "grok-4.7")
PERSONAS = [
    ("structure_analyst", "Evaluate pacing, structural coherence, and logical consistency (1-10)."),
    ("domain_verifier", "Check technical/rule accuracy, edge cases, and internal contradictions (1-10)."),
    ("reader_retention", "Score clarity, hook strength, and information density (1-10)."),
]

def score_persona(doc_text: str, role_id: str, rubric: str, dry_run: bool = False) -> dict:
    key = os.environ.get("XAI_API_KEY", "")
    if dry_run or not key:
        return {"judge": role_id, "score": 8.5, "cached_prefix_chars": len(doc_text), "dry_run": True}
    payload = {
        "model": MODEL,
        "input": [{"role": "system", "content": f"SHARED_DOCUMENT:\n{doc_text}"}, {"role": "user", "content": f"{rubric}\nReturn JSON: {{\"score\": float, \"notes\": string}}"}],
        "reasoning": {"effort": "high"},
    }
    req = urllib.request.Request(API_URL, data=json.dumps(payload).encode(), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = json.loads(r.read().decode())
    texts = [p.get("text", "") for i in raw.get("output", []) for p in i.get("content", []) if p.get("type") in ("output_text", "text")]
    out = json.loads("\n".join(texts) or '{"score": 0.0, "notes": ""}')
    return {"judge": role_id, "score": float(out["score"]), "notes": out.get("notes", ""), "cached_tokens": raw.get("usage", {}).get("input_tokens_details", {}).get("cached_tokens", 0)}

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--file"); p.add_argument("--dry-run", action="store_true"); a = p.parse_args()
    doc = open(a.file, encoding="utf-8").read() if a.file else "Sample specification for multi-agent blind evaluation."
    reviews = [score_persona(doc, rid, rub, dry_run=a.dry_run) for rid, rub in PERSONAS]
    print(json.dumps({"mean_score": round(statistics.mean(r["score"] for r in reviews), 2), "reviews": reviews}, indent=2))
