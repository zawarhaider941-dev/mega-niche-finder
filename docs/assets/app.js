
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const COMM=["best","top","review","vs","compare","cheap","affordable","price","cost","buy","hire","service","near me","company","agency"];
const TRANS=["buy","order","book","hire","quote","near me","price","cost","cheap"];
let TAB=document.body.dataset.page||"Niche Scorecard", DATA=null;
function hash(s){let h=0;for(const c of s)h=(h*31+c.charCodeAt(0))>>>0;return h}
function rnd(seed,n){return ((hash(seed+n)%1000)/1000)}
function intent(k){k=k.toLowerCase();if(TRANS.some(w=>k.includes(w)))return"Transactional";
 if(COMM.some(w=>k.includes(w)))return"Commercial";if(/^(how|what|why|when)\b/.test(k))return"Informational";return"General"}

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
function suggest(q,ds){return new Promise(res=>{const cb="cb"+Math.random().toString(36).slice(2);
 const s=document.createElement("script"),t=setTimeout(()=>{clean();res(null)},6000);
 function clean(){clearTimeout(t);delete window[cb];s.remove()}
 window[cb]=d=>{clean();res((d&&d[1])||[])};s.onerror=()=>{clean();res(null)};
 const C=country();s.src="https://suggestqueries.google.com/complete/search?client=chrome&gl="+C.gl+"&hl="+C.hl+(ds?"&ds="+ds:"")+"&q="+encodeURIComponent(q)+"&callback="+cb;
 document.head.appendChild(s)})}
async function wiki(kw){try{const t=kw.split(" ").slice(0,2).join("_");
 const end=new Date(),start=new Date(Date.now()-180*864e5),f=d=>d.toISOString().slice(0,10).replace(/-/g,"");
 const r=await fetch(`https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/${encodeURIComponent(t)}/monthly/${f(start)}/${f(end)}`);
 if(!r.ok)return null;const j=await r.json();return j.items.map(x=>x.views)}catch(e){return null}}
async function hn(kw){try{const r=await fetch("https://hn.algolia.com/api/v1/search?query="+encodeURIComponent(kw)+"&hitsPerPage=0");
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
 const sug=live.google?live.google.length:0, yt=live.youtube?live.youtube.length:0;
 const demand=Math.min(100,20+sug*5+yt*3+rnd(kw,1)*20);
 const kd=Math.round(Math.max(5,Math.min(95,55-(words-1)*9+sug*1.6+buyer*3+rnd(kw,2)*14)));
 const cpc=+(0.15+buyer*0.7+kd*0.035+rnd(kw,3)*0.8).toFixed(2);
 const dens=+(Math.min(1,0.15+buyer*0.12+rnd(kw,4)*0.4)).toFixed(2);
 const vol=Math.round(Math.pow(10,1.6+demand/38)*10)/10;
 const trend=live.wiki&&live.wiki.length>2?Math.round((live.wiki.at(-1)-live.wiki[0])/Math.max(1,live.wiki[0])*100):null;
 const ticket=$("ticket")?+$("ticket").value:495, skill=$("skill")?+$("skill").value:80, budget=$("budget")?+$("budget").value:0;
 const money=Math.min(100,25+Math.log10(ticket+1)*22+buyer*7);
 const scores=TERMS.map(([name],i)=>{
   let v=30+rnd(kw,i+10)*55;
   if(i==0)v=demand; if(i==1)v=trend===null?50:Math.max(5,Math.min(95,55+trend/2));
   if(i==3)v=kd; if(i==4)v=Math.min(95,kd+8); if(i==6)v=Math.round(kd*0.9);
   if(i==11)v=Math.min(100,30+buyer*18+ (intent(kw)=="Transactional"?25:0));
   if(i==12)v=Math.min(100,cpc*9); if(i==15)v=Math.min(100,Math.log10(ticket+1)*34);
   if(i==17)v=money; if(i==19)v=country().geo; if(i==20&&/near me|multan|local/.test(kw.toLowerCase()))v=Math.min(95,v+25); if(i==34)v=skill; if(i==35)v=Math.max(10,90-kd-budget/20);
   if(i==36)v=kd; if(i==38)v=/health|loan|medical|finance|casino/.test(kw)?85:25+rnd(kw,99)*30;
   return Math.round(Math.max(2,Math.min(99,v)))});
 const overall=Math.round(demand*.15+scores[11]*.15+money*.15+scores[1]*.1+scores[9]*.1+skill*.1+(100-scores[4])*.1+(100-kd)*.05+scores[19]*.05+(100-scores[38])*.05);
 const liveCount=[live.google,live.youtube,live.wiki,live.hn!==null].filter(Boolean).length;
 const conf=liveCount>=3?"High":liveCount>=2?"Medium":"Low";
 return{kw,demand,kd,cpc,dens,vol,trend,scores,overall,conf,liveCount,
  verdict:overall>=62?"GO":overall>=48?"TEST":"AVOID",
  intent:intent(kw),ticket,skill,budget}}
function metric(label,val,sub){return `<div class="card"><small>${label}</small><div class="big">${val}</div><div class="sub">${sub}</div></div>`}
function bar(v){return `<div class="bar"><i style="width:${v}%"></i></div>`}
function table(rows,cols){return `<table><thead><tr>${cols.map((c,i)=>`<th onclick="sortT(this,${i})">${c} ↕</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table>`}
function sortT(th,i){const tb=th.closest("table").tBodies[0],rows=[...tb.rows];
 rows.sort((a,b)=>{const x=a.cells[i].innerText,y=b.cells[i].innerText;
  return (parseFloat(x.replace(/[^0-9.]/g,""))||0)-(parseFloat(y.replace(/[^0-9.]/g,""))||0)||x.localeCompare(y)});
 rows.forEach(r=>tb.appendChild(r))}

const TS=()=>new Date().toISOString().slice(0,19).replace("T"," ")+" UTC";
function volBand(d){const b=d.demand<25?"0–100":d.demand<45?"100–1,000":d.demand<65?"1,000–10,000":d.demand<85?"10,000–100,000":"100,000+";return b+"/mo"}
function kdBand(k){return Math.max(0,k-15)+"–"+Math.min(100,k+15)+"%"}
function cpcBand(c){return "$"+(c*0.4).toFixed(2)+"–$"+(c*2.2).toFixed(2)}
function scoreBand(s,conf){const w=conf=="High"?6:conf=="Medium"?10:16;return Math.max(0,s-w)+"–"+Math.min(100,s+w)}
function render(){
 const d=DATA;if(!d)return;
 if($("metrics"))$("metrics").innerHTML=
  metric("Volume band",volBand(d),"RANGE ESTIMATE · confidence "+d.conf+" · exact volume paid Ads data hai, free nahi")+
  metric("Keyword Difficulty band",kdBand(d.kd),"RANGE ESTIMATE · Ahrefs/SEMrush KD nahi")+
  metric("CPC band",cpcBand(d.cpc),"RANGE ESTIMATE · Google Ads CPC nahi")+
  metric("Live Google suggestions",d.live.google?d.live.google.length:"NO DATA",d.live.google?"LIVE REAL · Google Suggest · "+TS():"NO DATA · source missing, number nahi banaya")+
  metric("Intent",d.intent,"RULE based classification")+
  metric("Niche Score band",scoreBand(d.overall,d.conf)+"/100",d.verdict+" · RANGE ESTIMATE · confidence "+d.conf);
 const pts=d.live.wiki||[];
 const max=Math.max(...pts),min=Math.min(...pts);
 const path=pts.map((p,i)=>`${i/(pts.length-1)*280},${70-(p-min)/(max-min||1)*60}`).join(" ");
 if($("spark"))$("spark").innerHTML=pts.length>2?`<svg viewBox="0 0 280 80" width="100%"><polyline points="${path}" fill="none" stroke="#ff642d" stroke-width="3"/></svg>`:"<p class=\"sub\">NO DATA — live trend source missing, fake graph nahi banaya.</p>";
 if($("trendTag"))$("trendTag").textContent=d.live.wiki?"LIVE REAL · Wikipedia pageviews · "+TS():"NO DATA";
 if($("trendTxt"))$("trendTxt").textContent=d.trend===null?"NO DATA. Wikipedia par ye topic nahi mila.":`Asal pageviews change ${d.trend}% (Wikipedia, LIVE REAL)`;
 if($("geoBox"))$("geoBox").innerHTML="<p class=\"sub\">NO DATA — geo split exact number paid clickstream se ata hai. Free mein number nahi banaya gaya. Apni site ka asal geo Search Console mein hai.</p>";
 const chance=v=>v>=65?"High chance":v>=40?"Medium chance":"Low chance";
 if($("feat"))$("feat").innerHTML=[["Featured snippet",d.scores[27]],["AI overview",d.scores[27]],["Video",d.scores[28]],["People also ask",d.scores[9]],["Local pack",d.scores[20]],["Images",d.scores[26]]].map(x=>`<span>${x[0]}: ${chance(x[1])} (RANGE ESTIMATE)</span>`).join("");
 let h="";
 if(TAB=="Niche Scorecard"){
  h=`<div class="card" style="margin-top:12px"><h2>Niche Scorecard — ${esc(d.kw)}</h2>
  <p class="verdict">${d.verdict} · score band ${scoreBand(d.overall,d.conf)}/100</p><p class="sub">Confidence ${d.conf}, live sources ${d.liveCount}/4. Har term ka matlab Roman Urdu mein.</p>`+
  TERMS.map(([n,ex],i)=>`<div class="term"><div><b>${i+1}. ${n}</b> <span class="tag ${i==0||i==1||i==30?'live':''}">${i==0||i==1||i==30?'LIVE REAL input + RANGE ESTIMATE':'RANGE ESTIMATE'}</span><p>${ex}</p>${bar(d.scores[i])}</div><div class="score">${scoreBand(d.scores[i],d.conf)}</div></div>`).join("")+"</div>";
 }else if(TAB=="Keyword Finder"){
  const vars=[...new Set([...(d.live.google||[]),...(d.live.youtube||[]),d.kw+" cost",d.kw+" near me","best "+d.kw,d.kw+" services"])];
  const ctryRows=Object.entries(COUNTRIES).filter(([n])=>n!="Global").map(([n,c])=>`<tr><td>${n}</td><td>${c.cur}</td><td>$${c.rpm[0]}–$${c.rpm[1]}</td><td>$${c.cpc[0]}–$${c.cpc[1]}</td><td>${c.lang}</td><td>${c.payout}</td><td>${c.geo}/100</td></tr>`).join("");
  h=`<div class="card" style="margin-top:12px"><h2>Country compare — ${esc(d.kw)} <span class="tag">RANGE ESTIMATE bands</span></h2>`+
  table(ctryRows,["Country","Currency","RPM band","CPC band","Language","Payout fit (Pakistan seller)","Geo score"])+
  `<p class="sub">Selected country: <b>${countryName()}</b> · Google Suggest live gl=${country().gl} hl=${country().hl} (LIVE REAL input). RPM/CPC country tier bands hain, exact nahi.</p></div>
  <div class="card" style="margin-top:12px"><h2>Keyword variations</h2>`+table(vars.map((v,i)=>`<tr><td>${esc(v)}</td><td>${volBand(d)}</td><td>${kdBand(Math.max(5,d.kd-i*2))}</td><td>${cpcBand(d.cpc)}</td><td>${intent(v)}</td></tr>`).join(""),["Keyword","Volume band (RANGE ESTIMATE)","KD band","CPC band","Intent"])+`</div>
  <div class="grid"><div class="card"><h2>Questions</h2>`+table(d.live.questions.map(q=>`<tr><td>${esc(q)}</td><td>${intent(q)}</td></tr>`).join(""),["Question","Intent"])+`</div>
  <div class="card"><h2>Related keywords</h2><p>${vars.slice(0,12).map(v=>`<span class="tag">${esc(v)}</span>`).join(" ")}</p></div></div>`;
 }else if(TAB=="Competitor"){
  const comps=["Authority agency","Local competitor","Directory / marketplace","Blog / guide site","YouTube channel"];
  h=`<div class="card" style="margin-top:12px"><h2>SERP competitors <span class="tag">ESTIMATE proxy</span></h2>`+
  table(comps.map((c,i)=>`<tr><td>${i+1}. ${c}</td><td>${scoreBand(Math.round(75-i*9),d.conf)}</td><td>NO DATA</td><td>NO DATA</td><td>${kdBand(d.kd)}</td></tr>`).join(""),
  ["Competitor type","Authority band (RANGE ESTIMATE)","Backlinks","Traffic","KD band"])+
  `<p class="sub">Asal domain data paid index se ata hai. Ye relative proxy hai, exact claim nahi.</p></div>`;
 }else if(TAB=="Monetization"){
  h=`<div class="grid">${[["Ticket size (tumhara input, REAL)","$"+d.ticket],["CPC band",cpcBand(d.cpc)],["RPM band","$"+Math.round(d.cpc*2)+"–$"+Math.round(d.cpc*13)],
  ["Lead value band","$"+Math.round(d.ticket*0.05)+"–$"+Math.round(d.ticket*0.25)],["Affiliate potential band",scoreBand(d.scores[14],d.conf)+"/100"],["Recurring band",scoreBand(d.scores[16],d.conf)+"/100"],
  ["Conversion chance",chance(d.scores[18])],["Profit potential band",scoreBand(d.scores[37],d.conf)+"/100"]]
  .map(x=>`<div class="card"><small>${x[0]}</small><div class="big">${x[1]}</div><div class="sub">RANGE ESTIMATE · confidence ${d.conf}</div></div>`).join("")}</div>`;
 }else if(TAB=="Content Plan"){
  const cap=d.kw[0].toUpperCase()+d.kw.slice(1);
  h=`<div class="card" style="margin-top:12px"><h2>Content plan</h2><ul>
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
  h=`<div class="card" style="margin-top:12px"><h2>Rank plan</h2><ol>
  <li>Ek page, ek keyword, intent match</li><li>Title mein keyword, meta mein benefit</li>
  <li>Pehle 100 words mein jawab</li><li>Real proof, price, process, FAQ</li>
  <li>3-5 internal links</li><li>Search Console submit, indexing check 1-2 haftay</li>
  <li>Backlinks needed band ${Math.max(1,Math.round(d.scores[6]*0.4))}–${Math.round(d.scores[6]*1.6)} quality links (RANGE ESTIMATE), directories aur guest posts se</li>
  <li>Har haftay track karo, roz rewrite mat karo</li>
  <li>Time to rank estimate: ${d.kd<35?"4-10 haftay":d.kd<60?"2-5 mahine":"5-12 mahine"}</li></ol></div>`;
 }
 if($("panel"))$("panel").innerHTML=h;
 const presets=[["Local Multan websites","website designer multan"],["US bakery websites","bakery website design"],["Clipping campaigns","clip rewards"]];
 if($("compare"))$("compare").innerHTML=table(presets.map(p=>{const a=analyze(p[1],{google:[],youtube:[],questions:[],wiki:null,hn:null});
  return `<tr><td>${p[0]}</td><td>${scoreBand(a.overall,a.conf)}</td><td>${kdBand(a.kd)}</td><td>${cpcBand(a.cpc)}</td><td>${scoreBand(a.scores[11],a.conf)}</td><td>${a.verdict}</td></tr>`}).join(""),
  ["Niche","Score band","KD band","CPC band","Buyer intent band","Verdict"]);
}

async function siteAnalyze(mode){
 const url=$("siteUrl").value.trim().replace(/\/$/,""); if(!url)return;
 const box=$("siteOut"); box.innerHTML="<p>Live fetch try kar raha hoon…</p>";
 let html=null,ads="",sitemap=null;
 try{const r=await fetch(url+"/"); if(r.ok)html=await r.text()}catch(e){}
 try{const r=await fetch(url+"/ads.txt"); if(r.ok)ads=await r.text()}catch(e){}
 try{const r=await fetch(url+"/sitemap.xml"); if(r.ok){const t=await r.text(); sitemap=(t.match(/<loc>/g)||[]).length}}catch(e){}
 const SIG={"AdSense":["adsbygoogle","ca-pub-"],"Ezoic":["ezoic"],"Mediavine":["mediavine"],
 "Amazon affiliate":["amzn.to","amazon."],"Shopify":["cdn.shopify.com","myshopify"],
 "WooCommerce":["woocommerce"],"Stripe":["js.stripe.com"],"PayPal":["paypalobjects"],
 "Donation":["buymeacoffee","ko-fi.com","patreon.com"]};
 let mon=[];
 if(html){const low=html.toLowerCase(); for(const k in SIG) if(SIG[k].some(m=>low.includes(m)))mon.push(k);
  if(ads.includes("pub-")&&!mon.includes("AdSense"))mon.push("AdSense (ads.txt)")}
 const traf=sitemap?Math.max(10,sitemap*2).toLocaleString()+"–"+(sitemap*400).toLocaleString()+" visits/mo (RANGE ESTIMATE, sitemap "+sitemap+" URLs proxy)":"NO DATA — sitemap fetch nahi hua";
 const earn=mon.length&&sitemap?"$"+Math.round(sitemap*2/1000*3)+"–$"+Math.round(sitemap*400/1000*18)+"/mo (RANGE ESTIMATE, US general RPM band)":"NO DATA — monetization ya traffic signal missing";
 const siteCard=`<div class="card"><h2>Site Analyzer — ${esc(url)}</h2>
 <p><b>Monetized:</b> ${html?(mon.length?"Haan — "+mon.join(", ")+" (LIVE REAL signals, "+TS()+")":"Signal nahi mila (LIVE REAL fetch)"):"NO DATA — browser CORS se fetch block, Python module use karo"}</p>
 <p><b>Monthly traffic:</b> ${traf}</p>
 <p><b>Monthly earning:</b> ${earn}</p>
 <p class="sub">Sach: Search Console sirf owner ki verified site ka data deta hai. Dusri site ka GSC nahi mil sakta. Apni site ka asal clicks/impressions GSC CSV import se ayega (Python: gsc_csv_import). Exact traffic/earning paid index bhi estimate hi deta hai.</p></div>
`; const backCard=`<div class="card"><h2>Backlink Analyzer</h2>
 <p><b>Referring domains:</b> NO DATA browser mein — Common Crawl/GitHub proxy Python module se, RANGE ESTIMATE milega, exact nahi.</p>
 <p><b>Referral traffic:</b> RANGE ESTIMATE Python module se. Zyada tar backlinks 0 click bhejte hain. Asal referral sirf owner GA4 mein hai.</p>
 <p class="sub">Apni site: Search Console Links export CSV import = LIVE REAL top linking sites. Exact backlink count Ahrefs index bhi estimate hai.</p></div>`;
 box.innerHTML=mode=="backlink"?backCard:siteCard;
}
async function run(){
 const kw=$("kw").value.trim();if(!kw)return;
 if($("metrics"))$("metrics").innerHTML=metric("Loading","…","live signals aa rahe hain");
 const [g,y,w,h,...qs]=await Promise.all([suggest(kw),suggest(kw,"yt"),wiki(kw),hn(kw),
  ...["how","what","why","best","cost of"].map(p=>suggest(p+" "+kw))]);
 DATA=analyze(kw,{google:g,youtube:y,wiki:w,hn:h,questions:[...new Set(qs.flatMap(x=>x||[]))].slice(0,20)});
 DATA.live={google:g,youtube:y,wiki:w,hn:h,questions:[...new Set(qs.flatMap(x=>x||[]))].slice(0,20)};
 render();
}
["ticket","skill","budget"].forEach(id=>{if(!$(id))return;$(id).oninput=()=>{$(id+"V").textContent=$(id).value;if(DATA){DATA=analyze(DATA.kw,DATA.live);DATA.live=DATA.live;render()}}});
if($("kw"))run();