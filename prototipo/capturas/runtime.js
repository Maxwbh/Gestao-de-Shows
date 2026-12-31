window.__render = function(srcHtml){
  let html = srcHtml.replace(/<sc-(for|if)\b/g,'<template data-sc="$1"').replace(/<\/sc-(for|if)>/g,'</template>');
  const doc = new DOMParser().parseFromString(html,'text/html');
  const xdc = doc.querySelector('x-dc');
  const helmet = xdc.querySelector('helmet');
  if (helmet){ document.head.insertAdjacentHTML('beforeend', helmet.innerHTML); helmet.remove(); }
  const scriptEl = doc.querySelector('script[type="text/x-dc"]');
  const props = JSON.parse(scriptEl.getAttribute('data-props')||'{}');
  const tpl = document.createElement('template'); tpl.innerHTML = xdc.innerHTML;
  class DCLogic { constructor(p){ this.props=p||{}; this.state={}; } setState(o){ Object.assign(this.state, typeof o==='function'?o(this.state):o); draw(); } }
  const Component = new Function('DCLogic', scriptEl.textContent + '\n;return Component;')(DCLogic);
  const comp = new Component(props); window.__comp = comp;
  const root = document.createElement('div'); root.id='dc-root'; document.body.appendChild(root);
  const ev = (expr, scope) => { try { return new Function('__s','with(__s){return ('+expr+');}')(scope); } catch(e){ console.error('expr', expr, e.message); return ''; } };
  const interp = (str, scope) => {
    const m = str.match(/^\s*\{\{((?:(?!\}\})[\s\S])*)\}\}\s*$/); if (m) return ev(m[1], scope);
    return str.replace(/\{\{([\s\S]*?)\}\}/g, (_, e) => { const v = ev(e, scope); return v==null||v===false?'':String(v); });
  };
  function proc(node, scope){
    for (const child of Array.from(node.childNodes)){
      if (child.nodeType===3){ if (child.data.includes('{{')){ const v=interp(child.data,scope); child.data = v==null||v===false?'':String(v);} continue; }
      if (child.nodeType!==1) continue;
      if (child.tagName==='TEMPLATE' && child.dataset.sc){
        const frag = document.createDocumentFragment();
        if (child.dataset.sc==='for'){
          const list = interp(child.getAttribute('list'), scope)||[]; const as = child.getAttribute('as');
          list.forEach((item,i)=>{ const c = child.content.cloneNode(true); const sc = Object.create(scope); sc[as]=item; sc.index=i; proc(c, sc); frag.appendChild(c); });
        } else if (interp(child.getAttribute('value'), scope)) { const c = child.content.cloneNode(true); proc(c, scope); frag.appendChild(c); }
        child.replaceWith(frag); continue;
      }
      for (const a of Array.from(child.attributes)){
        if (!a.value.includes('{{')) continue;
        const v = interp(a.value, scope);
        if (a.name==='onclick'){ child.removeAttribute('onclick'); if (typeof v==='function') child.addEventListener('click', v); }
        else if (a.name==='onchange' || a.name==='oninput'){ child.removeAttribute(a.name); if (typeof v==='function') child.addEventListener(a.name.slice(2), e=>v(e.target.value, e)); }
        else if (a.name==='value'){ child.removeAttribute('value'); child.value = v==null?'':v; if (child.tagName==='INPUT'||child.tagName==='TEXTAREA') child.setAttribute('value', v==null?'':v); }
        else if (v===false || v==null) child.removeAttribute(a.name);
        else child.setAttribute(a.name, v===true?'true':String(v));
      }
      if (child.tagName==='TEMPLATE') proc(child.content, scope); else proc(child, scope);
    }
  }
  function draw(){ const vals = comp.renderVals(); const c = tpl.content.cloneNode(true); proc(c, vals); root.replaceChildren(c);
    // select values after insertion
  }
  draw(); return props.$preview || {};
};
