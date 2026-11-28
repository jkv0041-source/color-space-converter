const XYZ=[[.4124564,.3575761,.1804375],[.2126729,.7151522,.072175],[.0193339,.119192,.9503041]],
YIQ=[[.299,.587,.114],[.595716,-.274453,-.321263],[.211456,-.522591,.311135]],
YCC=[[.299,.587,.114],[-.168736,-.331264,.5],[.5,-.418688,-.081312]];
const mul=(M,v)=>M.map(r=>r[0]*v[0]+r[1]*v[1]+r[2]*v[2]);
function inv([[a,b,c],[d,e,f],[g,h,i]]){const A=e*i-f*h,B=f*g-d*i,C=d*h-e*g,D=a*A+b*B+c*C;return[[A/D,(c*h-b*i)/D,(b*f-c*e)/D],[B/D,(a*i-c*g)/D,(c*d-a*f)/D],[C/D,(b*g-a*h)/D,(a*e-b*d)/D]]}
const lin=v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4, gam=v=>v<=.0031308?v*12.92:1.055*v**(1/2.4)-.055;
const iY=inv(YIQ),iC=inv(YCC),iX=inv(XYZ);
const S=[
{n:'YIQ',M:YIQ,c:['Y','I','Q'],lo:[0,-.5957,-.5226],hi:[1,.5957,.5226],note:'v = M × RGB',f:v=>mul(YIQ,v),b:v=>mul(iY,v)},
{n:'YCbCr',M:YCC,c:['Y','Cb','Cr'],lo:[0,0,0],hi:[1,1,1],note:'v = M × RGB + (0, 0.5, 0.5). Full-range BT.601.',f:v=>mul(YCC,v).map((x,k)=>x+(k?.5:0)),b:v=>mul(iC,[v[0],v[1]-.5,v[2]-.5])},
{n:'XYZ',M:XYZ,c:['X','Y','Z'],lo:[0,0,0],hi:[.95047,1,1.08883],note:'Remove sRGB gamma (not linear), then v = M × linear RGB. D65 white.',f:v=>mul(XYZ,v.map(lin)),b:v=>mul(iX,v).map(x=>gam(Math.max(x,0)))}];
const $=id=>document.getElementById(id), ids=['r','g','b'];
let latest=0;
async function show(rgb){
 const id=++latest;let py=null;
 if(location.protocol.startsWith('http')){try{const res=await fetch(`api/convert?r=${rgb[0]}&g=${rgb[1]}&b=${rgb[2]}`);if(res.ok)py=await res.json()}catch(e){}}
 if(id!==latest)return;
 $('engine').textContent=py?'Color values calculated by: Python':'Color values calculated by: JavaScript';
 $('cards').innerHTML=S.map(s=>{const key=s.n.toLowerCase(),v=py?py[key].values:s.f(rgb.map(x=>x/255)),back=py?py[key].back:s.b(v).map(x=>Math.round(Math.min(1,Math.max(0,x))*255));
 return `<div class="card"><h3>${s.n}</h3><div class="val">${v.map((x,k)=>s.c[k].padEnd(3)+((Math.round(x*1e4)/1e4)+0).toFixed(4)).join('\n')}</div><pre>M =\n${s.M.map(r=>r.map(x=>x.toFixed(4).padStart(8)).join(' ')).join('\n')}</pre><p>${s.note}</p><p>Back to RGB: ${back.join(', ')}</p></div>`}).join('')}
function setAll(a){ids.forEach((i,k)=>$(i).value=a[k]);$('pick').value='#'+a.map(x=>x.toString(16).padStart(2,'0')).join('');$('err').textContent='';show(a)}
$('pick').addEventListener('input',e=>setAll([1,3,5].map(i=>parseInt(e.target.value.slice(i,i+2),16))));
ids.forEach(i=>$(i).addEventListener('input',()=>{const t=ids.map(j=>$(j).value),a=t.map(Number);
 if(t.every(x=>x!=='')&&a.every(x=>Number.isInteger(x)&&x>=0&&x<=255))setAll(a);else{$('err').textContent='Enter whole numbers from 0 to 255. Results show the last valid color.'}}));
setAll([255,165,0]);
function canvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function convert(){const src=$('in'),w=src.width,h=src.height,d=src.getContext('2d').getImageData(0,0,w,h).data;$('out').innerHTML='';
 for(const s of S){const cs=[0,1,2,3].map(()=>canvas(w,h)),px=cs.map(()=>new ImageData(w,h));
  for(let p=0;p<d.length;p+=4){const v=s.f([d[p]/255,d[p+1]/255,d[p+2]/255]),back=s.b(v);
   for(let k=0;k<3;k++){const g=(v[k]-s.lo[k])/(s.hi[k]-s.lo[k])*255;px[k].data.set([g,g,g,255],p);px[3].data[p+k]=back[k]*255}px[3].data[p+3]=255}
  const t=document.createElement('h3');t.textContent=s.n;const grid=document.createElement('div');grid.className='grid chan';const last=document.createElement('div');last.className='grid';
  cs.forEach((c,k)=>{c.getContext('2d').putImageData(px[k],0,0);const f=document.createElement('figure'),cap=document.createElement('figcaption');cap.textContent=k<3?s.c[k]+' channel':'Rebuilt RGB';const btn=document.createElement('button');btn.type='button';btn.textContent='Download PNG';const name=s.n.toLowerCase()+'_'+(k<3?s.c[k]:'back_to_rgb')+'.png';btn.onclick=()=>c.toBlob(blob=>{const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)});f.append(c,cap,btn);(k<3?grid:last).append(f)});
  last.style.marginBottom='24px';$('out').append(t,grid,last)}}
function draw(img,w,h){const c=$('in'),k=Math.min(1,600/Math.max(w,h));c.width=Math.max(1,Math.round(w*k));c.height=Math.max(1,Math.round(h*k));const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);if(img)x.drawImage(img,0,0,c.width,c.height)}
(function sample(){draw(null,480,320);const x=$('in').getContext('2d');['#f00','#ffa500','#ff0','#00b400','#00f','#800080'].forEach((c,i)=>{x.fillStyle=c;x.fillRect(i*80,0,80,240)});for(let i=0;i<480;i++){const g=Math.round(i*255/479);x.fillStyle=`rgb(${g},${g},${g})`;x.fillRect(i,240,1,80)}convert()})();
$('file').addEventListener('change',e=>{const f=e.target.files[0];if(!f)return;const url=URL.createObjectURL(f),img=new Image();
 img.onload=()=>{$('ferr').textContent='';draw(img,img.width,img.height);$('incap').textContent='Input (your image)';convert();URL.revokeObjectURL(url)};
 img.onerror=()=>{$('ferr').textContent='This file could not be opened. Try a PNG or JPG.';URL.revokeObjectURL(url)};img.src=url});
