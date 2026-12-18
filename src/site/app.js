"use strict";
const $ = id=>document.getElementById(id);
const data=JSON.parse($("study").textContent), D=data.tables;
const repository="https://github.com/Humphreycui/econ-phd-placements";
const hosted=/^https?:$/.test(location.protocol);
if(hosted){
 for(const link of document.querySelectorAll('a[href^="docs/"][href$=".md"]')){
  link.href=repository+"/blob/main/"+link.getAttribute("href");
  link.rel="noreferrer";
 }
}
const requested=new URLSearchParams(location.search).get("lang");
let zh=requested ? requested.startsWith("zh") : /^zh/i.test(navigator.language);
let year=2026, page=0, active=[], pageSize=10;
const L=(a,b)=>zh?b:a;
const esc=v=>String(v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const local=x=>zh?(data.zh[x]||x):x;
const number=x=>Number(x).toLocaleString("en-US");
const pct=v=>(100*v).toFixed(1)+"%";
const yrs=[2022,2023,2024,2025,2026];
const sum=(a,f)=>a.reduce((s,r)=>s+f(r),0);
const cols=["faculty","postdoc","private_sector","public_sector"];
const colors=["#096c63","#365985","#b55428","#775881"];
const labels=()=>L(["Faculty","Postdoc","Private sector","Public sector"],["高校教职","博士后","企业","公共部门"]);
const swatch=i=>'<i class="sw" style="background:'+colors[i]+'"></i>';
const groups=D.fields.map(r=>r.field);
function fill(id,opts){
 const el=$(id), old=el.value;
 el.innerHTML=opts.map(([key,val])=>'<option value="'+esc(key)+'">'+esc(val)+'</option>').join("");
 if(opts.some(o=>o[0]===old))el.value=old;
}
function table(headers,body){
 function cells(t,row){return "<tr>"+row.map(v=>"<"+t+">"+esc(v)+"</"+t+">").join("")+"</tr>"}
 return "<table><thead>"+cells("th",headers)+"</thead><tbody>"+body.map(r=>cells("td",r)).join("")+"</tbody></table>";
}
function trends(){
 const sample=$("sample").value;
 const stats=["all","panel"].includes(sample)?D.cohorts.filter(r=>r.sample===sample):
     D.field_year.filter(r=>r.field===sample);
 const r=stats.find(r=>r.year===year);
 $("legend").innerHTML=labels().map((v,i)=>'<span>'+swatch(i)+esc(v)+'</span>').join("");
 const x=i=>60+137*i;
 const max=Math.max(.4,Math.ceil(Math.max(...stats.flatMap(q=>cols.map(k=>q[k]/q.n)))*10)/10);
 const y=v=>234-206*v/max;
 let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 641 274" role="img" aria-label="'+esc(L('Share of first positions by year. A table follows.','各届主要首职占比，图表数据可在下方展开。'))+'">';
 for(let j=0;j<=Math.round(10*max);j++){
  const cy=y(j/10);
  svg+='<path d="M55 '+cy+' H612" stroke="#d6e0dc" stroke-dasharray="'+(j?'3 4':'0')+'"/><text x="42" y="'+(cy+5)+'" text-anchor="end">'+j*10+'%</text>';
 }
 svg+='<path d="M'+x(year-2022)+' 18 V237" stroke="#9fafa9" stroke-dasharray="3 3"/>';
 cols.forEach((key,i)=>{
  const points=stats.map((a,j)=>[x(j),y(a[key]/a.n)]);
  svg+='<polyline points="'+points.map(p=>p.join(",")).join(" ")+'" stroke="'+colors[i]+'" stroke-linecap="round" stroke-linejoin="round" stroke-width="3.2" fill="none"/>';
  points.forEach(([cx,cy],j)=>{
   const sel=stats[j].year===year;
   svg+='<circle cx="'+cx+'" cy="'+cy+'" r="'+(sel?6:4.2)+'" stroke="#fff" stroke-width="1.9" fill="'+colors[i]+'"><title>'+stats[j].year+' '+esc(labels()[i])+' '+pct(stats[j][key]/stats[j].n)+'</title></circle>';
  });
 });
 yrs.forEach((yr,i)=>{
  svg+='<text x="'+x(i)+'" y="263" text-anchor="middle" font-weight="'+(yr===year?700:400)+'">'+yr+'</text><rect class="target" data-year="'+yr+'" x="'+(x(i)-59)+'" width="120" height="274"><title>'+yr+' · '+cols.map((k,ix)=>esc(labels()[ix])+" "+pct(stats[i][k]/stats[i].n)).join(" / ")+'</title></rect>';
 });
 $("plot").innerHTML=svg+"</svg>";
 if(!$("yearbuttons").childElementCount)$("yearbuttons").innerHTML=yrs.map(v=>'<button data-year="'+v+'">'+v+'</button>').join("");
 $("yearbuttons").querySelectorAll("button").forEach(e=>e.setAttribute("aria-pressed",String(+e.dataset.year===year)));
 $("detail").innerHTML="<p><b>"+number(r.n)+"</b>"+L(" placements in "," 条首职记录，来自 ")+year+L(""," 届")+"</p>"+
  cols.map((k,i)=>'<div class="detailrow">'+swatch(i)+esc(labels()[i])+'<small>'+number(r[k])+'</small><strong>'+pct(r[k]/r.n)+'</strong></div>').join("");
 $("trend-note").textContent=(sample==="panel"?L("Same 125 programs throughout. ","每届均采用相同的 125 个项目。"):"")+
  L("The chart shows four of ten categories. Public includes government, central banks and international organizations. Faculty titles may be temporary. The 2026 cohort is preliminary. Across the full sample, 161 of 259 programs have a 2026 record.",
    "图中展示十类去向中的四类。公共部门包括政府、央行和国际组织。高校教职包含临时岗位。2026 届数据仍不完整，全样本 259 个项目中仅 161 个有当届记录。");
 $("trendtable").innerHTML=table([L("Cohort","届别"),L("Records","记录数"),...labels()],stats.map(a=>[a.year,number(a.n),...cols.map(k=>pct(a[k]/a.n))]));
}
function comparisons(){
 const meta=D.methodology[0];
 $("benchmark").textContent=L(
   "Of 142 US benchmark schools, 135 have a record for 2022–25 and 137 for 2022–26. The four-year sample has "+number(meta.us_placements_2022_25)+" placements. IPEDS lists "+number(meta.us_awards_2022_25)+" doctorates under selected fields. Placements exceed degrees at "+meta.us_above_awards+" schools. Different fields and reporting years preclude a student coverage rate.",
   "美国基准 142 所学校中，2022–2025 届有 135 所能查到去向，加入 2026 届后为 137 所。前四届有 "+number(meta.us_placements_2022_25)+" 条去向，IPEDS 指定专业同期有 "+number(meta.us_awards_2022_25)+" 个博士学位。"+meta.us_above_awards+" 所学校的去向数多于该口径学位数。专业和统计年份不同，不能据此推算毕业生覆盖率。");
 const [e,a]=D.paired;
 $("matchtext").innerHTML=L("Within <b>"+e.schools+" universities and "+e.school_years+" matched university-year pairs</b>, postdocs accounted for <b>"+pct(a.postdoc_share)+"</b> of first jobs in agricultural, resource and applied economics (ARE &amp; applied), compared with <b>"+pct(e.postdoc_share)+"</b> in economics.",
 "在 <b>"+e.schools+" 所大学、"+e.school_years+" 组同校同届对照</b>中，农业、资源与应用经济学（ARE 与应用经济学）博士的首职博士后占比为 <b>"+pct(a.postdoc_share)+"</b>，经济学博士为 <b>"+pct(e.postdoc_share)+"</b>。");
 $("pairtable").innerHTML=table(L(["First job","Econ","Applied","Gap (pp)"],["首职","经济学","ARE 与应用","差距（百分点）"]),
   ["faculty_share","postdoc_share","private_share","public_share"].map((k,i)=>[labels()[i],pct(e[k]),pct(a[k]),(a[k]>e[k]?"+":"")+((a[k]-e[k])*100).toFixed(1)]));
 const all=sum(D.industries,r=>r.n);
 $("industrybars").innerHTML=D.industries.map(v=>'<div class="inrow"><span>'+esc(local(v.industry))+'</span><span class="track"><i style="width:'+Math.max(.4,100*v.n/D.industries[0].n)+'%"></i></span><b>'+pct(v.n/all)+'</b></div>').join("");
 const firms=D.employers;
 $("employers").innerHTML=table(L(["Employer","Jobs","Employer","Jobs"],["雇主","记录数","雇主","记录数"]),firms.slice(0,5).map((f,i)=>[f.employer,f.n,firms[i+5].employer,firms[i+5].n]));
 $("employnote").textContent=L("Shares of "+number(all)+" private placements across all five cohorts. Corporate postdocs count as postdocs. The ten employers shown each have at least 20 records. Some name variants may remain.",
 "行业占比的分母是五届合计 "+number(all)+" 条企业首职记录。企业博士后归入博士后，图表列出五届合计至少 20 条记录的前十家企业。同一机构仍可能有多种写法。");
}
function clean(s){
 return s.normalize("NFKD").toLowerCase().replace(/\p{M}/gu,"").replace(/[^\p{Letter}\p{Number}]+/gu,"");
}
function directory(){
 const q=clean($("search").value), field=$("field").value, c=$("country").value, status=$("missing").value;
 active=D.programs.filter(r=>
   (!q||clean([r.school,r.department,r.field,local(r.field)].join(" ")).includes(q))&&
   (!field||r.field===field)&&(!c||r.country===c)&&
   (!status||(status==="five"?yrs.every(y=>r["y"+y]):status==="partial"?yrs.some(y=>!r["y"+y]):r.y2026===0)));
 if(page*pageSize>=active.length)page=0;
 const s=page*pageSize,chunk=active.slice(s,s+pageSize);
 $("dirhead").innerHTML="<tr>"+[L("University","毕业院校"),L("Program","项目"),...yrs].map(y=>"<th>"+y+"</th>").join("")+"</tr>";
 $("dirrows").innerHTML=chunk.map(r=>"<tr><td>"+esc(r.school)+"<small>"+esc(local(r.country))+"</small></td><td>"+esc(r.department)+"<small>"+esc(local(r.field))+"</small></td>"+
  yrs.map(y=>r["y"+y]?'<td class="hit" aria-label="'+L("Observed","有记录")+'">●</td>':'<td class="absent" aria-label="'+L("Not observed","无记录")+'">–</td>').join("")+"</tr>").join("")||
  '<tr><td colspan="7">'+L("No programs found. Try clearing a filter.","未找到项目。可以重置筛选条件。")+"</td></tr>";
 $("nresults").textContent=active.length?(s+1)+"–"+(s+chunk.length)+L(" of "," / ")+active.length+L(" programs"," 个项目"):L("0 programs","0 个项目");
 $("prev").disabled=page===0;$("next").disabled=s+pageSize>=active.length;$("csv").disabled=!active.length;
}
function start(){
 document.documentElement.lang=zh?"zh-CN":"en";
 document.title=L("Economics PhD placements","经济学博士就业去向")+" · 2022–2026";
 for(const el of document.querySelectorAll("[data-en]"))el.textContent=zh?el.dataset.zh:el.dataset.en;
 const source=$("project-link");
 source.href=hosted?(zh?repository+"/blob/main/README.zh-CN.md":repository):(zh?"README.zh-CN.md":"README.md");
 if(hosted)source.textContent="GitHub ↗";
 $("read").href="reports/"+(zh?"zh-CN":"en")+"/brief.pdf";
 $("en").setAttribute("aria-pressed",String(!zh));$("zh").setAttribute("aria-pressed",String(zh));
 $("search").placeholder=L("Search by name, e.g. Toronto","输入院校或项目名，如 Toronto");
 const m=D.methodology[0], observed=sum(D.coverage,r=>sum(yrs,y=>r["y"+y]));
 const totals=[[number(m.records),L("Documented placements","公开首职记录")],[m.schools,L("Universities","毕业院校")],[m.programs,L("Doctoral programs","博士项目")],[pct(observed/(5*m.programs)),L("Program-years observed","项目届次覆盖率")]];
 $("stats").innerHTML=totals.map(([v,l])=>'<div><span class="num">'+v+'</span><small>'+l+'</small></div>').join("");
 const f=groups.map(v=>[v,local(v)]);
 fill("sample",[["all",L("All programs","全部项目")],["panel",L("Same 125 programs","固定 125 个项目")],...f]);
 fill("country",[["",L("US & Canada","美国与加拿大")],["US",L("United States","美国")],["CA",L("Canada","加拿大")]]);
 fill("field",[["",L("All fields","全部组别")],...f]);
 fill("missing",[["",L("All programs","全部项目")],["five",L("All five years","五届都有记录")],["partial",L("Missing any year","至少缺一届")],["recent",L("No 2026 record","缺 2026 届")]]);
 trends();comparisons();directory();
}
for(const id of ["en","zh"])$(id).onclick=()=>{
 zh=id==="zh";
 if(hosted){
  const url=new URL(location.href);
  url.searchParams.set("lang",zh?"zh-CN":"en");
  history.replaceState(null,"",url);
 }
 start();
};
$("sample").onchange=trends;
for(const id of ["yearbuttons","plot"])$(id).onclick=e=>{const el=e.target.closest("[data-year]");if(el){year=+el.dataset.year;trends()}};
for(const id of ["field","country","missing","search"])$(id).oninput=()=>{page=0;directory()};
$("prev").onclick=()=>{if(page)page--;directory()};
$("next").onclick=()=>{page++;directory()};
$("clear").onclick=()=>{for(const id of ["field","country","missing","search"])$(id).value="";page=0;directory()};
$("csv").onclick=()=>{
 if(!active.length)return;
 const cols=Object.keys(active[0]), records=[cols,...active.map(r=>cols.map(k=>r[k]))];
 const csv=records.map(r=>r.map(v=>'"'+String(v).replace(/^\s*[=+@-]/,m=>"'"+m).replaceAll('"','""')+'"').join(",")).join("\r\n");
 const url=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8;"}));
 const a=document.createElement("a");a.download="programs-filtered.csv";a.href=url;a.click();setTimeout(()=>URL.revokeObjectURL(url),1200);
};
start();
