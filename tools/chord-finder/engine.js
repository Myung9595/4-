/* chord finder engine prototype: parse -> pitch set -> generate & rank guitar voicings */
const E={};
const NOTE={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
const SHARP=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],FLAT=['C','D♭','D','E♭','E','F','G♭','G','A♭','A','B♭','B'];
/* quality table: canonical, aliases, required intervals, optional intervals, label */
const Q=[
 ['',['','M','maj','major'],[0,4],[7],'메이저'],
 ['m',['m','min','mi','-','minor'],[0,3],[7],'마이너'],
 ['5',['5','power'],[0,7],[],'파워 코드'],
 ['sus4',['sus4','sus'],[0,5],[7],'서스4'],
 ['sus2',['sus2'],[0,2],[7],'서스2'],
 ['add9',['add9','add2','2'],[0,4,2],[7],'애드9'],
 ['madd9',['madd9','m(add9)','madd2','m2'],[0,3,2],[7],'마이너 애드9'],
 ['6',['6'],[0,4,9],[7],'식스'],
 ['m6',['m6','min6','-6'],[0,3,9],[7],'마이너 식스'],
 ['6/9',['6/9','69','6add9'],[0,4,9,2],[7],'식스 나인'],
 ['7',['7','dom7'],[0,4,10],[7],'세븐'],
 ['maj7',['maj7','M7','ma7','△7','Δ7','△','Δ','j7'],[0,4,11],[7],'메이저 세븐'],
 ['m7',['m7','min7','mi7','-7'],[0,3,10],[7],'마이너 세븐'],
 ['mmaj7',['mmaj7','m(maj7)','mM7','m△7','-maj7','minmaj7'],[0,3,11],[7],'마이너 메이저 세븐'],
 ['7sus4',['7sus4','7sus','sus47'],[0,5,10],[7],'세븐 서스4'],
 ['7sus2',['7sus2'],[0,2,10],[7],'세븐 서스2'],
 ['m7b5',['m7b5','m7(b5)','ø','ø7','m7-5','-7b5'],[0,3,6,10],[],'하프 디미니시'],
 ['dim',['dim','°','o','mb5'],[0,3,6],[],'디미니시'],
 ['dim7',['dim7','°7','o7'],[0,3,6,9],[],'디미니시 세븐'],
 ['aug',['aug','+','#5','+5'],[0,4,8],[],'오그멘티드'],
 ['7#5',['7#5','aug7','+7','7+5','7(#5)'],[0,4,8,10],[],'세븐 샵5'],
 ['7b5',['7b5','7(b5)','7-5'],[0,4,6,10],[],'세븐 플랫5'],
 ['9',['9','7(9)','dom9'],[0,4,10,2],[7],'나인'],
 ['maj9',['maj9','M9','△9','maj7(9)'],[0,4,11,2],[7],'메이저 나인'],
 ['m9',['m9','min9','-9','m7(9)'],[0,3,10,2],[7],'마이너 나인'],
 ['7b9',['7b9','7(b9)'],[0,4,10,1],[7],'세븐 플랫9'],
 ['7#9',['7#9','7(#9)'],[0,4,10,3],[7],'세븐 샵9'],
 ['add11',['add11','add4'],[0,4,5],[7],'애드11'],
 ['11',['11','7(11)'],[0,10,5],[7,2],'일레븐'],
 ['m11',['m11','min11','-11','m7(11)'],[0,3,10,5],[7,2],'마이너 일레븐'],
 ['maj7#11',['maj7#11','M7#11','maj7(#11)'],[0,4,11,6],[7],'메이저 세븐 샵11'],
 ['13',['13','7(13)'],[0,4,10,9],[7,2],'서틴'],
 ['m7add11',['m7add11','m7add4'],[0,3,10,5],[7],'마이너 세븐 애드11'],
];
const AL={};Q.forEach(q=>q[1].forEach(a=>{if(!(a.toLowerCase() in AL)||a===a.toLowerCase())AL[a]=q}));
E.Q=Q;
function normQ(s){return s.replace(/\s/g,'').replace(/[()]/g,m=>m).replace(/♯/g,'#').replace(/♭/g,'b')}
function findQ(s){ // case-sensitive first (M7 vs m7), then insensitive for words
 if(s in AL)return AL[s];
 const noPar=s.replace(/[()]/g,'');if(noPar in AL)return AL[noPar];
 const lo=noPar.toLowerCase();for(const q of Q)for(const a of q[1])if(a.length>1&&a.toLowerCase()===lo&&!/^M/.test(a))return q;
 return null}
E.parse=function(input){let s=input.trim().replace(/♯/g,'#').replace(/♭/g,'b').replace(/\s+/g,'');
 const m=s.match(/^([A-Ga-g])([#b]?)(.*)$/);if(!m)return {err:'코드 이름은 A~G로 시작해야 해요'};
 const L=m[1].toUpperCase();let r=(NOTE[L]+(m[2]==='#'?1:m[2]==='b'?-1:0)+12)%12;const flat=m[2]==='b'||(m[2]===''&&'F'===L);
 let rest=m[3],bass=null,bn=null;
 const sl=rest.match(/^(.*)\/([A-Ga-g])([#b]?)$/);
 if(sl&&!/^6$/.test(sl[1])){rest=sl[1];const B=sl[2].toUpperCase();bass=(NOTE[B]+(sl[3]==='#'?1:sl[3]==='b'?-1:0)+12)%12;bn=B+(sl[3]==='#'?'#':sl[3]==='b'?'♭':'')}
 const q=findQ(rest);if(!q)return {err:`"${rest}" 종류는 아직 몰라요`};
 const rn=L+(m[2]==='#'?'#':m[2]==='b'?'♭':'');
 const tones=[...new Set([...q[2],...q[3]].map(i=>(i+r)%12))];if(bass!==null&&!tones.includes(bass))tones.push(bass);
 return {root:r,rn,q:q[0],qname:q[4],name:rn+q[0]+(bn?'/'+bn:''),req:q[2].map(i=>(i+r)%12),opt:q[3].map(i=>(i+r)%12),ints:[...q[2],...q[3]],tones,bass:bass===null?r:bass,slash:bass!==null,bn,flat:m[2]==='b'}};
const TUNE=[40,45,50,55,59,64];
/* fingering: returns {fingers:[..], barre:{fr,a,b}|null, n} or null if unplayable */
function finger(F){const idx=F.map((f,i)=>[f,i]).filter(([f])=>f>0);if(!idx.length)return {fingers:F.map(()=>0),barre:null,n:0,b2:false};
 const mn=Math.min(...idx.map(x=>x[0]));let barre=null,rest=idx;const fingers=F.map(()=>0);
 const atM=idx.filter(x=>x[0]===mn),topBar=idx.length<=4&&atM.length>=2&&Math.max(...atM.map(x=>x[1]))===5&&Math.max(...atM.map(x=>x[1]))-Math.min(...atM.map(x=>x[1]))+1===atM.length&&(()=>{const a=Math.min(...atM.map(x=>x[1]));for(let i=a;i<=5;i++)if(F[i]<mn)return false;return true})();
 if(idx.length>4&&atM.length>=2||topBar){const atMin=atM;
  const a=Math.min(...atMin.map(x=>x[1])),b=Math.max(...atMin.map(x=>x[1]));
  for(let i=a;i<=b;i++)if(F[i]<mn)return null;
  barre={fr:mn,a,b};atMin.forEach(([f,i])=>fingers[i]=1);rest=idx.filter(x=>x[0]>mn)}
 // second mini-barre: 2+ notes on the same fret, adjacent strings, highest fret group (A-shape ring barre)
 let b2=false;const groups={};rest.forEach(([f,i])=>(groups[f]=groups[f]||[]).push(i));
 let units=rest.map(x=>[x]);
 if(rest.length>(barre?3:4)){const fs=Object.keys(groups).map(Number).sort((x,y)=>y-x);const g=groups[fs[0]];
  if(g.length>=2&&Math.max(...g)-Math.min(...g)===g.length-1){b2=true;units=[...rest.filter(x=>x[0]!==fs[0]).map(x=>[x]),g.map(i=>[fs[0],i])]}}
 if(units.length>(barre?3:4))return null;
 units.sort((p,q)=>p[0][0]-q[0][0]||p[0][1]-q[0][1]);const start=barre?2:1;
 const assign=byFret=>{let next=start;const out=[];for(const u of units){let want=byFret?1+(u[0][0]-mn):next;want=Math.max(want,next);if(want>4)return null;out.push(want);next=want+1}return out};
 const fs=assign(true)||assign(false);if(!fs)return null;units.forEach((u,k)=>u.forEach(([,i])=>fingers[i]=fs[k]));
 return {fingers,barre,n:(barre?1:0)+units.length,b2}}
E.finger=finger;
E.voicings=function(c,{max=8,favs=[]}={}){const set=new Set(c.tones),out=[];
 for(let s=0;s<=12;s++){const opts=TUNE.map(t=>{const o=[-1];if(set.has(t%12)&&s<=4)o.push(0);for(let f=Math.max(1,s);f<=s+3;f++)if(set.has((t+f)%12))o.push(f);return o});
  const F=[0,0,0,0,0,0];
  (function rec(i){if(i<6){for(const f of opts[i]){F[i]=f;rec(i+1)}return}
   const snd=F.map((f,i)=>f<0?null:(TUNE[i]+f)%12),cnt=snd.filter(x=>x!==null).length;if(cnt<4)return;
   const first=F.findIndex(f=>f>=0),last=5-[...F].reverse().findIndex(f=>f>=0);
   let inner=0;for(let i=first;i<=last;i++)if(F[i]<0)inner++;if(inner>1)return;
   if(snd[first]!==c.bass)return;
   const pcs=new Set(snd.filter(x=>x!==null));for(const r of c.req)if(!pcs.has(r))return;
   if(c.slash&&!pcs.has(c.root))return;
   const fr=F.filter(f=>f>0);const mn=fr.length?Math.min(...fr):0,mx=fr.length?Math.max(...fr):0;if(mx-mn>3)return;
   if(fr.length&&F.some(f=>f===0)&&mn>5)return;
   const fg=finger(F);if(!fg)return;
   const key=F.join(',');if(out.some(v=>v.key===key))return;
   const opens=F.filter(f=>f===0).length,lowM=first,topM=5-last;
   const fullBar=fg.barre&&fg.barre.b-fg.barre.a>=3;
   let sc=(mn>3?(mn-3)*0.8:0)+fg.n*0.5+(fullBar?1.5:fg.barre?0.8:0)+(fg.b2?0.6:0)+inner*1.5+topM*1.3+lowM*0.25+(mx-mn>=3?1:0)-cnt*0.3-(mn<=3?opens*0.15:0);
   if(c.opt.length&&c.opt.some(o=>!pcs.has(o)))sc+=0.3;
   for(let i=1;i<5;i++)if(F[i]===0&&F[i-1]>0&&F[i+1]>0&&Math.max(F[i-1],F[i+1])>=3)sc+=1;
   const shape=F.some(f=>f>9)?F.map(f=>f<0?'x':f).join('-'):F.map(f=>f<0?'x':f).join('');const fav=favs.includes(shape);if(fav)sc-=5;
   out.push({key,shape,F:F.slice(),fg,sc,mn,mx,fav,lv:fullBar||mn>=5?3:(fg.n>=4||fg.barre||fg.b2||inner||mx>=5||mx-mn>=3?2:1)})})(0)}
 out.sort((a,b)=>a.sc-b.sc);
 // diversity: best 4 overall, then the best of each other neck zone
 const zone=v=>v.mn<=3?0:v.mn<=6?1:v.mn<=9?2:3;const pick=out.slice(0,4);
 for(const z of [0,1,2,3]){if(pick.length>=max)break;if(pick.some(p=>zone(p)===z))continue;const v=out.find(o=>zone(o)===z);if(v)pick.push(v)}
 for(const v of out){if(pick.length>=max)break;if(!pick.includes(v))pick.push(v)}
 pick.sort((a,b)=>a.sc-b.sc);
 return {all:out.length,list:pick}};
E.name=(pc,flat)=>(flat?FLAT:SHARP)[pc];
module.exports=E;
