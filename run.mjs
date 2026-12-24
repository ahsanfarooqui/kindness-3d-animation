import p from 'puppeteer-core';import fs from 'fs';import {spawn} from 'child_process';
const [,,mode,...a]=process.argv;
const b=await p.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',protocolTimeout:600000,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--proxy-bypass-list=<-loopback>','--no-proxy-server']});
const g=await b.newPage();let bad=0;g.on('console',m=>{if(!m.text().includes("GPU stall")&&m.type()=='error'||m.type()=='warn')console.log(m.text().slice(0,600))});g.on('pageerror',e=>{bad=1;console.log('ERR',e.message,e.stack?.slice(0,400))});
await g.goto('http://localhost:8123/index.html');for(let i=0;i<600&&!bad&&!await g.evaluate(()=>window.ready);i++)await new Promise(r=>setTimeout(r,200));if(bad){await b.close();process.exit(1)}
const fr=async T=>Buffer.from((await g.evaluate(T=>window.frame(T),T)).split(',')[1],'base64');
if(mode=='still'){const ST=await g.evaluate(()=>window.ST);for(const s of a){const[i,t]=s.split(':');const n=Date.now();fs.writeFileSync(`s_${i}_${(+t).toFixed(1).padStart(4,'0')}.jpg`,await fr(ST[i-1]+ +t));console.log(s,Date.now()-n)}}
else{const[from,to,o]=a;const f=spawn('ffmpeg',`-y -loglevel error -f image2pipe -c:v mjpeg -r 30 -i - -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p -c:v libx264 -preset veryfast -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_${o}`.split(' '),{stdio:['pipe','inherit','inherit']});
for(let i=+from;i<+to;i++){if(!f.stdin.write(await fr(i/30)))await new Promise(r=>f.stdin.once('drain',r));if(i%60==0)console.log(o,i)}f.stdin.end();const c=await new Promise(r=>f.on('close',r));if(c==0)fs.renameSync('tmp_'+o,o);else process.exitCode=1}
await b.close();
