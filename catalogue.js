"use strict";
for(const root of document.querySelectorAll("[data-catalogue]")){
 const items=[...root.querySelectorAll(".filter-item")],q=root.querySelector("[data-query]"),filters=[...root.querySelectorAll("[data-filter]")],count=root.querySelector("[data-count]"),sort=root.querySelector("[data-sort]"),parent=items[0]?.parentElement;
 function render(){const words=q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);let n=0;const ordered=[...items],title=x=>x.querySelector("h3").textContent;
 if(sort?.value==="recent")ordered.sort((a,b)=>(b.dataset.date||"").localeCompare(a.dataset.date||"")||title(a).localeCompare(title(b)));
 if(sort?.value==="featured")ordered.sort((a,b)=>(b.dataset.featured==="yes")-(a.dataset.featured==="yes"));
 if(sort?.value==="title")ordered.sort((a,b)=>title(a).localeCompare(title(b)));
 for(const el of ordered){const hay=el.textContent.toLowerCase();el.hidden=!words.every(w=>hay.includes(w))||!filters.every(f=>!f.value||el.dataset[f.dataset.filter]===f.value);if(!el.hidden)n++;parent?.appendChild(el)}
 count.textContent=n+" of "+items.length+" entries"+(n?"":" · No matches");
 }
 q.addEventListener("input",render);for(const f of filters)f.addEventListener("change",render);sort?.addEventListener("change",render);root.querySelector("[data-reset]").addEventListener("click",()=>{q.value="";for(const f of filters)f.value="";if(sort)sort.value="original";render();q.focus()});render();
}