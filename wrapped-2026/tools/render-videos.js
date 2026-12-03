const {chromium}=require('playwright');const path=require('path');const {spawn}=require('child_process');
(async()=>{const dir=process.argv[2];const only=process.argv[3];const FPS=30;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
await p.goto('file://'+path.join(dir,'wrapped.html'));await p.evaluate(()=>document.fonts.ready);
await p.addStyleTag({content:'body{padding:0!important;gap:0!important;display:block!important}'});
const ids=await p.$$eval('section.slide',s=>s.map(x=>x.id));
for(const [i,id] of ids.entries()){
  if(only&&!only.split(',').includes(id))continue;
  const dur=await p.evaluate(id=>window.T2A.slides[id].dur,id);
  await p.evaluate(id=>{document.querySelectorAll('section.slide').forEach(s=>s.style.display=s.id===id?'block':'none');window.scrollTo(0,0)},id);
  const out=path.join(dir,'videos',String(i+1).padStart(2,'0')+'.mp4');
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  const N=Math.round(dur*FPS);
  for(let f=0;f<N;f++){await p.evaluate(([id,t])=>window.T2A.setT(id,t),[id,f/FPS]);
    const buf=await p.screenshot({type:'jpeg',quality:92});
    if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('done',id,out,N);
}
await b.close();})();
