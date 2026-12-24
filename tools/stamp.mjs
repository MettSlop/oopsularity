// node tools/stamp.mjs : run before a push. Gives every script a versioned address, so that phones
// never mix old and new files (GitHub Pages lets browsers keep files for 10 minutes).
import fs from 'fs'; import { createHash } from 'crypto'; const root = new URL('..', import.meta.url).pathname, rd = f => fs.readFileSync(root + f);
const v = f => createHash('md5').update(rd(f)).digest('hex').slice(0, 8), map = { three: './lib/three.module.js', 'three/addons/': './lib/addons/' };
for (const f of fs.readdirSync(root + 'src', { recursive: true }).filter(f => f.endsWith('.js')).sort()) map['./src/' + f] = `./src/${f}?v=${v('src/' + f)}`;
let h = rd('index.html').toString();
h = h.replace(/<script type="importmap">.*?<\/script>/s, `<script type="importmap">${JSON.stringify({ imports: map })}</script>`).replace(/css\/(\w+)\.css[^"]*/g, (_, n) => `css/${n}.css?v=${v(`css/${n}.css`)}`).replace(/<script type="module".*?<\/script>/s, '<script type="module">import "./src/main.js";</script>');
fs.writeFileSync(root + 'index.html', h);
