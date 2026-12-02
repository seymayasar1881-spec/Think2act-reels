const {chromium}=require('playwright');const path=require('path');
(async()=>{const dir=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1500},deviceScaleFactor:1});
await p.goto('file://'+path.join(dir,'wrapped.html'));await p.waitForLoadState('networkidle');await p.evaluate(()=>document.fonts.ready);
const ids=await p.$$eval('section.slide',s=>s.map(x=>x.id));
for(const [i,id] of ids.entries()){await p.locator('#'+id).screenshot({path:path.join(dir,'posts',String(i+1).padStart(2,'0')+'.png')});}
// overflow check
const ov=await p.$$eval('section.slide *',els=>els.filter(e=>{const s=e.closest('section').getBoundingClientRect();const r=e.getBoundingClientRect();return r.width>0&&!e.classList.contains('blob')&&!e.classList.contains('ring')&&(r.right>s.right+1||r.left<s.left-1||r.bottom>s.bottom+1)}).map(e=>e.closest('section').id+' '+e.className+' '+e.tagName));
console.log('overflow:',ov.slice(0,20));await b.close();})();
