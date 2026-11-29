# shared icon-memory-map checker (v3.5): every map x every mode
MMJS='''async(opts)=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));const out=[];const top=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--top-h'))||58;
 const settle=async()=>{await sl(160);const as=document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.closest&&a.effect.target.closest('.mm'));await Promise.race([Promise.all(as.map(a=>a.finished.catch(()=>0))),sl(2500)]);await sl(40)};
 for(const m of document.querySelectorAll('.mm')){
  if(opts&&opts.only&&![...m.querySelectorAll('.mm-tab')].some(b=>opts.only.includes(b.dataset.pane)))continue;
  m.scrollIntoView({block:'start',behavior:'instant'});scrollBy({top:-(top+6),behavior:'instant'});await sl(80);
  for(const b of m.querySelectorAll('.mm-tab')){
   if(opts&&opts.only&&!opts.only.includes(b.dataset.pane))continue;
   b.click();await settle();
   const p=m.querySelector('.mm-p:not([hidden])');const r={map:m.dataset.mm,mode:b.dataset.pane,o:[]};
   if(!p||p.dataset.pane!==b.dataset.pane){r.o.push('pane-not-shown');out.push(r);continue}
   if(b.getAttribute('aria-selected')!=='true')r.o.push('aria');
   if(opts&&opts.grp){for(const d of p.querySelectorAll('details'))d.open=true;await settle()}
   const mr=m.getBoundingClientRect(),pr=p.getBoundingClientRect();
   r.cardH=Math.round(mr.height);r.vh=innerHeight;r.oneScreen=mr.height<=innerHeight-top+1;r.paneFit=p.scrollHeight<=p.clientHeight+1;
   const tiles=[...p.querySelectorAll('.mt,.mm-kw,.mm-gd>summary')];r.n=tiles.length;if(!tiles.length)r.o.push('no-tiles');
   if(p.scrollWidth>p.clientWidth+1)r.o.push('pane-hscroll '+(p.scrollWidth-p.clientWidth));
   if(mr.right>document.documentElement.clientWidth+1||mr.left<-1)r.o.push('card-out');
   let clip=0,out_=0,hid=0;const rs=[];
   for(const t of tiles){if(t.matches('.mt')&&t.closest('details:not([open])'))continue;const tr=t.getBoundingClientRect();if(!tr.width||!tr.height){hid++;continue}
    if(tr.left<pr.left-2||tr.right>pr.right+2)out_++;
    if(t.scrollWidth>t.clientWidth+1)clip++;
    for(const e of t.querySelectorAll('small,span,b'))if(e.scrollWidth>e.clientWidth+1||(e.getClientRects().length&&e.scrollHeight>e.clientHeight+2))clip++;
    if(parseFloat(getComputedStyle(t).opacity)<0.99)hid++;
    rs.push(tr)}
   let ov=0;for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++){const a=rs[i],c=rs[j];const x=Math.min(a.right,c.right)-Math.max(a.left,c.left),y=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);if(x>1&&y>1)ov++}
   if(clip)r.o.push('clipped '+clip);if(ov)r.o.push('overlap '+ov);if(out_)r.o.push('tile-out '+out_);if(hid)r.o.push('hidden/transparent '+hid);
   // legend + header must not overflow the card
   for(const e of m.querySelectorAll('.mm-h,.mm-st,.mm-tabs')){if(e.scrollWidth>e.clientWidth+1)r.o.push('hdr-overflow '+e.className)}
   out.push(r)}
  m.querySelector('.mm-tab').click();await sl(50)}
 return out}'''
