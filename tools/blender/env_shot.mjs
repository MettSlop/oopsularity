// node env_shot.mjs <id> <out.jpg> [query] [WxH]   renders the exported glb in real three.js
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const {chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright'); const root=path.resolve(import.meta.dirname,'../..');
const [id,out,query='',size='1100x900']=process.argv.slice(2),[width,height]=size.split('x').map(Number);
const mt={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const srv=http.createServer((q,s)=>{const f=path.join(root,decodeURI(q.url.split('?')[0]));fs.readFile(f,(e,b)=>{s.writeHead(e?404:200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});s.end(b)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width,height}});
p.on('pageerror',e=>console.log('ERR',e.message)); p.on('console',m=>console.log(m.text().slice(0,200)));
await p.goto(`http://localhost:${srv.address().port}/tools/blender/env_view.html?id=${id}&${query}`); await p.waitForFunction('window.done',null,{timeout:60000}); console.log(await p.evaluate('window.done'));
await p.screenshot({path:out,type:'jpeg',quality:86}); await b.close(); srv.close();
