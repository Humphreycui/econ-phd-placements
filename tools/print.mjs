// Optional PDF renderer. With Playwright installed, run node tools/print.mjs.
// Set PLAYWRIGHT_CHANNEL=chrome when using an existing system Chrome.
import {chromium} from "playwright";
import {fileURLToPath, pathToFileURL} from "node:url";
import path from "node:path";
import {createHash} from "node:crypto";
import {readFile,writeFile} from "node:fs/promises";
import {execFileSync} from "node:child_process";
const hashes={};
const root = fileURLToPath(new URL("../",import.meta.url));
// Validate both report inputs before refreshing any fingerprints.
execFileSync(process.env.PYTHON || "python",["-B","-c",[
 "from src.data import ROOT, LANGUAGES, read_tables",
 "from src.briefs import validate_brief",
 "from src.verify import validate",
 "tables=read_tables()",
 "validate(tables)",
 "for lang in LANGUAGES:",
 "    validate_brief((ROOT/'reports'/lang/'brief.html').read_text(encoding='utf8'),tables,lang)"
].join("\n")],{cwd:root,stdio:"inherit"});
const browser=await chromium.launch({headless:true,channel:process.env.PLAYWRIGHT_CHANNEL || undefined});
try {
 for (const lang of ["en","zh-CN"]) {
  const file=path.join(root,"reports",lang,"brief");
  const page=await browser.newPage({viewport:{width:980,height:1220}});
  await page.goto(pathToFileURL(file+".html").href);
  await page.emulateMedia({media:"print"});
  const fit=await page.evaluate(async()=>{
   await document.fonts.ready;
   return [...document.querySelectorAll("section")].map(s=>{
    const f=s.querySelector("footer"),start=s.querySelector(".eyebrow");
    const a=document.createElement("div");s.insertBefore(a,start);
    while(a.nextElementSibling!==f)a.append(a.nextElementSibling);
    a.style.display="flow-root";
    let space=f.offsetTop-a.offsetTop-14;
    for(let i=0;i<6;i++){
     const excess=a.getBoundingClientRect().bottom-f.getBoundingClientRect().top+13;
     if(excess<=0)break;
     a.style.zoom=String(+((a.style.zoom||1)*Math.min(.993,space/a.getBoundingClientRect().height)).toFixed(4));
    }
    return [+a.style.zoom||1,Math.round(f.getBoundingClientRect().top-a.getBoundingClientRect().bottom)];
   });
  });
  if(fit.length!==7||fit.some(([zoom,space])=>zoom<0.89||space<9))throw Error(JSON.stringify(fit));
  console.log(lang,fit);
  await page.pdf({path:file+".pdf",format:"Letter",preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});
  for(const ext of ["html","pdf"]){
   const bytes=await readFile(file+"."+ext);
   hashes[lang+"/brief."+ext]=createHash("sha256").update(bytes).digest("hex");
  }
  await page.close();
 }
 await writeFile(path.join(root,"reports/print-manifest.json"),JSON.stringify(hashes,null,2)+"\n");
} finally {await browser.close()}
