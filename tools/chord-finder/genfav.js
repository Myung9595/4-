/* build curated "standard" shapes: hand-checked open shapes + E/A-shape barre templates for all 12 roots + chord-dictionary shapes; keep only what the engine itself generates */
const E=require('./engine.js'),fs=require('fs');
const NM=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'];
const OPEN={
 'C':['x32010'],'A':['x02220'],'G':['320003','320033'],'E':['022100'],'D':['xx0232'],
 'Am':['x02210'],'Em':['022000'],'Dm':['xx0231'],
 'C7':['x32310'],'A7':['x02020','x02223'],'G7':['320001'],'E7':['020100','022130'],'D7':['xx0212'],'B7':['x21202'],
 'Am7':['x02010'],'Em7':['022033','020000','022030'],'Dm7':['xx0211'],'Bm7':['x20202'],'F#m7':['2x2220'],'C#m7':['x42100'],
 'Cmaj7':['x32000'],'Amaj7':['x02120'],'Gmaj7':['3x0002'],'Emaj7':['021100'],'Dmaj7':['xx0222'],'Fmaj7':['xx3210'],
 'Asus2':['x02200'],'Asus4':['x02230'],'Dsus2':['xx0230'],'Dsus4':['xx0233'],'Esus4':['022200'],'Gsus4':['3x0013'],'Csus2':['x30033'],'Csus4':['x33011'],
 'Cadd9':['x32033','x32030'],'Gadd9':['300203'],'Eadd9':['024100'],'Fadd9':['xx3213'],'Aadd9':['x02420'],
 'C6':['x32210'],'A6':['x02222'],'D6':['xx0202'],'E6':['022120'],'G6':['320000'],
 'Am6':['x02212'],'Em6':['022020'],'Dm6':['xx0201'],
 'E9':['020102'],'A7sus4':['x02033','x02030'],'E7sus4':['020200'],'D7sus4':['xx0213'],
 'Amadd9':['x02410'],'Emadd9':['024000'],
 'F':['133211','xx3211'],'Bm':['x24432'],'F#m':['244222'],
 'D/F#':['2x0232'],'G/B':['x20003','x20033'],'C/E':['032010'],'C/G':['332010'],'A/C#':['x42220'],'E/G#':['4x2100'],'D/A':['x00232'],'G/D':['xx0003'],'Am/G':['3x2210'],'Am/C':['x32210'],'Dsus4/F#':['2x0233'],'Em/D':['xx0000'],'F/C':['x33211'],'D/C':['x30232'],
 'Bdim':['x2343x'],'Cdim7':['x3424x'],'Bm7b5':['x2323x'],'Am7b5':['x0101x'],
 'Caug':['x32110'],'Eaug':['032110'],
};
const TPL={ // fret offsets from barre fret b, 'x' muted
 E:{'':[0,2,2,1,0,0],m:[0,2,2,0,0,0],'7':[0,2,0,1,0,0],m7:[0,2,0,0,0,0],sus4:[0,2,2,2,0,0],'7sus4':[0,2,0,2,0,0],maj7:[0,'x',1,1,0,'x'],m7b5:[0,'x',0,0,-1,'x'],'6':[0,'x',-1,1,0,'x'],dim7:[0,'x',-1,0,-1,'x']},
 A:{'':['x',0,2,2,2,0],m:['x',0,2,2,1,0],'7':['x',0,2,0,2,0],m7:['x',0,2,0,1,0],maj7:['x',0,2,1,2,0],sus4:['x',0,2,2,3,0],sus2:['x',0,2,2,0,0],'7sus4':['x',0,2,0,3,0],m7b5:['x',0,1,0,1,'x'],dim7:['x',0,1,-1,1,'x'],'6':['x',0,2,2,2,2],m6:['x',0,'x',-1,1,0],'9':['x',0,-1,0,0,'x'],maj9:['x',0,-1,1,0,'x'],m9:['x',0,-2,0,0,'x'],add9:['x',0,-1,-3,0,'x'],aug:['x',0,-1,-2,-2,'x']}
};
const out={},bad=[];const add=(n,s)=>{(out[n]=out[n]||[]).includes(s)||out[n].push(s)};
const check=(n,s)=>{const c=E.parse(n);if(c.err){bad.push(n+' parse');return false}const r=E.voicings(c,{max:999,favs:[s]});if(!r.list.some(v=>v.shape===s)){bad.push(n+' '+s);return false}return true};
for(const [n,arr] of Object.entries(OPEN))for(const s of arr)if(check(n,s))add(n,s);
for(const [shape,tq] of Object.entries(TPL))for(const [q,t] of Object.entries(tq))for(let r=0;r<12;r++){
 const string=shape==='E'?0:1;const base=(r-[4,9][string]+12)%12;const b=base===0?12:base; // root fret on that string (avoid open: open shapes are separate)
 if(b>9)continue;const F=t.map(o=>o==='x'?'x':b+o);if(F.some(f=>f!=='x'&&f<1))continue;
 const s=F.some(f=>f!=='x'&&f>9)?F.join('-'):F.join('');const n=NM[r]+q;if(check(n,s))add(n,s)}
// chord-dictionary shapes
const html=fs.readFileSync(__dirname+'/../../chord-dictionary.html','utf8');const i=html.indexOf('const K=['),j=html.indexOf('];\nconst TN',i);const K=eval(html.slice(i+8,j+1));
const DMAP={};K.forEach(k=>k.P.forEach((p,pi)=>p[1].forEach((c,ci)=>{const id=`t${k.k}-${pi}-${ci}`;if(check(c.n,c.f))add(c.n,c.f);const key=c.n+'|'+c.f;if(!DMAP[key])DMAP[key]={id,where:`${k.k} 키 ${p[0]}`}})));
const total=Object.values(out).reduce((s,a)=>s+a.length,0);
console.log('names',Object.keys(out).length,'shapes',total,'rejected',bad.length);console.log(bad.join('\n'));
fs.writeFileSync(__dirname+'/fav.json',JSON.stringify(out));fs.writeFileSync(__dirname+'/dmap.json',JSON.stringify(DMAP));
