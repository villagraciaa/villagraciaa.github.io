import index from "./embeddings.json";
const embeddingModel="@cf/baai/bge-small-en-v1.5";
const norm=v=>Math.sqrt(v.reduce((s,x)=>s+x*x,0));
export function hybridRank(corpus,lexical,queryVector,vectors){
  const qn=norm(queryVector);if(!qn||queryVector.length!==384||vectors.length!==corpus.length)return lexical;
  const semantic=corpus.map((r,i)=>{const v=vectors[i];const n=norm(v);return {i,similarity:n?v.reduce((s,x,j)=>s+x*queryVector[j],0)/(n*qn):0};}).sort((a,b)=>b.similarity-a.similarity).slice(0,15);
  const ranks=new Map(),key=r=>JSON.stringify([r.title,r.url,r.source,r.body]);
  const byKey=new Map(corpus.map((r,i)=>[key(r),i]));
  lexical.forEach((r,i)=>{const id=byKey.get(key(r));if(id!==undefined)ranks.set(id,1.35/(20+i+1));});
  semantic.forEach(({i,similarity},rank)=>{if(similarity>=0.35)ranks.set(i,(ranks.get(i)||0)+1/(20+rank+1));});
  return [...ranks].sort((a,b)=>b[1]-a[1]).slice(0,10).map(([i])=>corpus[i]);
}
export function hasIndex(corpus){return index.model===embeddingModel&&index.pooling==="cls"&&index.vectors.length===corpus.length&&index.keys.every((k,i)=>k===JSON.stringify([corpus[i].title,corpus[i].body]));}
export async function retrieveHybrid(corpus,lexical,question,history,env){
  if(!hasIndex(corpus)||/most cited|top cited|highest cited|h.index|citation count|how many publications/i.test(question))return lexical;
  try{const prior=history.filter(m=>m.role==="user").slice(-1).map(m=>m.content).join(" ");const text=("Represent this sentence for searching relevant passages: "+question+" "+prior).slice(0,1400);const result=await env.AI.run(embeddingModel,{text:[text],pooling:"cls"});const q=result?.data?.[0];if(!Array.isArray(q)||q.length!==384||!q.every(Number.isFinite))return lexical;return hybridRank(corpus,lexical,q,index.vectors);}catch(e){console.warn("Semantic retrieval unavailable; lexical fallback");return lexical;}
}
