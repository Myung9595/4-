const fs=require('fs');
let t=fs.readFileSync(__dirname+'/template.html','utf8');
const eng=fs.readFileSync(__dirname+'/engine.js','utf8').replace(/module\.exports=E;?\s*$/,'');
const fav=fs.readFileSync(__dirname+'/fav.json','utf8').trim(),dm=fs.readFileSync(__dirname+'/dmap.json','utf8').trim();
t=t.replace('/*ENGINE*/',()=>eng).replace('/*FAV*/{}',()=>fav).replace('/*DMAP*/{}',()=>dm);
fs.writeFileSync(__dirname+'/../../chord-finder.html',t);console.log('bytes',t.length);
