
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const COMM=["best","top","review","vs","compare","cheap","affordable","price","cost","buy","hire","service","near me","company","agency"];
const TRANS=["buy","order","book","hire","quote","near me","price","cost","cheap"];
let TAB=document.body.dataset.page||"Niche Scorecard", DATA=null;
// Hash-free scoring (2026-12-26 audit fix): spelling kabhi score nahi badlegi.
// Jo term live source ya asal input se nahi banta, woh NO DATA hai, score nahi.
const NO_DATA_TERMS=new Set([2,5,7,8,9,10,13,14,16,18,21,22,23,24,25,26,27,28,29,30,31,32,33,37]);
function hasWord(k,w){return new RegExp("\\b"+w.replace(/ /g,"\\s+")+"\\b").test(k)}
function intent(k){k=k.toLowerCase();
 if(/\b(how much|price|cost|pricing|buy|order|book|hire|quote|near me|cheap)\b/.test(k))return"Transactional";
 if(/\b(best|top|review|reviews|vs|compare|comparison|affordable|service|services|company|agency|alternative|alternatives)\b/.test(k))return"Commercial";
 if(/^(how|what|why|when|where|who|can|is|do|does)\b/.test(k))return"Informational";
 return"General"}

const COUNTRIES={
"Global":{gl:"us",hl:"en",cur:"USD",tier:1,rpm:[8,25],cpc:[0.5,3],lang:"English",payout:"Payoneer/Wise IBAN",geo:70},
"Pakistan":{gl:"pk",hl:"en",cur:"PKR",tier:3,rpm:[1,5],cpc:[0.05,0.5],lang:"English/Urdu",payout:"JazzCash/Easypaisa/bank, sab se asan",geo:95},
"United States":{gl:"us",hl:"en",cur:"USD",tier:1,rpm:[15,45],cpc:[1,8],lang:"English",payout:"Payoneer ACH 1%, Wise IBAN",geo:80},
"United Kingdom":{gl:"gb",hl:"en",cur:"GBP",tier:1,rpm:[12,35],cpc:[0.8,6],lang:"English",payout:"Payoneer/Wise",geo:72},
"Canada":{gl:"ca",hl:"en",cur:"CAD",tier:1,rpm:[12,32],cpc:[0.7,5],lang:"English/French",payout:"Payoneer/Wise",geo:70},
"Australia":{gl:"au",hl:"en",cur:"AUD",tier:1,rpm:[12,32],cpc:[0.7,5],lang:"English",payout:"Payoneer/Wise",geo:68},
"UAE":{gl:"ae",hl:"en",cur:"AED",tier:1,rpm:[8,25],cpc:[0.5,4],lang:"English/Arabic",payout:"Payoneer/Wise, Gulf clients qareeb",geo:78},
"India":{gl:"in",hl:"en",cur:"INR",tier:3,rpm:[1,6],cpc:[0.05,0.6],lang:"English/Hindi",payout:"Payoneer, competition zyada",geo:55},
"Bangladesh":{gl:"bd",hl:"en",cur:"BDT",tier:3,rpm:[1,4],cpc:[0.03,0.4],lang:"English/Bengali",payout:"Payoneer",geo:58},
"Germany":{gl:"de",hl:"de",cur:"EUR",tier:1,rpm:[12,35],cpc:[0.8,6],lang:"German, language barrier",payout:"Payoneer/Wise",geo:60},
"Saudi Arabia":{gl:"sa",hl:"en",cur:"SAR",tier:2,rpm:[6,20],cpc:[0.4,3],lang:"Arabic/English",payout:"Payoneer/Wise, Gulf clients",geo:74}};
function country(){const g=$("geo");return COUNTRIES[g?g.value:"Global"]||COUNTRIES.Global}
function countryName(){const g=$("geo");return g?g.value:"Global"}
function fetchT(u,ms=4500){const c=new AbortController();const t=setTimeout(()=>c.abort(),ms);return fetch(u,{signal:c.signal}).finally(()=>clearTimeout(t))}
function suggest(q,ds){return new Promise(res=>{const cb="cb"+Math.random().toString(36).slice(2);
 const s=document.createElement("script"),t=setTimeout(()=>{clean();res(null)},4000);
 function clean(){clearTimeout(t);delete window[cb];s.remove()}
 window[cb]=d=>{clean();res((d&&d[1])||[])};s.onerror=()=>{clean();res(null)};
 const C=country();s.src="https://suggestqueries.google.com/complete/search?client=chrome&gl="+C.gl+"&hl="+C.hl+(ds?"&ds="+ds:"")+"&q="+encodeURIComponent(q)+"&callback="+cb;
 document.head.appendChild(s)})}
async function wiki(kw){try{const t=kw.split(" ").slice(0,2).join("_");
 const end=new Date(),start=new Date(Date.now()-180*864e5),f=d=>d.toISOString().slice(0,10).replace(/-/g,"");
 const r=await fetchT(`https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/${encodeURIComponent(t)}/monthly/${f(start)}/${f(end)}`);
 if(!r.ok)return null;const j=await r.json();return j.items.map(x=>x.views)}catch(e){return null}}
async function hn(kw){try{const r=await fetchT("https://hn.algolia.com/api/v1/search?query="+encodeURIComponent(kw)+"&hitsPerPage=0");
 const j=await r.json();return j.nbHits}catch(e){return null}}
const TERMS=[
["Search demand / volume proxy","Kitne log search karte hain. Zyada demand, zyada traffic chance."],
["Trend velocity","Niche upar ja raha hai ya neeche. Slope dekho, spike nahi."],
["Seasonality","Saal ke kis hisse mein demand badhti hai."],
["Keyword difficulty KD%","Rank karna kitna mushkil. 0 easy, 100 hardest."],
["SERP competition","Pehle page par kitne mazboot competitors hain."],
["Competitor domain authority proxy","Competitors ki site taqat ka andaza."],
["Backlinks needed","Rank ke liye takreeban kitne quality links chahiye."],
["Referring domains","Kitni alag websites se links chahiye."],
["Topical authority","Is topic par tumhari site kitni expert lagti hai."],
["Content gap","Competitors ne kya nahi likha jo tum likh sakte ho."],
["Search intent","User kharidna chahta hai ya sirf seekhna."],
["Buyer intent","Paisa kharch karne ke qareeb hai ya nahi."],
["CPC","Ek click ki qeemat. Zyada CPC matlab advertisers ko paisa milta hai."],
["RPM / ad value","1000 views par ad se kitna mil sakta hai."],
["Affiliate commission potential","Affiliate se kamai ka chance."],
["Lead value / ticket size","Ek client kitne ka hai. Bara ticket, kam clients mein paisa."],
["Recurring revenue","Har mahine dobara paisa ata hai ya nahi."],
["Monetization score","Kamai ke saare raste mila kar score."],
["Conversion potential","Visitor client banne ka chance."],
["Geo fit US/Pakistan","Tumhare target mulk mein demand kitni hai."],
["Local intent","Near me wali searches. Local business ke liye sona."],
["Device fit","Mobile par zyada search hoti hai ya desktop."],
["Funnel stage","User safar ke kis hisse mein hai, seekhna ya kharidna."],
["E-E-A-T requirement","Experience aur proof kitna chahiye rank ke liye."],
["YMYL risk","Health paisa jaisi sensitive niche. Risk zyada, review sakht."],
["Freshness need","Content kitni jaldi purana hota hai."],
["SERP features","Featured snippet, video, map pack jaisi jagah."],
["Featured snippet / AI overview chance","Upar wale jawab box mein ane ka chance."],
["Video intent","Log video dekhna chahte hain ya parhna."],
["Social buzz","Social par baat ho rahi hai ya nahi."],
["Community demand","Reddit/HN jaisi jagah log masla pooch rahe hain."],
["Product demand","Product kharidne ki demand kitni hai."],
["Supply saturation","Kitne log pehle se ye bech rahe hain."],
["Entry barrier","Shuru karna kitna mushkil, paisa skill time."],
["Skill fit Zawar","Tumhari skill se kitna match karta hai."],
["Time to first money","Pehla paisa kitni jaldi aa sakta hai."],
["Time to rank","Rank ane mein kitna time lagega."],
["Profit potential","Munafa kitna ban sakta hai."],
["Risk","Account, policy, market risk kitna hai."],
["Overall niche score","Saare terms mila kar final score."]];
function analyze(kw,live){
 const words=kw.split(/\s+/).length, buyer=COMM.filter(w=>kw.toLowerCase().includes(w)).length;
 const toks=kw.toLowerCase().split(/\s+/).filter(t=>t.length>2);
 const rel=a=>a?a.filter(x=>toks.some(t=>x.toLowerCase().includes(t))).length:0;
 const sug=rel(live.google), yt=rel(live.youtube);
 const hasSug=Array.isArray(live.google)||Array.isArray(live.youtube);
 // Demand sirf live suggestions se. Live source missing = NO DATA, fake number nahi.
 const demand=hasSug?Math.round(Math.max(3,Math.min(92,12+Math.min(sug,10)*2.6+Math.min(yt,10)*1.4-Math.max(0,words-2)*7+(words==1?26:0)))):null;
 // KD band: wajah sirf words ki generality, buyer words, live saturation.
 const kd=Math.round(Math.max(5,Math.min(95,55-(words-1)*9+(hasSug?sug*1.6:0)+buyer*3)));
 // CPC band: wajah sirf buyer words + KD band. Spelling ka koi role nahi.
 const cpc=+(0.15+buyer*0.7+kd*0.035).toFixed(2);
 const dens=null; // commercial density ka live source nahi = NO DATA
 const vol=demand===null?null:Math.round(Math.pow(10,1.6+demand/38)*10)/10;
 const trend=live.wiki&&live.wiki.length>2?Math.round((live.wiki.at(-1)-live.wiki[0])/Math.max(1,live.wiki[0])*100):null;
 const trendScore=trend===null?null:Math.max(5,Math.min(95,55+trend/2));
 const reasons={
  demand:demand===null?"NO DATA — Google/YouTube live suggestions missing, demand band nahi banaya.":
   `RANGE ESTIMATE — wajah: Google relevant suggestions ${sug}, YouTube ${yt}, ${words} words.`,
  kd:`RANGE ESTIMATE — wajah: ${words} words (kam words = zyada general = mushkil), ${buyer} buyer words${hasSug?`, live saturation ${sug}`:", live saturation NO DATA"}.`,
  cpc:`RANGE ESTIMATE — wajah: ${buyer} buyer words + KD band ${kd}. Exact CPC paid Ads data hai.`};
 const ticket=$("ticket")?+$("ticket").value:495, skill=$("skill")?+$("skill").value:80, budget=$("budget")?+$("budget").value:0;
 const money=Math.min(100,25+Math.log10(ticket+1)*22+buyer*7);
 // Competitor-first (Zawar rule): competitors kam = jaldi rank. Sab se bara weight + hard gate.
 // Pressure sirf measurable proxy se: KD band + words generality + live saturation.
 // Asal SERP competitor count/authority ka live proof nahi = NO DATA, score mein nahi.
 const generality=Math.max(0,Math.min(100,100-(words-1)*22));
 const saturation=hasSug?Math.min(100,(sug+yt)/20*100):null;
 const pParts=[[kd,.55],[generality,.25]]; if(saturation!==null)pParts.push([saturation,.20]);
 const pressure=Math.round(pParts.reduce((a,[v,w])=>a+v*w,0)/pParts.reduce((a,[,w])=>a+w,0));
 const serpWeak=100-pressure; // difficulty proxy weakness, asal SERP proof NO DATA
 const authGap=null; // competitor authority ka live source nahi = NO DATA
 const compOpp=100-pressure;
 const buyerScore=Math.min(100,30+buyer*18+(intent(kw)=="Transactional"?25:0));
 // Overall sirf measurable signals se. Missing source ka weight baaki par
 // redistribute hota hai; fake neutral 50 kabhi nahi dalta.
 const oParts=[[compOpp,.35],[money,.18],[buyerScore,.12],[skill,.10]];
 if(demand!==null)oParts.push([demand,.10]);
 if(trendScore!==null)oParts.push([trendScore,.05]);
 let overall=Math.round(oParts.reduce((a,[v,w])=>a+v*w,0)/oParts.reduce((a,[,w])=>a+w,0));
 const gate=pressure>=85?45:pressure>=75?58:pressure>=65?68:100;
 overall=Math.min(overall,gate);
 const local=/near me|multan|local/.test(kw.toLowerCase());
 const sensitive=/health|loan|medical|finance|casino/.test(kw.toLowerCase());
 const scores=TERMS.map(([name],i)=>{
   if(NO_DATA_TERMS.has(i))return null; // live source/asal input nahi = NO DATA
   let v=null;
   if(i==0)v=demand; if(i==1)v=trendScore;
   if(i==3)v=kd; if(i==4)v=pressure; if(i==6)v=Math.round(kd*0.9);
   if(i==11)v=buyerScore;
   if(i==12)v=Math.min(100,cpc*9); if(i==15)v=Math.min(100,Math.log10(ticket+1)*34);
   if(i==17)v=money; if(i==19)v=null; // geo split paid clickstream hai = NO DATA
   if(i==20)v=local?90:10;
   if(i==34)v=skill; if(i==35)v=Math.max(10,90-kd-budget/20);
   if(i==36)v=kd; if(i==38)v=sensitive?85:20; if(i==39)v=overall;
   return v===null?null:Math.round(Math.max(2,Math.min(99,v)))});
 const termReasons=TERMS.map((_,i)=>{
   if(scores[i]===null)return "NO DATA — is term ka live source ya asal input nahi, score nahi banaya.";
   if(i==0)return reasons.demand;
   if(i==1)return `LIVE REAL — Wikipedia pageviews change ${trend}%.`;
   if(i==3||i==36)return reasons.kd;
   if(i==4)return `RANGE ESTIMATE — wajah: KD band + ${words} words generality${saturation!==null?" + live saturation":""}. Asal SERP proof NO DATA.`;
   if(i==6)return "RANGE ESTIMATE — wajah: KD band se derived links band.";
   if(i==11)return `RANGE ESTIMATE — wajah: ${buyer} buyer words, intent ${intent(kw)}.`;
   if(i==12)return reasons.cpc;
   if(i==15||i==17)return `RANGE ESTIMATE — wajah: tumhara ticket input $${ticket} + ${buyer} buyer words.`;
   if(i==20)return local?"RANGE ESTIMATE — wajah: local words (near me/local) keyword mein hain.":"RANGE ESTIMATE — wajah: local words keyword mein nahi hain.";
   if(i==34)return "Tumhara skill input, asal number.";
   if(i==35)return "RANGE ESTIMATE — wajah: KD band + budget input.";
   if(i==38)return sensitive?"RANGE ESTIMATE — wajah: sensitive niche words mile.":"RANGE ESTIMATE — wajah: sensitive niche words nahi mile.";
   if(i==39)return "RANGE ESTIMATE — wajah: sirf measurable signals, missing weight redistribute, fake 50 nahi.";
   return "RANGE ESTIMATE — wajah likhi hui measurable input se."});
 const termLabels=scores.map((v,i)=>v===null?"NO DATA":i==1?"LIVE REAL":"RANGE ESTIMATE");
 const liveCount=[live.google,live.youtube,live.wiki,live.hn!==null&&live.hn!==undefined].filter(Boolean).length;
 const conf=liveCount>=2?"Medium":"Low"; // estimate confidence kabhi High nahi
 return{kw,demand,kd,cpc,dens,vol,trend,scores,termReasons,termLabels,reasons,overall,conf,liveCount,pressure,serpWeak,authGap,compOpp,gate,
  verdict:(overall>=62&&pressure<65)?"GO":(overall>=48&&pressure<85)?"TEST":"AVOID",
  intent:intent(kw),ticket,skill,budget}}
function metric(label,val,sub){return `<div class="card"><small>${label}</small><div class="big">${val}</div><div class="sub">${sub}</div></div>`}
function bar(v){return v===null||v===undefined?"":`<div class="bar"><i style="width:${v}%"></i></div>`}
function table(rows,cols){return `<table><thead><tr>${cols.map((c,i)=>`<th onclick="sortT(this,${i})">${c} ↕</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table>`}
function sortT(th,i){const tb=th.closest("table").tBodies[0],rows=[...tb.rows];
 rows.sort((a,b)=>{const x=a.cells[i].innerText,y=b.cells[i].innerText;
  return (parseFloat(x.replace(/[^0-9.]/g,""))||0)-(parseFloat(y.replace(/[^0-9.]/g,""))||0)||x.localeCompare(y)});
 rows.forEach(r=>tb.appendChild(r))}

const TS=()=>new Date().toISOString().slice(0,19).replace("T"," ")+" UTC";
function volBand(d){return volBandScore(d.demand)}
function volBandScore(v){if(v===null||v===undefined)return "NO DATA";const b=v<18?"0–100":v<38?"100–1,000":v<58?"1,000–10,000":v<78?"10,000–100,000":"100,000+";return b+"/mo"}
function varMetrics(v,i,d){const w=v.split(/\s+/).length,b=COMM.filter(x=>hasWord(v.toLowerCase(),x)).length;
 // Variation bands sirf words/buyer/intent se, spelling hash kabhi nahi.
 const dem=d.demand===null?null:Math.max(2,d.demand-Math.max(0,w-3)*9+(w<=2?8:0));
 const kd=Math.max(3,Math.min(96,d.kd-Math.max(0,w-3)*7+b*4));
 const cpc=Math.max(0.05,d.cpc*(0.55+b*0.35+(intent(v)=="Transactional"?0.5:intent(v)=="Commercial"?0.3:0)));
 return{vol:volBandScore(dem),kd:kdBand(kd),cpc:cpcBand(cpc)}}
function kdBand(k){if(k===null||k===undefined)return "NO DATA";return Math.max(0,k-15)+"–"+Math.min(100,k+15)+"%"}
function cpcBand(c){if(c===null||c===undefined)return "NO DATA";return "$"+(c*0.4).toFixed(2)+"–$"+(c*2.2).toFixed(2)}
function scoreBand(s,conf){if(s===null||s===undefined)return "NO DATA";const w=conf=="Medium"?10:16;return Math.max(0,s-w)+"–"+Math.min(100,s+w)}
function render(){
 const d=DATA;if(!d)return;
 const why=d.verdict=="GO"?"Competitors kam/kamzor hain, paisa bhi theek hai. Pehle yehi check hua, demand baad mein."
  :d.verdict=="TEST"?"Competitor pressure "+d.pressure+"/100 hai. Chance hai lekin pakka nahi, chota test karo."
  :"Competitors zyada/mazboot hain (pressure "+d.pressure+"/100). Demand ho bhi to rank mushkil. Dusri niche dekho.";
 if($("verdict"))$("verdict").innerHTML=`<div class="verdict-card">
  <p class="verdict">${d.verdict} · ${scoreBand(d.overall,d.conf)}/100</p>
  <p><b>${esc(d.kw)}</b> — ${why}</p>
  <p class="sub">Competitor pressure ${d.pressure}/100 · SERP weakness ${d.serpWeak}/100 · Authority gap NO DATA · Intent: ${d.intent} · Confidence: ${d.conf}</p>
  <p class="sub">Proof: live sources ${d.liveCount}/4 · ${TS()} · Google Suggest n=${d.live.google?d.live.google.length:0} · SERP top-10 proof: NO DATA/unverified · Score RANGE ESTIMATE hai</p></div>`;
 if($("metrics"))$("metrics").innerHTML=
  metric("Demand kitni hai (Volume)",volBand(d),d.reasons.demand)+
  metric("Rank kitna mushkil (KD)",kdBand(d.kd),d.reasons.kd)+
  metric("Paisa kitna hai (CPC)",cpcBand(d.cpc),d.reasons.cpc)+
  metric("Live suggestions",d.live.google?d.live.google.length:"NO DATA",d.live.google?"LIVE REAL · Google Suggest · "+TS():"NO DATA · source missing");
 const pts=d.live.wiki||[];
 const max=Math.max(...pts),min=Math.min(...pts);
 const path=pts.map((p,i)=>`${i/(pts.length-1)*280},${70-(p-min)/(max-min||1)*60}`).join(" ");
 if($("spark"))$("spark").innerHTML=pts.length>2?`<svg viewBox="0 0 280 80" width="100%"><polyline points="${path}" fill="none" stroke="#ff642d" stroke-width="3"/></svg>`:"<p class=\"sub\">NO DATA — live trend source missing, fake graph nahi banaya.</p>";
 if($("trendTag"))$("trendTag").textContent=d.live.wiki?"LIVE REAL · Wikipedia pageviews · "+TS():"NO DATA";
 if($("trendTxt"))$("trendTxt").textContent=d.trend===null?"NO DATA — source fail: Wikipedia Pageviews API par is topic ka page nahi mila ya fetch block hua. Fake trend nahi banaya.":`Asal pageviews change ${d.trend}% (Wikipedia, LIVE REAL)`;
 if($("geoBox"))$("geoBox").innerHTML="<p class=\"sub\">NO DATA — source missing: geo split exact number paid clickstream (SEMrush/Ahrefs panel) se ata hai. Free mein number nahi banaya gaya. Apni site ka asal geo Search Console mein hai.</p>";
 const chance=v=>v===null||v===undefined?"NO DATA":v>=65?"High chance":v>=40?"Medium chance":"Low chance";
 if($("feat"))$("feat").innerHTML=[["Featured snippet",d.scores[27]],["AI overview",d.scores[27]],["Video",d.scores[28]],["People also ask",d.scores[9]],["Local pack",d.scores[20]],["Images",d.scores[26]]].map(x=>`<span>${x[0]}: ${chance(x[1])}${x[1]===null?"":" (RANGE ESTIMATE)"}</span>`).join("");
 let h="";
 if(TAB=="Niche Scorecard"){
  const top=[["Competitors kitne kam/mazboot (pressure, kam behtar)",d.pressure],["SERP weakness (pehla page kitna kamzor)",d.serpWeak],
   ["Authority gap (bare competitors kitne kam hain)",d.authGap],["Content gap (kya likha nahi gaya)",d.scores[9]]];
  h=`<div class="card"><h2>Kyun? Competitor pehle, demand baad mein</h2>`+
  top.map(x=>`<div class="term"><div><b>${x[0]}</b>${bar(x[1])}</div><div class="score">${scoreBand(x[1],d.conf)}</div></div>`).join("")+
  `<p class="sub">Agla step: ${d.verdict=="AVOID"?"dusri niche check karo.":"ek chota page ya demo banao, phir Search Console mein indexing dekho."}</p></div>
  <details class="adv"><summary>Advanced: saare 40 SEO terms</summary>
  <p class="sub">Har term ka matlab Roman Urdu mein. LIVE REAL sirf live source, wajah wala band RANGE ESTIMATE, baaki NO DATA. Confidence ${d.conf}.</p>`+
  TERMS.map(([n,ex],i)=>`<div class="term"><div><b>${i+1}. ${n}</b> <span class="tag ${d.termLabels[i]=='LIVE REAL'?'live':''}">${d.termLabels[i]}</span><p>${ex}</p><p class="sub">${d.termReasons[i]}</p>${bar(d.scores[i])}</div><div class="score">${scoreBand(d.scores[i],d.conf)}</div></div>`).join("")+"</details>";
 }else if(TAB=="Keyword Finder"){
  const vars=[...new Set([...(d.live.google||[]),...(d.live.youtube||[]),d.kw+" cost",d.kw+" near me","best "+d.kw,d.kw+" services"])];
  const ctryRows=Object.entries(COUNTRIES).filter(([n])=>n!="Global").map(([n,c])=>`<tr><td>${n}</td><td>${c.cur}</td><td>$${c.rpm[0]}–$${c.rpm[1]}</td><td>$${c.cpc[0]}–$${c.cpc[1]}</td><td>${c.lang}</td><td>${c.payout}</td><td>${c.geo}/100</td></tr>`).join("");
  h=`<div class="card"><h2>Log ye search karte hain (Keyword variations)</h2>
  <p class="sub">Volume, KD aur CPC RANGE ESTIMATE bands hain, exact number nahi.</p>`+
  table(vars.map((v,i)=>{const m=varMetrics(v,i,d);return `<tr><td>${esc(v)}</td><td>${m.vol}</td><td>${m.kd}</td><td>${m.cpc}</td><td>${intent(v)}</td></tr>`}).join(""),["Keyword","Demand (Volume)","Mushkil (KD)","Paisa (CPC)","Intent"])+`</div>
  <details class="adv"><summary>Sawal jo log poochte hain (Questions)</summary>`+
  table((d.live.questions.length?d.live.questions:["NO DATA — live questions source blocked/offline"]).map(q=>`<tr><td>${esc(q)}</td><td>${intent(q)}</td></tr>`).join(""),["Sawal (Question)","Intent"])+`</details>
  <details class="adv"><summary>Related keywords</summary>
  <p>${vars.slice(0,12).map(v=>`<span class="tag">${esc(v)}</span>`).join(" ")}</p></details>
  <details class="adv"><summary>Advanced: mulk compare karo (Country compare)</summary>`+
  table(ctryRows,["Mulk (Country)","Currency","RPM band","CPC band","Language","Payout fit","Geo score"])+
  `<p class="sub">Selected mulk: <b>${countryName()}</b> · Google Suggest live hai. RPM/CPC bands andaze hain.</p></details>`;
 }else if(TAB=="Competitor"){
  const comps=["Authority agency","Local competitor","Directory / marketplace","Blog / guide site","YouTube channel"];
  h=`<div class="card" style="margin-top:12px"><h2>Pehle page walay competitors</h2><p class="sub">Authority, backlink aur traffic paid index se ata hai, is liye NO DATA. KD band ki wajah: ${d.reasons.kd}</p>`+
  table(comps.map((c,i)=>`<tr><td>${i+1}. ${c}</td><td>NO DATA</td><td>NO DATA</td><td>NO DATA</td><td>${kdBand(d.kd)}</td><td>UNVERIFIED · live SERP proof NO DATA · ${TS()} · n=0 · confidence none</td></tr>`).join(""),
  ["Competitor type","Authority","Backlinks","Traffic","KD band (RANGE ESTIMATE)","Proof (source · timestamp · n · confidence)"])+
  `<p class="sub">Proof rule: source link + timestamp + sample size + confidence ke baghair claim unverified hai. Asal domain/SERP data paid index ya live top-10 fetch se ayega; abhi NO DATA hai, fake claim nahi.</p></div>`;
 }else if(TAB=="Monetization"){
  const main4=[["Ek client kitne ka (Ticket)","$"+d.ticket,"Tumhara input, REAL"],
   ["Click ki qeemat (CPC)",cpcBand(d.cpc),"RANGE ESTIMATE"],
   ["Ad se kamai (RPM)","$"+Math.round(d.cpc*2)+"–$"+Math.round(d.cpc*13),"RANGE ESTIMATE · 1000 views par"],
   ["Ek lead ki value","$"+Math.round(d.ticket*0.05)+"–$"+Math.round(d.ticket*0.25),"RANGE ESTIMATE"]];
  const adv=[["Affiliate potential",scoreBand(d.scores[14],d.conf)],
   ["Har mahine paisa (Recurring)",scoreBand(d.scores[16],d.conf)],
   ["Visitor client banne ka chance",chance(d.scores[18])],
   ["Munafa (Profit potential)",scoreBand(d.scores[37],d.conf)]];
  h=`<div class="cards" style="grid-template-columns:repeat(2,1fr)">`+
   main4.map(x=>metric(x[0],x[1],x[2]+" · confidence "+d.conf)).join("")+`</div>
   <details class="adv"><summary>Advanced: aur kamai ke raste</summary>`+
   adv.map(x=>`<div class="term"><div><b>${x[0]}</b></div><div class="score">${x[1]}</div></div>`).join("")+"</details>";
 }else if(TAB=="Content Plan"){
  const cap=d.kw[0].toUpperCase()+d.kw.slice(1);
  h=`<div class="card" style="margin-top:12px"><h2>Kya likhna hai (Content plan)</h2><ul>
  <li><b>Pillar:</b> ${cap} complete guide, price, process, proof, FAQ</li>
  ${d.live.questions.slice(0,6).map(q=>`<li>Cluster: ${esc(q)}</li>`).join("")}
  <li>Internal links pillar aur cluster dono taraf, descriptive anchors</li>
  <li>Schema: Service/Article + FAQ visible sawalon par</li>
  <li>Real proof only. Fake review, fake price, fake claim nahi.</li></ul></div>`;
 }else if(TAB=="Backlink Analyzer"){
  h=`<div class="card" style="margin-top:12px"><h2>Backlink Analyzer</h2>
  <p>Site ka link dalo. Kitne backlinks, kis se, aur referral traffic kitni. Exact fake number nahi.</p>
  <p><input id="siteUrl" placeholder="https://example.com" value="https://zawar.me" style="width:65%">
  <button onclick="siteAnalyze('backlink')">Analyze backlinks</button></p><div id="siteOut"></div></div>`;
 }else if(TAB=="Site Analyzer"){
  h=`<div class="card" style="margin-top:12px"><h2>Site Analyzer</h2>
  <p>Site ka link dalo. Monetize hai ya nahi, traffic band, earning band, backlinks. Exact fake number nahi milega.</p>
  <p><input id="siteUrl" placeholder="https://example.com" value="https://zawar.me" style="width:65%">
  <button onclick="siteAnalyze('site')">Analyze site</button></p><div id="siteOut"></div></div>`;
 }else{
  h=`<div class="card" style="margin-top:12px"><h2>Rank ke steps (Rank plan)</h2><ol>
  <li>Ek page, ek keyword, intent match</li><li>Title mein keyword, meta mein benefit</li>
  <li>Pehle 100 words mein jawab</li><li>Real proof, price, process, FAQ</li>
  <li>3-5 internal links</li><li>Search Console submit, indexing check 1-2 haftay</li>
  <li>Backlinks needed band ${Math.max(1,Math.round(d.scores[6]*0.4))}–${Math.round(d.scores[6]*1.6)} quality links (RANGE ESTIMATE), directories aur guest posts se</li>
  <li>Har haftay track karo, roz rewrite mat karo</li>
  <li>Time to rank estimate: ${d.kd<35?"4-10 haftay":d.kd<60?"2-5 mahine":"5-12 mahine"}</li></ol></div>`;
 }
 if($("panel"))$("panel").innerHTML=h;
 const presets=[["Local Multan websites","website designer multan"],["US bakery websites","bakery website design"],["Clipping campaigns","clip rewards"]];
 if($("compare"))$("compare").innerHTML=table(presets.map(p=>{const a=analyze(p[1],{google:null,youtube:null,questions:[],wiki:null,hn:null});
  return `<tr><td>${p[0]}</td><td>${scoreBand(a.overall,a.conf)}</td><td>${kdBand(a.kd)}</td><td>${cpcBand(a.cpc)}</td><td>${scoreBand(a.scores[11],a.conf)}</td><td>${a.verdict}</td></tr>`}).join(""),
  ["Niche","Score band","KD band","CPC band","Buyer intent band","Verdict"]);
}

async function fetchAny(u){
 const tries=[u,"https://api.allorigins.win/raw?url="+encodeURIComponent(u),
  "https://api.codetabs.com/v1/proxy?quest="+encodeURIComponent(u),"https://corsproxy.io/?url="+encodeURIComponent(u)];
 for(const t of tries){try{const r=await fetchT(t,6000);if(r.ok){const txt=await r.text();if(txt&&txt.length>20)return txt}}catch(e){}}
 return null}
async function siteAnalyze(mode){
 const inp=$("siteUrl");let url=(inp?inp.value:"").trim();const box=$("siteOut");
 if(!url){if(box)box.innerHTML='<p class="sub">Pehle site ka link dalo, jaise zawar.me</p>';return}
 if(!/^https?:\/\//i.test(url))url="https://"+url;
 url=url.replace(/\/$/,"");
 if(box)box.innerHTML="<p>Live fetch try kar raha hoon… direct, phir proxy fallback. 10-15 second lag sakte hain.</p>";
 try{
 const host=url.replace(/^https?:\/\//,"").split("/")[0];
 const jget=async u=>{try{const r=await fetchT(u,7000);return r.ok?await r.json():null}catch(e){return null}};
 const [html,ads,sm,dns,rdap,psi]=await Promise.all([fetchAny(url+"/"),fetchAny(url+"/ads.txt"),fetchAny(url+"/sitemap.xml"),
  jget("https://dns.google/resolve?name="+host+"&type=A"),
  jget(/\.(com|net)$/.test(host)?"https://rdap.verisign.com/com/v1/domain/"+host:"https://rdap.org/domain/"+host),
  jget("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url="+encodeURIComponent(url)+"&strategy=mobile&category=performance")]);
 const sitemap=sm?(sm.match(/<loc>/g)||[]).length||null:null;
 const SIG={"AdSense":["adsbygoogle","ca-pub-"],"Ezoic":["ezoic"],"Mediavine":["mediavine"],
 "Amazon affiliate":["amzn.to","amazon."],"Shopify":["cdn.shopify.com","myshopify"],
 "WooCommerce":["woocommerce"],"Stripe":["js.stripe.com"],"PayPal":["paypalobjects"],
 "Donation":["buymeacoffee","ko-fi.com","patreon.com"]};
 let mon=[];
 if(html){const low=html.toLowerCase();for(const k in SIG)if(SIG[k].some(m=>low.includes(m)))mon.push(k);
  if(ads&&ads.includes("pub-")&&!mon.includes("AdSense"))mon.push("AdSense (ads.txt)")}
 const traf=sitemap?Math.max(10,sitemap*2).toLocaleString()+"–"+(sitemap*400).toLocaleString()+" visits/mo (RANGE ESTIMATE, sitemap "+sitemap+" URLs proxy)":"NO DATA — sitemap fetch nahi hua";
 const earn=mon.length&&sitemap?"$"+Math.round(sitemap*2/1000*3)+"–$"+Math.round(sitemap*400/1000*18)+"/mo (RANGE ESTIMATE, RPM band)":"NO DATA — monetization ya traffic signal missing";
 const siteCard=`<div class="verdict-card"><p class="verdict">${html?(mon.length?"Monetized hai":"Monetize signal nahi"):"NO DATA"}</p>
 <p><b>${esc(url)}</b>${html&&mon.length?" — "+mon.join(", ")+" (LIVE REAL signals)":html?" — ads, affiliate ya shop ka signal nahi mila (LIVE REAL fetch)":" — site fetch block ho gaya, number nahi banaya."}</p></div>
 <section class="cards">
 ${metric("Traffic mahina (band)",sitemap?traf.split(" (")[0]:"NO DATA",sitemap?"RANGE ESTIMATE · sitemap "+sitemap+" URLs proxy":"NO DATA · sitemap nahi mila")}
 ${metric("Earning mahina (band)",mon.length&&sitemap?earn.split(" (")[0]:"NO DATA",mon.length&&sitemap?"RANGE ESTIMATE · RPM band":"NO DATA · signal missing")}
 ${metric("Speed mobile (PageSpeed)",psi&&psi.lighthouseResult?Math.round(psi.lighthouseResult.categories.performance.score*100)+"/100":"NO DATA",psi&&psi.lighthouseResult?"LIVE REAL · PageSpeed API":"NO DATA · API fail ya quota")}
 ${metric("Sitemap pages",sitemap||"NO DATA",sitemap?"LIVE REAL fetch":"NO DATA")}
 </section>
 <details class="adv"><summary>Advanced: DNS, domain aur Search Console</summary>
 <p><b>DNS:</b> ${dns&&dns.Answer?"LIVE REAL · IP "+esc(dns.Answer[0].data):"NO DATA"}</p>
 <p><b>Domain registered:</b> ${rdap&&rdap.events?"LIVE REAL RDAP · "+esc((rdap.events.find(e=>e.eventAction=="registration")||{}).eventDate||"?").slice(0,10):"NO DATA"}</p>
 <p><b>Apni site ka asal data:</b> Search Console Performance CSV dalo <input type="file" accept=".csv" onchange="gscImport(this)"> <span id="gscOut"></span></p>
 <p class="sub">Sach: Search Console sirf owner ki verified site ka data deta hai. Dusri site ka nahi mil sakta.</p></details>`;
 const backCard=`<div class="verdict-card"><p class="verdict">${html?"Site live hai":"NO DATA"}</p>
 <p><b>${esc(url)}</b>${html?" — homepage fetch ho gaya (LIVE REAL)":" — fetch block ho gaya, number nahi banaya."}</p>
 <p class="sub">Exact backlink count paid index se ata hai. Fake number nahi dunga.</p></div>
 <section class="cards">
 ${metric("Backlinks (exact)","NO DATA","Paid index chahiye, andaza nahi banaya")}
 ${metric("Referral traffic","NO DATA","Asal sirf owner ke GA4 mein hai")}
 ${metric("Sitemap pages",sitemap||"NO DATA",sitemap?"LIVE REAL fetch":"NO DATA")}
 ${metric("Domain registered",rdap&&rdap.events?esc((rdap.events.find(e=>e.eventAction=="registration")||{}).eventDate||"?").slice(0,10):"NO DATA",rdap&&rdap.events?"LIVE REAL RDAP":"NO DATA")}
 </section>
 <details class="adv"><summary>Advanced: DNS aur asal backlink data kahan milega</summary>
 <p><b>DNS:</b> ${dns&&dns.Answer?"LIVE REAL · IP "+esc(dns.Answer[0].data):"NO DATA"}</p>
 <p>Apni site hai to Search Console ke Links export mein asal top linking sites milti hain (LIVE REAL).</p>
 <p class="sub">Zyada tar backlinks 0 click bhejte hain. Traffic ka dawa koi kare to jhoot hai.</p></details>`;
 if(box)box.innerHTML=mode=="backlink"?backCard:siteCard;
 }catch(e){if(box)box.innerHTML='<div class="card"><h2>NO DATA</h2><p>Fetch fail ho gaya. Link check karo aur dobara try karo.</p></div>'}
}
function gscImport(inp){const f=inp.files[0];if(!f)return;const r=new FileReader();
 r.onload=()=>{const lines=String(r.result).split(/\r?\n/).filter(Boolean);
  let clicks=0,imp=0,rows=0;
  lines.slice(1).forEach(l=>{const c=l.split(",").map(x=>parseFloat(x.replace(/[^0-9.]/g,"")));if(c.length>=3&&!isNaN(c[1])){clicks+=c[1]||0;imp+=c[2]||0;rows++}});
  const o=$("gscOut");if(o)o.innerHTML="<b>LIVE REAL GSC import:</b> "+rows+" rows, clicks "+clicks+", impressions "+imp};
 r.readAsText(f)}
async function run(){
 const kwEl=$("kw");if(!kwEl)return;
 const kw=kwEl.value.trim();
 if(!kw){if($("panel"))$("panel").innerHTML='<div class="card"><h2>Keyword dalo</h2><p>Upar box mein niche ya keyword likho, jaise bakery website design, phir Analyze dabao.</p></div>';return}
 try{
  // Instant offline result first: panel kabhi khali nahi rahega
  const empty={google:null,youtube:null,wiki:null,hn:null,questions:[]};
  DATA=analyze(kw,empty);DATA.live=empty;render();
  const btn=document.querySelector(".searchcard button");if(btn)btn.textContent="Check ho raha hai…";
  if($("status"))$("status").textContent="Live data aa raha hai… result neeche ready hai, update ho jayega.";
  const [g,y,w,h,...qs]=await Promise.allSettled([suggest(kw),suggest(kw,"yt"),wiki(kw),hn(kw),
   ...["how much does","how to","what is","why is","best"].map(p=>suggest(p+" "+kw))]).then(a=>a.map(x=>x.status=="fulfilled"?x.value:null));
  const live={google:g,youtube:y,wiki:w,hn:h,questions:[...new Set(qs.flatMap(x=>x||[]))].filter(q=>/^(how|what|why|when|where|who|can|is|do|does|best)\b/i.test(q)&&kw.toLowerCase().split(/\s+/).filter(t=>t.length>2).some(t=>q.toLowerCase().includes(t))).slice(0,20)};
  DATA=analyze(kw,live);DATA.live=live;render();
  try{const h=JSON.parse(localStorage.getItem("mnf_history")||"[]");h.push({kw,page:TAB,t:Date.now()});
   localStorage.setItem("mnf_history",JSON.stringify(h.slice(-200)))}catch(e){}
  if($("status"))$("status").textContent="Last check "+new Date().toLocaleTimeString()+" · "+kw+" · live sources "+DATA.liveCount+"/4";
  const btn2=document.querySelector(".searchcard button");if(btn2)btn2.textContent="Check karo";
 }catch(e){
  if($("panel"))$("panel").innerHTML='<div class="card"><h2>Error</h2><p>Tool mein masla aya: '+esc(e.message||e)+'</p><p>Page refresh karke dobara try karo.</p></div>';
 }
}
["ticket","skill","budget"].forEach(id=>{if(!$(id))return;$(id).oninput=()=>{if($(id+"V"))$(id+"V").textContent=$(id).value;if(DATA){const live=DATA.live;DATA=analyze(DATA.kw,live);DATA.live=live;render()}}});
const QS=new URLSearchParams(location.search);
if(QS.get("kw")&&$("kw"))$("kw").value=QS.get("kw");
if(QS.get("geo")&&$("geo")&&COUNTRIES[QS.get("geo")])$("geo").value=QS.get("geo");
if($("geo"))$("geo").onchange=()=>run();
if($("kw"))run();

// Trust calibration footer: accuracy/error published, no claim without proof.
document.addEventListener("DOMContentLoaded",()=>{
 const f=document.querySelector("footer"); if(!f)return;
 f.innerHTML+=" · Trust calibration: 7/8 checks = 87.5% accuracy, 12.5% error (sample: 1 GSC site, 6 keywords, 4 sites, 2026-12-26). "+
 "<a href='https://github.com/zawarhaider941-dev/mega-niche-finder/blob/master/CALIBRATION.md'>Proof / CALIBRATION.md</a> · "+
 "Competitor-first hash-free scoring · LIVE REAL / RANGE ESTIMATE / NO DATA · No proof = NO DATA/unverified.";
});
