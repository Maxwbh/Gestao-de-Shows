const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
const P=path.join(__dirname,'..','canvas')+'/'; const rt=fs.readFileSync(__dirname+'/runtime.js','utf8');
// plan: [board, outName, [clicks...]] clicks = button text (exact) to press in order
const plan = JSON.parse(fs.readFileSync(process.argv[2],'utf8')); const out=process.argv[3]; fs.mkdirSync(out,{recursive:true});
(async()=>{ const b=await chromium.launch(); 
 for (const [board,name,clicks,opts] of plan){
  const page=await b.newPage({viewport:{width:(opts&&opts.w)||1280,height:800},deviceScaleFactor:(opts&&opts.dpr)||1});
  const errs=[]; page.on('console',m=>m.type()==='error'&&errs.push(m.text())); page.on('pageerror',e=>errs.push(e.message));
  await page.setContent('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"></head><body></body></html>');
  await page.addScriptTag({content:rt}); await page.addStyleTag({content:'#dc-root > div{min-height:100vh !important}'});
  const pv = await page.evaluate(h=>window.__render(h), fs.readFileSync(P+board,'utf8'));
  if (opts&&opts.state){ await page.evaluate(st=>window.__comp.setState(st), opts.state); await page.waitForTimeout(150); }
  for (const c of clicks||[]){ 
    let loc = c.startsWith('css=')? page.locator(c.slice(4)) : page.locator('button, [role=button], a, label, [role=tab]').filter({hasText: new RegExp('^\\s*'+c.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'))});
    if (await loc.count()===0){ errs.push('CLICK NOT FOUND: '+c); continue; }
    await loc.first().click(); await page.waitForTimeout(120);
  }
  await page.evaluate(()=>document.fonts.ready); await page.waitForTimeout(200);
  let H = await page.evaluate(()=>document.getElementById('dc-root').scrollHeight);
  for (let k=0;k<3;k++){ const extra = await page.evaluate(()=>{ let m=0; for (const e of document.querySelectorAll('#dc-root *')){ const cs=getComputedStyle(e); if(/(auto|scroll)/.test(cs.overflowY) && e.scrollHeight>e.clientHeight+2) m=Math.max(m,e.scrollHeight-e.clientHeight);} return m; }); if(!extra) break; const cur=page.viewportSize().height; H=Math.max(H,cur+extra); await page.setViewportSize({width:(opts&&opts.w)||1280,height:H}); await page.waitForTimeout(100); } await page.setViewportSize({width:(opts&&opts.w)||1280,height:Math.max(H,(opts&&opts.fit)?0:((pv&&pv.height)||0))}); await page.waitForTimeout(200);
  await page.screenshot({path:path.join(out,name+'.png')});
  console.log(name, errs.length? 'ERR '+errs.slice(0,3).join(' | '):'ok');
  await page.close(); }
 await b.close(); })();
