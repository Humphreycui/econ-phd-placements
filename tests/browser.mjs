// Optional local smoke test. No request is sent to an external service.
import { chromium } from "playwright";
import assert from "node:assert/strict";
import {fileURLToPath,pathToFileURL} from "node:url";
import path from "node:path";
import fs from "node:fs/promises";
const root=fileURLToPath(new URL("../",import.meta.url));
const browser=await chromium.launch({headless:true,channel:process.env.PLAYWRIGHT_CHANNEL||undefined});
try {
 const tab=await browser.newPage({viewport:{width:1370,height:940},acceptDownloads:true});
 const issues=[];
 tab.on("pageerror",e=>issues.push(e.message));
 tab.on("request",r=>{if(/^https?:/.test(r.url()))issues.push("Remote request")});
 const file=pathToFileURL(path.join(root,"index.html")).href;
 await tab.goto(file+"?lang=en");
 const get=selector=>tab.locator(selector);
 await get("#stats").getByText("5,939").waitFor({timeout:4000});
 assert.match(await get("#detail").innerText(),/1,025/);
 assert.equal(await get("#project-link").getAttribute("href"),"README.md");
 assert.equal(await get('a[href="docs/DICTIONARY.md"]').count(),1);
 assert.match(await get("#benchmark").innerText(),/135.+137/);
 if(process.argv[2])await tab.screenshot({path:path.join(process.argv[2],"desktop.png")});
 await get("#sample").selectOption("panel");
 assert.match(await get("#detail").innerText(),/964/);
 await get("#yearbuttons button").first().click();
 assert.match(await get("#detail").innerText(),/1,115/);
 await get("#sample").selectOption("ARE & applied");
 assert.match(await get("#detail").innerText(),/159/);
 await get("#missing").selectOption("five");
 assert.match(await get("#nresults").innerText(),/125/);
 await get("#country").selectOption("CA");
 await get("#clear").click();
 await get("#field").selectOption("Interdisciplinary");
 assert.match(await get("#nresults").innerText(),/69/);
 await get("#next").click();
 assert.match(await get("#nresults").innerText(),/^11/);
 await get("#prev").click();
 await get("#search").fill("no such school 1234");
 assert.equal(await get("#csv").isDisabled(),true);
 await get("#clear").click();
 await get("#search").fill("Toronto");
 assert.equal(await get("#dirrows tr").count()>0,true);
 const soon=tab.waitForEvent("download",{timeout:5000});
 await get("#csv").click();
 const download=await soon;
 const exported=await fs.readFile(await download.path(),"utf8");
 assert.match(exported,/Toronto/i);
 assert.doesNotMatch(exported,/https?:|pid|name,|@/i);
 await get("#clear").click();
 await get("#zh").click();
 assert.match(await get("#read").getAttribute("href"),/zh-CN/);
 assert.match(await get("#detail").innerText(),/159/);
 await get("#missing").selectOption("recent");
 assert.match(await get("#nresults").innerText(),/98/);
 await get("#sample").selectOption("all");
 await get("#yearbuttons button").last().click();
 await get("#clear").click();
 await tab.evaluate(()=>window.scrollTo(0,0));
 for(const lang of ["zh","en"]){
  await get("#"+lang).click();
  for(const w of [320,390,760,820,1024,1440]){
   await tab.setViewportSize({width:w,height:891});
   const x=await tab.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
   assert.equal(x[0],x[1],lang+" layout "+x);
   if(process.argv[2] && [390,1440].includes(w))await tab.screenshot({path:path.join(process.argv[2],lang+"-"+w+".png"),fullPage:w===1440});
  }
 }
 for (const lang of ["zh-CN","en"]){
  await tab.goto(pathToFileURL(path.join(root,"reports",lang,"brief.html")).href);
  assert.equal(await tab.locator("section").count(),7);
  const rgb=await tab.locator("section:first-of-type .bar i").evaluateAll(
   bars=>bars.slice(0,3).map(el=>getComputedStyle(el).backgroundColor));
  assert.deepEqual(rgb,["rgb(9, 108, 99)","rgb(54, 89, 133)","rgb(181, 84, 40)"]);
  const history=await tab.locator("section").nth(2).innerText();
  assert.match(history,lang==="en"?/teaching assistant roles for 150/:/150 条有助教经历/);
  await tab.setViewportSize({width:390,height:820});
  assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth===window.innerWidth));
 }
 assert.deepEqual(issues,[]);
 console.log("Offline browser tests passed, both languages, filters, CSV and 6 viewport widths.");
}finally{await browser.close()}
