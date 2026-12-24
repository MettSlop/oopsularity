"""python items_build.py [id ...]  -> assets/items/<id>.glb + items.json"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items_lib import Item
import items_a as A
import items_b as B
import items_c as C
import items_d as D
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/items')
ITEMS = [('calc', 1, 1), ('laptop', 1, 1), ('phones', 1, 1), ('consoles', 1, 1), ('tower', 1, 1), ('shelf', 1, 1), ('gpuwall', 2, 1), ('fryer', 2, 1), ('rack', 1, 1), ('monolith', 2, 2), ('brainjar', 2, 2),
         ('strip', 1, 1), ('hamster', 1, 1), ('potato', 1, 1), ('genny', 1, 1), ('grill', 1, 1), ('warmrock', 2, 2),
         ('fan', 1, 1), ('freezer', 2, 1), ('aircon', 1, 1), ('snowman', 1, 1), ('tower_cool', 2, 2),
         ('coffee', 1, 1), ('board', 1, 1), ('beanbag', 1, 1), ('plant', 1, 1), ('router', 1, 1), ('trophy', 1, 1),
         ('donut', 4, 4), ('maybe', 3, 3), ('flinger', 3, 3), ('hole', 3, 3), ('tray', .6, .6),   # megaprojects: items_c, built in phases
         # items_d: second wave, Crumb's hats, bolt-on upgrades
         ('sardine', 1, 1), ('committee', 2, 2), ('eels', 2, 1), ('umbrella', 2, 2), ('octopus', 1, 1), ('window', 1, 1), ('gong', 1, 1), ('disco', 1, 1), ('fishboard', 1, 1),
         *((f'hat_{h}', .7, .7) for h in ('cone', 'chef', 'party', 'crown', 'captain', 'tinfoil', 'nest', 'wizard', 'cowboy', 'halo', 'propeller', 'graduate')), ('up_eyes', .4, .2), ('up_stripes', .6, .5)]
js = os.path.join(OUT, 'items.json'); old = json.load(open(js)) if os.path.exists(js) else {}
for id, w, d in ITEMS:
    fn = getattr(A, id, None) or getattr(B, id, None) or getattr(C, id, None) or getattr(D, id, None)
    if not fn or (sys.argv[1:] and id not in sys.argv[1:]): continue
    t = time.time(); g = Item(id, w, d); fn(g); old[id] = g.save(OUT)
json.dump({i[0]: old[i[0]] for i in ITEMS if i[0] in old}, open(js, 'w'), indent=1)
print('total KB', sum(os.path.getsize(os.path.join(OUT, i + '.glb')) for i in old) // 1024)
