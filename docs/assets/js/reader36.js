/* v3.6: compact memory maps, a single-column navigation rail, private annotations. */
(()=>{
'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const main=$('main');if(!main)return;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const idle=fn=>window.requestIdleCallback?requestIdleCallback(fn,{timeout:600}):setTimeout(fn,40);
const fit=()=>window.__mmFit?.();
function filterMap(m){const term=$('.mm-find',m).value.trim().toLowerCase(),pane=$('.mm-p:not([hidden])',m);if(!pane)return;
 const tiles=$$('.mt,.mm-kw',pane);let shown=0;
 for(const t of tiles){const hide=!!term&&!((t.title||'')+' '+t.textContent).toLowerCase().includes(term);t.classList.toggle('mm-filtered',hide);if(!hide)shown++}
 $$('.mm-gd,.mm-band',pane).forEach(g=>{g.hidden=!!term&&!$('.mt:not(.mm-filtered),.mm-kw:not(.mm-filtered)',g);if(term&&g.tagName==='DETAILS')g.open=true});
 $('.mm-count',m).textContent=shown+' / '+tiles.length;
}
$$('.mm').forEach(m=>{let tm;$('.mm-find',m).oninput=()=>{clearTimeout(tm);tm=setTimeout(()=>filterMap(m),100)};
 $('.mm-density',m).onclick=e=>{const on=m.classList.toggle('roomy');e.currentTarget.setAttribute('aria-pressed',String(on));e.currentTarget.textContent=on?'紧凑':'舒展';fit()};
 m.addEventListener('click',e=>{if(e.target.closest('.mm-tab')){filterMap(m);requestAnimationFrame(fit)}});
 const preview=e=>{const a=e.target.closest('.mt,.mm-kw');if(!a)return;const t=a.title||a.textContent;$('.mm-preview',m).innerHTML='<span>⌖ '+esc(t.trim())+'</span>';};
 m.addEventListener('pointerover',preview,{passive:true});m.addEventListener('focusin',preview);
 filterMap(m);
});
const path={home:'M3 10 12 3l9 7M6 9v11h12V9M10 20v-7h4v7',toc:'M4 5h16M4 12h16M4 19h16',back:'m14 5-7 7 7 7',fwd:'m10 5 7 7-7 7',top:'M5 4h14M12 21V7m-6 6 6-6 6 6',bottom:'M5 20h14M12 3v14m-6-6 6 6 6-6',notes:'M4 5h11M4 11h8M4 17h5m5 3 2-6 5-5-3-3-5 5-1 6Z'};
const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+path[k]+'"/></svg>';
const fab=$('.fab'),keys=$('.fab-items');if(keys){$$('.fab-b',keys).forEach(b=>{const k=b.dataset.act||'home';if(path[k])b.innerHTML=icon(k)});
 const nb=document.createElement('button');nb.type='button';nb.className='fab-b';nb.setAttribute('aria-label','我的笔记');nb.title='我的笔记';nb.innerHTML=icon('notes');nb.onclick=()=>openNotes();keys.append(nb);
 const toggle=$('.fab-main');toggle.setAttribute('aria-label','展开或淡化快捷导航');}
const store='wsg_notes_v1',page=location.pathname.split('/').pop()||'index.html',styles={key:'重点',why:'因果',contrast:'辨析',apply:'应用'};
const valid=n=>n&&typeof n.id==='string'&&n.id.length<90&&typeof n.page==='string'&&/^[\w-]+\.html$/.test(n.page)&&typeof n.quote==='string'&&n.quote.length>0&&n.quote.length<=1600&&typeof n.hash==='string'&&n.hash.length<50&&Number.isInteger(n.start)&&n.start>=0&&Number.isInteger(n.end)&&n.end>n.start&&Object.hasOwn(styles,n.style);
let notes=[];try{notes=JSON.parse(localStorage.getItem(store)||'[]').filter(valid).slice(0,1500)}catch{}
let pending=null,deleted=null,selectedStyle='key';
const hash=t=>{let h=2166136261;for(let i=0;i<t.length;i++){h^=t.charCodeAt(i);h=Math.imul(h,16777619)}return(h>>>0).toString(36)};
const byHash=new Map();const paragraphs=()=>$$('p,.src,.ansbody,.a',main).filter(e=>!e.closest('.mm,#notes,.vpop,.note36-panel'));
function indexBlocks(){byHash.clear();for(const e of paragraphs()){const h=hash(e.textContent);if(!byHash.has(h))byHash.set(h,e)}}
const can=!!(window.CSS?.highlights&&window.Highlight);
function range(e,start,end){const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n,p=0,a,b;while(n=w.nextNode()){let z=n.textContent.length;if(!a&&start>=p&&start<p+z)a=[n,start-p];if(end>p&&end<=p+z){b=[n,end-p];break}p+=z}if(!a||!b)return null;const r=document.createRange();r.setStart(...a);r.setEnd(...b);return r}
function draw(){indexBlocks();if(!can)return;const groups=Object.fromEntries(Object.keys(styles).map(k=>[k,[]]));
 for(const n of notes){if(n.page!==page)continue;const e=byHash.get(n.hash);if(!e)continue;let start=n.start;if(e.textContent.slice(start,n.end)!==n.quote){start=e.textContent.indexOf(n.quote);if(start<0)continue}const r=range(e,start,start+n.quote.length);if(r)groups[n.style].push(r)}
 for(const k in groups)CSS.highlights.set('wsg-'+k,new Highlight(...groups[k]));
}
const toolbar=document.createElement('div');toolbar.className='note36-toolbar';toolbar.hidden=true;toolbar.setAttribute('role','toolbar');toolbar.setAttribute('aria-label','摘录标记');
toolbar.innerHTML=Object.entries(styles).map(([k,t])=>'<button type="button" data-mark="'+k+'">'+({key:'▧',why:'━',contrast:'┄',apply:'▰'}[k])+' '+t+'</button>').join('')+'<button type="button" data-memo>✎ 笔记</button><button type="button" data-cancel aria-label="取消标记">×</button>';document.body.append(toolbar);
const panel=document.createElement('aside');panel.className='note36-panel';panel.hidden=true;panel.setAttribute('role','dialog');panel.setAttribute('aria-label','我的阅读摘录');
panel.innerHTML='<div class="note36-head"><h3>✎ 我的摘录</h3><button type="button" id="n36close" aria-label="关闭笔记">×</button></div><div class="note36-body"><div id="n36draft" hidden><blockquote id="n36quote"></blockquote><label>为什么值得记住？<textarea id="n36memo" maxlength="2000"></textarea></label><button type="button" id="n36save">保存摘录与笔记</button></div><label>筛选<input type="search" id="n36search" placeholder="摘录、心得或关键字"></label><div class="note36-tools"><select id="n36kind" aria-label="标记类别"><option value="">全部标记</option>'+Object.entries(styles).map(([k,t])=>'<option value="'+k+'">'+t+'</option>').join('')+'</select><button type="button" id="n36export">↓ 备份</button><button type="button" id="n36import">↑ 恢复</button><input type="file" id="n36file" accept=".json,application/json" hidden></div><p id="n36status" role="status"></p><div id="n36list"></div><button type="button" id="n36undo" hidden>撤销移除</button><p class="note36-local">只保存在此浏览器；跨设备或域名使用备份文件迁移。正文文字不变，标记只增加视觉样式。</p></div>';document.body.append(panel);
function save(){try{localStorage.setItem(store,JSON.stringify(notes));return true}catch{$('#n36status').textContent='无法保存到浏览器，请先备份。';return false}}
function list(){const q=$('#n36search').value.trim().toLowerCase(),k=$('#n36kind').value,visible=notes.filter(n=>(!k||n.style===k)&&(!q||(n.quote+' '+n.memo).toLowerCase().includes(q)));
 $('#n36status').textContent=visible.length+' 条摘录'+(can?'':' · 此浏览器只显示摘录卡片');
 $('#n36list').innerHTML=visible.slice().reverse().map(n=>'<article class="n36-item" data-kind="'+n.style+'"><blockquote>'+esc(n.quote)+'</blockquote>'+(n.memo?'<p>'+esc(n.memo)+'</p>':'')+'<small>'+styles[n.style]+' · '+esc(n.page)+'</small><div><button type="button" data-n36-go="'+esc(n.id)+'">定位</button><button type="button" data-n36-del="'+esc(n.id)+'">移除</button></div></article>').join('');
}
function openNotes(draft=false){panel.hidden=false;$('#n36draft').hidden=!draft;if(draft&&pending){$('#n36quote').textContent=pending.quote;$('#n36memo').value='';$('#n36memo').focus()}list()}
function capture(){const s=getSelection();if(!s||s.isCollapsed||!s.rangeCount||s.toString().trim().length<2||s.toString().length>1600){toolbar.hidden=true;return}
 const r=s.getRangeAt(0),el=n=>n.nodeType===1?n:n.parentElement,a=el(r.startContainer).closest('p,.src,.ansbody,.a'),b=el(r.endContainer).closest('p,.src,.ansbody,.a');
 if(!a||a!==b||!main.contains(a)||a.closest('.mm,#notes')){toolbar.hidden=true;return}
 const pre=document.createRange();pre.selectNodeContents(a);pre.setEnd(r.startContainer,r.startOffset);const start=pre.toString().length;
 pending={page,hash:hash(a.textContent),owner:a.closest('[id]')?.id||'',start,end:start+r.toString().length,quote:r.toString()};toolbar.hidden=false;
}
function add(style,memo=''){if(!pending)return;const old=notes;notes=[...notes,{...pending,id:'n'+Date.now().toString(36)+Math.random().toString(36).slice(2,7),style,memo}].slice(-1500);if(!save()){notes=old;return}
 toolbar.hidden=true;$('#n36draft').hidden=true;getSelection()?.removeAllRanges();pending=null;draw();list();
}
let t;document.addEventListener('pointerup',e=>{if(e.target.closest('.note36-toolbar,.note36-panel'))return;clearTimeout(t);t=setTimeout(capture,60)});
document.addEventListener('keyup',e=>{if(e.key==='Shift'||e.key.startsWith('Arrow'))capture()});toolbar.addEventListener('mousedown',e=>e.preventDefault());
toolbar.onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.mark){selectedStyle=b.dataset.mark;add(selectedStyle)}else if(b.hasAttribute('data-memo')){toolbar.hidden=true;openNotes(true)}else{toolbar.hidden=true;pending=null;getSelection()?.removeAllRanges()}};
$('#n36close').onclick=()=>panel.hidden=true;$('#n36save').onclick=()=>add(selectedStyle,$('#n36memo').value.trim());$('#n36search').oninput=list;$('#n36kind').onchange=list;
$('#n36list').onclick=e=>{const d=e.target.closest('[data-n36-del]'),g=e.target.closest('[data-n36-go]');if(d){deleted=notes.find(n=>n.id===d.dataset.n36Del);notes=notes.filter(n=>n!==deleted);save();draw();list();$('#n36undo').hidden=false}if(g){const n=notes.find(n=>n.id===g.dataset.n36Go);if(!n)return;if(n.page!==page){sessionStorage.setItem('wsg_note_target',n.id);location.href=n.page;return}
 const target=window.__findId?.(n.owner);indexBlocks();const el=byHash.get(n.hash)||target;if(!el){$('#n36status').textContent='原段落未找到，摘录仍保留。';return}panel.hidden=true;let d=el.closest('details');while(d){d.open=true;d=d.parentElement.closest('details')}window.__goTo?window.__goTo(el,false):el.scrollIntoView({block:'center'});draw()}};
$('#n36undo').onclick=()=>{if(deleted){notes.push(deleted);deleted=null;save();draw();list()}$('#n36undo').hidden=true};
$('#n36export').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify({format:'WSG-notes-1',notes},null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='GROKstudy-notes.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
$('#n36import').onclick=()=>$('#n36file').click();$('#n36file').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;if(f.size>3e6)throw Error();const d=JSON.parse(await f.text());if(d.format!=='WSG-notes-1'||!Array.isArray(d.notes))throw Error();const ids=new Set(notes.map(n=>n.id));notes=[...notes,...d.notes.filter(valid).filter(n=>!ids.has(n.id)).map(n=>({...n,memo:String(n.memo||'').slice(0,2000),owner:String(n.owner||'').slice(0,150)}))].slice(-1500);save();draw();list()}catch{$('#n36status').textContent='无法识别备份，请选择本站导出的JSON。'}finally{e.target.value=''}};
document.addEventListener('keydown',e=>{if(e.key==='Escape'){panel.hidden=true;toolbar.hidden=true}});
let queued=false;const later=()=>{if(!notes.some(n=>n.page===page)||queued)return;queued=true;idle(()=>{queued=false;draw()})};
new MutationObserver(later).observe(main,{childList:true,subtree:true});idle(draw);
try{const target=sessionStorage.getItem('wsg_note_target');if(target){sessionStorage.removeItem('wsg_note_target');openNotes();$('#n36search').value=notes.find(n=>n.id===target)?.quote.slice(0,20)||'';list()}}catch{}
})();
/* Suspend actual media when it leaves the reading viewport or the app is hidden. */
(()=>{const videos=[...document.querySelectorAll('video')];if(!videos.length)return;
const observer=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)e.target.pause()}));videos.forEach(v=>observer.observe(v));
document.addEventListener('visibilitychange',()=>{if(document.hidden)videos.forEach(v=>v.pause())});
})();
