"""Build a compact, aligned semantic index; never write secrets or query logs."""
import json, os, urllib.request, math, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MODEL="@cf/baai/bge-small-en-v1.5"
rows=json.loads((ROOT/"knowledge.json").read_text())
keys=[json.dumps([r["title"],r["body"]],ensure_ascii=False,separators=(",",":")) for r in rows]
path=ROOT/"embeddings.json"
old=json.loads(path.read_text()) if path.exists() else {}
cache=dict(zip(old.get("keys",[]),old.get("vectors",[]))) if old.get("model")==MODEL and old.get("pooling")=="cls" else {}
missing=list(dict.fromkeys(k for k in keys if k not in cache))
account=os.environ.get("CLOUDFLARE_ACCOUNT_ID")
token=os.environ.get("CLOUDFLARE_API_TOKEN")
if not account or not token: raise SystemExit("Missing Cloudflare embedding credentials")
for start in range(0,len(missing),24):
    batch=missing[start:start+24]
    texts=[("\n".join(json.loads(k)))[:1400] for k in batch]
    req=urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{MODEL}",data=json.dumps({"text":texts,"pooling":"cls"}).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=90) as response: data=json.load(response)
            vectors=data["result"]["data"]
            if not data.get("success") or len(vectors)!=len(batch): raise ValueError("Invalid embedding response")
            if any(len(v)!=384 or not all(math.isfinite(x) for x in v) or not any(v) for v in vectors): raise ValueError("Invalid vector")
            break
        except Exception:
            if attempt==2: raise SystemExit("Embedding service failed; original Worker remains available") from None
            time.sleep(3*(attempt+1))
    for k,v in zip(batch,vectors): cache[k]=[round(x,5) for x in v]
payload={"model":MODEL,"pooling":"cls","keys":keys,"vectors":[cache[k] for k in keys]}
tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(payload,ensure_ascii=False,separators=(",",":")));tmp.replace(path)
print(f"Validated {len(rows)} aligned 384-dimensional embeddings; {len(missing)} newly generated")
