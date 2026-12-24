{const q=document.getElementById('q'),rows=[...document.querySelectorAll('.row')],tabs=[...document.querySelectorAll('.tabs button')];let cat='All';
const go=()=>{const w=q.value.toLowerCase().split(/\s+/).filter(Boolean);let n=0;
for(const r of rows){const ok=(cat==='All'?(w.length>0||!r.dataset.pin):r.dataset.cat===cat)&&w.every(x=>r.dataset.text.includes(x));r.hidden=!ok;n+=ok}
document.getElementById('none').hidden=n>0};
q.oninput=go;for(const t of tabs)t.onclick=()=>{cat=t.dataset.cat;tabs.forEach(x=>x.setAttribute('aria-pressed',x===t));go()};go()}
