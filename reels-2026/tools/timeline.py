"""Single source of truth for cut timing.

Tempo 160 BPM -> one 16th note = 0.09375 s = 2.8125 frames at 30 fps.
Each beat lasts a different whole number of 16ths (11..29, each used once),
so every cut lands on the music's 16th grid but the spacing never repeats.
"""
import json, sys

BPM = 160
FPS = 30
SIXTEENTH = 60 / BPM / 4

# (id, length in 16ths, number-hit offsets in seconds from the start of the beat)
BEATS = [
    ('b01', 14, []),
    ('b02', 19, [0.28]),
    ('b03', 12, [0.0]),
    ('b04', 11, [0.0]),
    ('b05', 22, []),
    ('b06', 16, []),
    ('b07', 21, []),
    ('b08', 13, [0.12]),
    ('b09', 18, []),
    ('b10', 20, []),
    ('b11', 17, []),
    ('b12', 24, [0.19, 0.47]),
    ('b13', 25, [1.2]),
    ('b14', 15, [0.0]),
    ('b15', 23, []),
    ('b16', 26, []),
    ('b17', 27, [0.38]),
    ('b18', 28, [1.25]),
    ('b19', 29, []),
]
# beats that open a new section get a riser into the cut
SECTION_STARTS = {'b05', 'b06', 'b09', 'b11', 'b13', 'b16', 'b19'}


def build():
    assert sorted(k for _, k, _ in BEATS) == list(range(11, 30))
    out, acc = [], 0
    for bid, k, hits in BEATS:
        f0 = round(acc * SIXTEENTH * FPS)
        acc += k
        f1 = round(acc * SIXTEENTH * FPS)
        out.append({'id': bid, 'sixteenths': k, 'f0': f0, 'f1': f1,
                    't0': f0 / FPS, 'dur': (f1 - f0) / FPS,
                    'hits': [round((f0 / FPS + h) * FPS) / FPS for h in hits],
                    'section': bid in SECTION_STARTS})
    return {'fps': FPS, 'bpm': BPM, 'frames': out[-1]['f1'], 'beats': out}


if __name__ == '__main__':
    tl = build()
    json.dump(tl, open(sys.argv[1], 'w'), indent=1)
    open(sys.argv[1].replace('.json', '.js'), 'w').write('window.TL=' + json.dumps(tl) + ';\n')
    durs = [b['dur'] for b in tl['beats']]
    print('frames', tl['frames'], 'seconds %.3f' % (tl['frames'] / FPS))
    print('durations', ['%.2f' % d for d in durs])
    print('unique', len(set(round(d * FPS) for d in durs)) == len(durs), 'min %.2f max %.2f' % (min(durs), max(durs)))
