// Teste visual dos formulários (revisão de UX de formulários, 22/12/2026).
// Mede, em 8 larguras de 360 a 1280 px: rolagem horizontal, campo estreito para o tipo de dado,
// campo largo demais (UF, CEP, data, hora, quantidade) e desalinhamento entre campos da mesma linha.
// Uso, com o servidor de desenvolvimento e os dados de demonstração (dados_demo):
//   BASE=http://127.0.0.1:8000 PED=<número de um pedido de maria@exemplo.test aguardando participantes> node app/tests/visual/formularios.js
// Opcional: SO=usuarios,kit (só essas telas) e W=360,1280 (só essas larguras). Sai com código 1 se achar problema.
const { chromium } = require('playwright');
const B=process.env.BASE||'http://127.0.0.1:8000';
const PED=process.env.PED, SO=process.env.SO;
const PAGINAS=[
 ['usuarios','ana','/painel/configuracoes/equipe/novo/'],
 ['entidade','ana','/painel/incentivo/entidades/nova/'],
 ['produtora','ana','/painel/configuracoes/produtora/'],
 ['local','ana','/painel/cadastros/locais/novo/'],
 ['kit','ana','/painel/eventos/2/painel/kits/novo/'],
 ['conta','ana','/painel/configuracoes/conta-de-recebimento/'],
 ['regras-venda','ana','/painel/configuracoes/regras-de-venda/'],
 ['sessoes','ana','/painel/eventos/1/assistente/2/'],
 ['ingresso','ana','/painel/eventos/1/assistente/3/'],
 ['basico','ana','/painel/eventos/1/assistente/1/'],
 ['cupom','ana','/painel/cupons/novo/'],
 ['regra-inc','ana','/painel/incentivo/regras/1/'],
 ['participantes','maria',`/pedido/${PED}/participantes/`],
].filter(p=>(!SO||SO.split(',').includes(p[0]))&&(PED||p[0]!=='participantes'));
const LARG=(process.env.W||'360,375,390,412,430,768,1024,1280').split(',').map(Number);
const MIN={email:240,nome:200,data:130,datahora:180,hora:90,arquivo:200,texto:110,numero:72,dinheiro:110,uf:72,cep:110};
(async()=>{const br=await chromium.launch(); const sess={};
 for (const quem of ['ana','maria']){const ctx=await br.newContext(); const p=await ctx.newPage();
  await p.goto(B+'/entrar/'); await p.fill('[name=username]',quem==='ana'?'ana@expressar.test':'maria@exemplo.test'); await p.fill('[name=password]','senha-demo-123');
  await Promise.all([p.waitForNavigation(),p.click('form button[type=submit], form .botao')]); sess[quem]=await ctx.storageState(); await ctx.close();}
 const res=[];
 for (const [nome,quem,url] of PAGINAS) for (const w of LARG){
  const ctx=await br.newContext({viewport:{width:w,height:900},storageState:sess[quem]}); const p=await ctx.newPage(); const erros=[];
  p.on('pageerror',e=>erros.push(e.message));
  await p.goto(B+url); await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
  const r=await p.evaluate((MIN)=>{
   const vis=e=>{const b=e.getBoundingClientRect(); return b.width>0&&b.height>0&&getComputedStyle(e).visibility!=='hidden';};
   const id=e=>e.id||e.name||e.className;
   const tipo=e=>{const n=(e.name||'')+' '+(e.id||''); const t=e.type;
     if(t==='email'||/email/.test(n)) return 'email';
     if(t==='file') return 'arquivo';
     if(t==='datetime-local') return 'datahora'; if(t==='date') return 'data'; if(t==='time') return 'hora';
     if(/(^| |-)uf\b|estado/.test(n)) return 'uf'; if(/cep/.test(n)) return 'cep';
     if(/nome|razao|titulo/.test(n)) return 'nome';
     if(e.inputMode==='decimal'||/valor|preco/.test(n)) return 'dinheiro';
     if(t==='number'||e.inputMode==='numeric') return 'numero';
     if(e.tagName==='TEXTAREA'||t==='text'||t==='search'||t==='tel'||t==='url'||e.tagName==='SELECT') return 'texto';
     return null;};
   const estreitos=[], largos=[];
   const form=document.querySelector('main');
   for (const e of document.querySelectorAll('main input, main select, main textarea')){
     if(!vis(e)||['checkbox','radio','hidden','submit','button'].includes(e.type)) continue;
     const t=tipo(e); if(!t) continue; const wd=Math.round(e.getBoundingClientRect().width);
     const box=e.closest('td')||e.closest('form')||form; const disp=Math.round(box.getBoundingClientRect().width);
     if(wd<MIN[t] && disp>=MIN[t]+8) estreitos.push(`${id(e)}[${t}]=${wd}/${disp}`);
     if(e.closest('td')) continue;
     if((t==='uf'&&wd>140)||(t==='cep'&&wd>240&&innerWidth>700)||(t==='data'&&wd>300&&innerWidth>700)||(t==='hora'&&wd>240&&innerWidth>700)||(t==='numero'&&wd>320&&innerWidth>700)) largos.push(`${id(e)}[${t}]=${wd}`);
   }
   // Desalinhamento: campos lado a lado na mesma grade.
   const desal=[];
   for (const g of document.querySelectorAll('main [class*="grade"], main .kit-item-campos, main .linha-faixa')){
     const filhos=[...g.children].filter(vis); const linhas={};
     for (const f of filhos){const c=f.querySelector('input:not([type=checkbox]):not([type=radio]):not([type=hidden]), select, textarea'); if(!c||!vis(c)) continue;
       const top=Math.round(f.getBoundingClientRect().top); const k=Object.keys(linhas).find(x=>Math.abs(x-top)<4)??top; (linhas[k]=linhas[k]||[]).push(Math.round(c.getBoundingClientRect().top));}
     for (const k in linhas){const v=linhas[k]; if(v.length>1){const d=Math.max(...v)-Math.min(...v); if(d>3) desal.push(`${(g.className||'').split(' ')[0]}:${d}px`);}}
   }
   return {rola:document.documentElement.scrollWidth>innerWidth, estreitos, largos, desal};
  },MIN);
  res.push([nome,w,r,erros]); await ctx.close();}
 for (const [n,w,r,e] of res){const pr=[r.rola?'ROLAGEM':'',r.estreitos.length?'estreito: '+r.estreitos.join(', '):'',r.largos.length?'largo: '+r.largos.join(', '):'',r.desal.length?'desal: '+r.desal.join(', '):'',e.length?'JS: '+e.join('|'):''].filter(Boolean);
  if(pr.length) console.log(n.padEnd(13),String(w).padStart(4),pr.join(' · '));}
 let n=0; for (const [,,r,e] of res) if(r.rola||r.estreitos.length||r.largos.length||r.desal.length||e.length) n++;
 console.log(n?`${n} de ${res.length} medições com problema`:`${res.length} medições sem problema`); await br.close(); process.exit(n?1:0);})();
