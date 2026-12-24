"""Render everything to assets/snd. python build.py [music|sfx|sfx2|sfx3|amb|names...]
Loops are encoded with half a second of themselves on either side, so any mp3 decoder delay is harmless:
the game loops loopStart..loopEnd, whose length is exact, and the waveform repeats with that period everywhere."""
import sys, os, json, subprocess, tempfile
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
import synth, places, sfx
from synth import SR, n_, lufs, db, limit
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'snd'); PAD = .5


def mp3(x, name, br):
    with tempfile.TemporaryDirectory() as d:
        wavfile.write(d + '/a.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-abr', '1', '-b:a', f'{br}k', '-compression_level', '0', '-cutoff', '15000', f'{OUT}/{name}.mp3'], check=True)
    return os.path.getsize(f'{OUT}/{name}.mp3')


def wrap(x): p = n_(PAD); return np.concatenate([x[-p:], x, x[:p]])


def one(name):
    if name.startswith('m_'):
        s, x = places.make(name); L = round(len(x) / SR, 6); loop = s.loop
        size = mp3(wrap(x) if loop else x, name, 80); e = dict(file=name + '.mp3', loop=loop, gain=.8 if loop and name != 'm_training' else 1.0, bpm=round(s.bpm, 4), lufs=round(lufs(x), 1))
        if name == 'm_singularity': w = lambda b: round(float(s.warp(b)), 2); e['cues'] = dict(implosion=w(47.999), piano=w(52), strings=w(60), bridge=w(80), awe=w(112), last_ding=round(w(133) + 4, 2))
        if name == 'm_training': e['cues'] = dict(peak=PAD + round(60 * s.spb, 2), end=PAD + 25.0, second_half=PAD + 25.0)
    else:
        f, l = sfx.AMB[name]; synth.rng = np.random.default_rng(3); x = f(); x *= db(l - lufs(x)); L = round(len(x) / SR, 6); loop = True
        size = mp3(wrap(x), name, 56); e = dict(file=name + '.mp3', loop=True, gain=1.0, lufs=l)
    e.update(dict(loopStart=PAD, loopEnd=round(PAD + L, 6)) if loop else dict(duration=L)); return name, e, size, float(np.abs(x).max())


def sprites(out='sfx', bank=sfx.SFX):
    synth.rng = np.random.default_rng(3); o = [np.zeros(n_(.1))]; pos = .1; js = {}
    for f, target in bank:
        x = np.asarray(f(), float); loop = f.__name__.endswith('_loop'); name = f.__name__
        if not loop:
            x = synth.filt(x, 45); e = np.abs(x) > np.abs(x).max() * .006; i = np.where(e)[0]; x = synth.fade(x[max(0, i[0] - 40):i[-1] + n_(.02)], .0005, .03)
        w = np.pad(x, (0, max(0, n_(.4) - len(x)))); k = synth._kw(np.stack([w, w], 1)) ** 2; c = np.concatenate([[0], np.cumsum(k.sum(1))]); W = n_(.4)
        x = x * db(target - (-.691 + 10 * np.log10(((c[W:] - c[:-W]) / W).max() + 1e-12)))
        x *= min(1, db(target + 13.5) / np.abs(x).max())              # very short clicks: judge by peak instead
        x = limit(np.stack([x, x], 1), -1.5, loop)[:, 0]
        p = n_(PAD * .4) if loop else 0
        if loop: o.append(np.concatenate([x[-p:], x, x[:p]])); js[name] = [round(pos + p / SR, 4), round(len(x) / SR, 6)]
        else: o.append(x); js[name] = [round(pos, 4), round(len(x) / SR + .03, 4)]
        used = len(o[-1]); gap = n_(.12) + (-(sum(map(len, o)) + n_(.12))) % 441; o.append(np.zeros(gap)); pos += (used + gap) / SR
    x = np.concatenate(o); size = mp3(x, out, 96); json.dump(js, open(f'{OUT}/{out}.json', 'w'), indent=0); return size, len(x) / SR, js


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:] or ['music', 'amb', 'sfx', 'sfx2', 'sfx3']
    names = [n for n in list(places.ALL) + list(sfx.AMB) if n in a or ('music' in a and n[0] == 'm') or ('amb' in a and n[0] == 'a')]
    p = f'{OUT}/music.json'; J = json.load(open(p)) if os.path.exists(p) else {}
    with ProcessPoolExecutor(4) as ex:
        for n, e, size, pk in ex.map(one, names): J[n] = e; print(f'{n:14s} {size/1e3:7.0f} kB  peak {20*np.log10(pk):.1f}  {e}')
    J = {n: J[n] for n in list(places.ALL) + list(sfx.AMB) if n in J}; json.dump(J, open(p, 'w'), indent=1)
    for k, bank in (('sfx', sfx.SFX), ('sfx2', sfx.SFX2), ('sfx3', sfx.SFX3)):
        if k in a: size, sec, js = sprites(k, bank); print(f'{k} {size/1e3:.0f} kB {sec:.1f}s {len(js)} sounds')
