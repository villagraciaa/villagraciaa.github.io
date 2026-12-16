"""Refresh OpenAlex author records without overwriting curated Scopus evidence."""
import datetime as dt, json, os, re, unicodedata, urllib.parse, urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent.parent
author="A5056690282"
key=os.environ.get("OPENALEX_API_KEY","")
headers={"Accept":"application/json","User-Agent":"AcademicPortfolioSync/1.0"}
if key: headers["Authorization"]="Bearer "+key
def fetch(params):
    url="https://api.openalex.org/works?"+urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as r: return json.load(r)
    except Exception as exc: raise SystemExit("OpenAlex retrieval failed: "+type(exc).__name__+"; prior snapshot preserved") from None
params={"filter":"authorships.author.id:"+author,"per_page":200,"select":"id,doi,title,publication_date,cited_by_count,authorships"}
payload=fetch(params)
raw=payload["results"]; count=payload["meta"]["count"]
if len(raw)!=count or not 1<=count<=200: raise SystemExit("Incomplete or unexpected result set; prior snapshot preserved")
old=json.loads((root/"openalex-data.json").read_text())
if count < len(old["records"])*0.9: raise SystemExit("Unexpected record loss; manual review required")
sc=json.loads((root/"publications-data.json").read_text())
def norm(t): return "".join(c for c in unicodedata.normalize("NFKC",t or "").casefold() if c.isalnum())
def doi(t): return re.sub(r"^https?://(?:dx\\.)?doi\\.org/","",t or "",flags=re.I).strip().lower()
bydoi={doi(r["doi"]):r for r in sc if r.get("doi")}
bytitle={norm(r["title"]):r for r in sc}
rows=[]
for w in raw:
    authorships=w.get("authorships") or []
    identities=[(a.get("author") or {}).get("id") for a in authorships]
    if not any(isinstance(i,str) and i.rstrip("/").split("/")[-1]==author for i in identities):
        raise SystemExit("Unexpected author in work "+str(w.get("id","unknown")))
    names=[(a.get("author") or {}).get("display_name") or a.get("raw_author_name") for a in authorships]
    names=[n.strip() for n in names if isinstance(n,str) and n.strip()]
    d=doi(w.get("doi")); title=w["title"]; c=w["cited_by_count"]
    if not title or not re.fullmatch(r"https://openalex.org/W[0-9]+",w["id"]) or not isinstance(c,int) or c<0 or not w.get("publication_date"): raise SystemExit("Invalid work record")
    match=bydoi.get(d) or bytitle.get(norm(title))
    repo=d.startswith("10.6084/m9.figshare.") and bool(match)
    r={"openalex_id":w["id"],"title":title,"doi":d,"publication_date":w["publication_date"],"cited_by_count":c,"authors":names,"classification":"Repository version" if repo else "Scopus match" if match else "Additional record"}
    if match and not repo: r.update(scopus_title=match["title"],scopus_doi=match.get("doi",""),scopus_export_citations=match["citations"])
    rows.append(r)
if len({r["openalex_id"] for r in rows})!=len(rows): raise SystemExit("Duplicate work IDs")
rows.sort(key=lambda r:(r["publication_date"],r["openalex_id"]),reverse=True)
day=dt.datetime.now(dt.timezone.utc).date().isoformat()
snapshot={"retrieved_date":day,"author_id":author,"source":"OpenAlex API author-ID query","records":rows}
corpus=json.loads((root/"research-ai/knowledge.json").read_text())
corpus=[r for r in corpus if r["source"] not in ("OpenAlex snapshot","Public metrics")]
cs=sorted((r["cited_by_count"] for r in rows),reverse=True)
ss=sorted((r["citations"] for r in sc),reverse=True)
def metrics(v): return f"{len(v)} records, {sum(v)} citations, h-index {sum(n>=i for i,n in enumerate(v,1))}, calculated i10-index {sum(n>=10 for n in v)}"
corpus.append({"title":"Research metrics and citation counts","body":f"Scopus export: {metrics(ss)}; export date unspecified. OpenAlex snapshot: {metrics(cs)}; retrieved {day}. Do not combine databases.","url":"https://villagraciaa.github.io/impact.html","source":"Public metrics"})
for r in rows:
    corpus.append({"title":r["title"],"body":f'{r["publication_date"]}; {r["classification"]}; authors: {", ".join(r["authors"])}; {r["cited_by_count"]} OpenAlex citations; retrieved {day}.',"source":"OpenAlex snapshot","citations":r["cited_by_count"],"url":"https://doi.org/"+r["doi"] if r["doi"] else r["openalex_id"]})
# Preserve static catalogue snapshot; refreshed data goes to a separately labelled live snapshot.
for path,obj in [(root/"openalex-live.json",snapshot),(root/"research-ai/knowledge.json",corpus)]:
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
print("Validated author records:",len(rows),"OpenAlex citations:",sum(cs),"AI records:",len(corpus))
