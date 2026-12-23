// node items_view.cjs out.png cell cols id id ...   (YAW=45 PITCH=40 ZOOM=1) contact sheet via three.js
const http=require('http'),fs=require('fs'),path=require('path'),root=path.resolve(__dirname,'../..')
let pw;for(const p of['playwright','/opt/node22/lib/node_modules/playwright','playwright-core'])try{pw=require(p);break}catch(e){}
const[out,cell,cols,...ids]=process.argv.slice(2),info=JSON.parse(fs.readFileSync(root+'/assets/items/items.json')),E=process.env
const ty={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary'}
const sv=http.createServer((q,r)=>{const f=path.join(root,decodeURI(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':ty[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
const b=await pw.chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('console',m=>m.type()=='error'&&console.log(m.text()));p.on('pageerror',e=>console.log(String(e)))
await p.goto(`http://localhost:${sv.address().port}/tools/blender/items_view.html`);await p.waitForFunction('window.ready')
const L=ids.length?ids:Object.keys(info),im=[]
for(const id of L){const i=info[id.split(/[@:]/)[0]],sz=Math.max(i.w*1.45,i.h*.8+i.d*.75)*.97/(E.ZOOM||1);im.push(await p.evaluate(a=>shot(...a),[id,+cell,+cell,E.FIX?+E.FIX:sz,+(E.YAW||45),+(E.PITCH||40),+(E.CY||i.h*.45)]))}
const q=await b.newPage({viewport:{width:cell*cols,height:100}});await q.setContent(`<body style="margin:0;display:grid;grid-template-columns:repeat(${cols},${cell}px);background:#222">`+L.map((n,i)=>`<div style="position:relative;height:${cell}px"><img src="${im[i]}"><b style="position:absolute;left:6px;top:4px;color:#f6e7c8;font:600 ${Math.max(9,cell/22)}px sans-serif">${E.NOLABEL?'':n}</b></div>`).join(''))
await q.screenshot({path:out,fullPage:true,...(out.endsWith('jpg')?{type:'jpeg',quality:85}:{})});await b.close();sv.close()})
