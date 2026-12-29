"""Where every piece of the bed goes. Imported by build.py. Sizes are in metres. The bed lies along X, stands on Z = 0, and its open side faces -Y."""
import json, math, os
import bpy
import live
from live import Live, choose, derive, frame, least, number, when_less, whole
NAME = 'Dorm bed'; START = json.loads(os.environ.get('BED', '{}'))   # other starting sizes, for the ready-made files
def control(name, letter, value, *a, **k): return live.control(name, letter, START.get(name, value), *a, **k)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); BACK, FRONT, DOWN = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
LONG = control('Mattress length', 'L', 2.032, 1.80, 2.20, tip='80 inches is a twin XL'); WIDE = control('Mattress width', 'W', .914, .75, 1.55); HIGH = control('End height', 'E', .914, .60, 1.70, tip='Of one end. Bunk and loft beds stack two')
STEP = control('Deck step', 'K', 4, 0, 20, 'NONE', 'Which pair of holes holds the deck. Each step is 3 inches'); LAYOUT = control('Layout', 'Q', 0, 0, 2, 'NONE', '0 is a single bed, 1 a bunk bed and 2 a loft bed'); UPPER = control('Upper deck step', 'U', 7, 0, 20, 'NONE', 'The same, for the deck of a bunk or loft bed')
RUNGS = control('Rungs', 'R', 5, 2, 8, 'NONE', 'In each end'); POST = control('Post width', 'P', .060, .045, .090); GUARD = control('Guard rail', 'G', 0, 0, 1, 'NONE', 'On the highest deck'); SAG = control('Sag', 'S', .006, 0., .030, tip='How far the middle of the springs has dropped'); WEAR = control('Wear', 'A', .35, 0., 1., 'FACTOR', 'Knocks and rubbed edges'); OAK = control('Wood colour', 'C', 0, 0, 2, 'NONE', '0 light, 1 honey, 2 brown'); STEEL = control('Steel colour', 'D', 0, 0, 4, 'NONE', '0 black, 1 grey, 2 beige, 3 brown, 4 white')
WOODS, STEELS = ('Light oak', 'Honey oak', 'Brown oak'), tuple(c + ' powder coat' for c in ('Black', 'Grey', 'Beige', 'Brown', 'White')); WOOD, METAL = WOODS[0], STEELS[0]; PLASTIC = 'Black textured powder coat'
MATERIALS = {'wood-oak-varnished/Varnished oak': [w + e for w in WOODS for e in ('', ' end grain')], 'powder-coat/Powder coat': [*STEELS, PLASTIC]}
GROUPS = {'wooden-board/Wooden board': ['Wooden board'], 'metal-bar/Metal bar': ['Metal bar'], 'metal-sheet/Metal sheet': ['Metal sheet'], 'metal-bolt/Metal bolt': ['Metal bolt'], 'metal-fastener/Metal fastener': ['Metal fastener'], 'coil-spring/Coil spring': ['Coil spring']}
MOVING = []
DECK, SIDE = LONG + .025, WIDE + .016      # the steel deck, over its frame
THICK = .044; FOOT = .005; ACROSS = SIDE + .035   # the posts, the plastic feet, and the width of an end
LEG, FLANGE, ANGLE = .051, .038, .004      # the angle steel that the deck is made from
FIRST, HOLE = .100, .0762                  # the lowest hole, and from one hole to the next
HOLES = derive('HN', whole((HIGH - FIRST - .040) / HOLE - .5) + 1); LAST = HOLES - 2
LOW, TOP = derive('ZL', FIRST + HOLE * (least(STEP, LAST) + .5)), derive('ZU', HIGH + FIRST + HOLE * (least(UPPER, LAST) + .5))   # the middle of each deck's frame
GUARDED = derive('GZ', when_less(LAYOUT, .5, LOW, TOP)); TWO = when_less(.5, LAYOUT, 1, 0); LOWER = when_less(LAYOUT, 1.5, 1, 0); LOFT = when_less(1.5, LAYOUT, 1, 0)   # 1 when those pieces are used
SPRING, WIRE = .060, .0025; WIRES, ROWS = 16, 10; INSET = .008   # the springs, and how far their holes are from the edge of the angle
HX, HY = derive('HX', DECK / 2 - FLANGE + INSET), derive('HY', SIDE / 2 - FLANGE + INSET); LINE = derive('LY', HY + WIRE * 2 - SPRING); GAP = LINE * 2 / (WIRES - 1)
PY = ACROSS / 2 - POST / 2; FACE = DECK / 2 + .0045   # the middle of a post, and the inside face of an end
FINISH = {'Wood': OAK, 'Steel': STEEL}


def oak(name, length, width, thick, x, y, at, seed, **k): return dict(name=name, group='Wooden board', set=dict(dict(Length=length, Width=width, Thickness=thick, Seed=seed, Edge_radius=.0045, Edge_wear=WEAR * .14, Tool_marks=0., Knocks=WEAR * .55, Warp=0., Cracks=0., Point_spacing=2.5), **k), mat={'Wood': WOOD, 'End grain': WOOD + ' end grain'}, at=frame(x, y, at))
def steel(name, group, x, y, at, seed, metal=METAL, **k): return dict(name=name, group=group, set=dict({} if group in OWN or group in ('Metal bolt', 'Coil spring') else dict(Unevenness=0., Hammer_marks=0., Pitting=0.), Seed=seed, Edge_wear=WEAR, **k), mat={'Metal': metal}, at=frame(x, y, at))
OWN = ('Steel angle', 'Spring fabric')


def pieces():
    out = []; H = HIGH - FOOT
    def end(tag, s, z0, high, on, seed):   # one ladder end: two posts joined by rungs
        x = (FACE + THICK / 2) * s
        for t, side in ((-1, 'front'), (1, 'back')):
            n = f'{tag} {side} post'; y = PY * t; cut = (f'{n} holes', f'{n} top hole'); out.append(dict(oak(n, high, POST, THICK, Z, (0, -s, 0), (x, y, z0 + high / 2), seed + t), cut=cut, show=on))
            out.append(dict(name=cut[0], group='Hole row', set=dict(Holes=HOLES, Spacing=HOLE, Width=.0105, Depth=.12), mat={'Material': WOOD + ' end grain'}, at=frame(Z, Y, (x, y, z0 - (0 if z0 is HIGH else FOOT) + FIRST))))
            out.append(dict(name=cut[1], group='Hole row', set=dict(Holes=1, Spacing=.1, Width=.013, Depth=.09), mat={'Material': WOOD + ' end grain'}, at=frame(X, Y, (x, y, z0 + high))))
        for i in range(8):
            low, top = z0 + .150, z0 + high - .058; f = i / most1(RUNGS); show = both(on, choose(i, RUNGS, 1, 0)); out.append(dict(oak(f'{tag} rung {i + 1}', ACROSS - POST * 2 + .008, .070, .022, Y, Z, (x, 0, low + (top - low) * f), seed + 10 + i, Edge_radius=.004), show=show))
    end('head', -1, FOOT, H, 1, 11); end('foot', 1, FOOT, H, 1, 41); end('upper head', -1, HIGH, H, TWO, 71); end('upper foot', 1, HIGH, H, TWO, 101)
    for s, e in ((-1, 'head'), (1, 'foot')):
        for t, side in ((-1, 'front'), (1, 'back')):
            x, y = (FACE + THICK / 2) * s, PY * t
            out.append(steel(f'{e} {side} foot pad', 'Metal fastener', X, FRONT, (x, y, FOOT), 3, PLASTIC, Length=.012, Shaft_width=.004, Shaft_shape='Round', Taper=0., End_1='Domed', Size_1=.026, Height_1=FOOT, End_2='None'))
            out.append(dict(steel(f'{e} {side} stacking pin', 'Metal bar', Z, X, (x, y, HIGH), 4, Shape='Straight', Length=.066, Bar_width=.0122, Section='Round'), show=TWO))
    def bracket(tag, s, y, z, on):   # a plate with two bolts, on the inside of a post
        out.append(dict(steel(f'{tag} plate', 'Metal sheet', Z, (0, s, 0), ((DECK / 2 + ANGLE + .0002) * s, y, z), 5, Length=HOLE + .050, Width=.052, Thickness=ANGLE, Edge_radius=.0008, Holes=2, Hole_size=.0092, Hole_margin=.025), show=on))
        for w, v in ((-1, 'lower'), (1, 'upper')): out.append(dict(steel(f'{tag} {v} bolt', 'Metal bolt', Y, (0, 0, -s), (DECK / 2 * s, y, z + HOLE / 2 * w), 6, Head='Button', Length=.040, Shaft_width=.0085, Thread_length=.034, Thread_spacing=.00125, Head_size=.0145, Head_height=.0042, Key_size=.005, Key_depth=.0026, Turn=.7 * w + s), show=on))
    def deck(tag, z, on):   # an angle-steel frame with a woven middle hung on small springs
        bottom = z - LEG / 2; add = lambda p: out.append(dict(p, show=on)); size = dict(Leg=LEG, Flange=FLANGE, Thickness=ANGLE, Mitre=True)
        for t, side in ((-1, 'front'), (1, 'back')): n = f'{tag} {side} rail'; add(dict(steel(n, 'Steel angle', (-t, 0, 0), (0, -t, 0), (0, SIDE / 2 * t, bottom), 7, Length=DECK, **size), cut=(n + ' holes',))); out.append(dict(name=n + ' holes', group='Hole row', set=dict(Holes=2, Spacing=DECK * .36, Width=.0065, Depth=.03, Middle=True), mat={'Material': METAL}, at=frame(X, Y, (0, HY * t, bottom))))
        for s, side in ((-1, 'head'), (1, 'foot')):
            n = f'{tag} {side} rail'; add(dict(steel(n, 'Steel angle', (0, s, 0), (-s, 0, 0), (DECK / 2 * s, 0, bottom), 8, Length=SIDE, **size), cut=(n + ' holes',))); out.append(dict(name=n + ' holes', group='Hole row', set=dict(Holes=WIRES, Spacing=GAP, Width=.0065, Depth=.03, Middle=True), mat={'Material': METAL}, at=frame(Y, X, (HX * s, 0, bottom))))
            for t, v in ((-1, 'front'), (1, 'back')): bracket(f'{tag} {side} {v}', s, PY * t, z, on); r = math.sqrt(.5); add(steel(f'{tag} {side} {v} gusset', 'Metal sheet', (r, -r * s * t, 0), (r * s * t, r, 0), ((DECK / 2 - .055) * s, (SIDE / 2 - .055) * t, bottom - .003), 9, Length=.120, Width=.0254, Thickness=.003, Edge_radius=.0006))
            add(steel(f'{tag} {side} cross tube', 'Metal bar', Y, BACK, (DECK / 6 * s, 0, bottom - .0005), 10, Shape='Bow', Length=SIDE - .045, Height=.052, Corner_radius=.045, Bar_width=.0254, Section='Round'))
        add(steel(f'{tag} spring fabric', 'Spring fabric', X, Y, (0, 0, bottom + ANGLE / 2), 12, Length=HX * 2, Width=HY * 2, Long_wires=WIRES, Cross_rows=ROWS, Side_springs=2, Side_spacing=DECK * .36, Spring_length=SPRING, Sag=SAG))
    deck('deck', LOW, LOWER); deck('upper deck', TOP, TWO)
    # the guard rail bolts to the outside of the front rail
    z = GUARDED - LEG / 2; y = -(SIDE / 2 + .0111); tube = dict(Bar_width=.022, Section='Round'); on = GUARD
    out.append(dict(steel('guard rail', 'Metal bar', X, FRONT, (0, y, z), 13, Shape='Bow', Length=1.300, Height=.400, Corner_radius=.090, **tube), show=on)); out.append(dict(steel('guard rail middle bar', 'Metal bar', X, FRONT, (0, y, z + .255), 14, Shape='Straight', Length=1.300, **tube), show=on))
    for s, v in ((-1, 'head'), (1, 'foot')): out.append(dict(steel(f'guard rail {v} bolt', 'Metal bolt', X, Z, (.650 * s, y - .0108, z + .030), 15, Head='Domed', Length=.036, Shaft_width=.008, Thread_length=.020, Head_size=.019, Head_height=.0045, Nut=True, Grip=.0265, Washer_under_nut=True), show=on))
    # a loft has no lower deck, so a bar across the back keeps the ends upright
    z = FIRST + HOLE * .5; out.append(dict(steel('support bar', 'Steel angle', BACK, FRONT, (0, SIDE / 2, z - LEG / 2), 16, Length=DECK, Leg=LEG, Flange=FLANGE, Thickness=ANGLE, Mitre=False), show=LOFT)); [bracket(f'support bar {v}', s, PY, z, LOFT) for s, v in ((-1, 'head'), (1, 'foot'))]
    return [dict(p, then=[('Bed finish', FINISH)]) for p in out]
def most1(n): return n - 1
def both(a, b): return b if not isinstance(a, Live) and a == 1 else a * b


def own_groups(got, mats):
    import bed_parts; return bed_parts.build(got, mats, WOODS, STEELS)
