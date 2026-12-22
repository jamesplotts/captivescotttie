"""Generates and verifies scenery for Captive Scott Tie Service:
  - Updates Data/Map.json "objects" (access road from highway across main line west of C2
    into the plant yard, ground clearing masks, stock rr/* buildings and creosote tanks).
  - Writes Data/YardScenery.txt (procedural OBJ tie stacks + front-end wheel loader).
  - Verifies clearances from all tracks, road centerline, and existing plant structures.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/home/jamesp/railroadermods/sylvatie/tools')
from track import N, S, bez

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAP_PATH = os.path.join(ROOT, 'Data', 'Map.json')
SCENERY_PATH = os.path.join(ROOT, 'Data', 'YardScenery.txt')
P = 'jamesplotts/cst/'

# Yard frame: origin at sw2, +u = WSW (257.55 deg), +v = NNW (347.55 deg, into the plant)
H_DEG = 257.55
H = math.radians(H_DEG)
FX, FZ = math.sin(H), math.cos(H)   # +u (WSW)
RX, RZ = math.cos(H), -math.sin(H)  # +v (NNW)
OX, OZ = 23709.676, -954.654


def xz(u, v):
    return (round(OX + u * FX + v * RX, 3), round(OZ + u * FZ + v * RZ, 3))


def pos(u, v, y):
    x, z = xz(u, v)
    return [x, round(y, 3), z]


def build_objects():
    objs = {}

    # 1. Access road from sy-w-main-st-hwy (u=186, v=-28.87) across Stky0cg9c main line
    #    (u=186, v=-17.20, 20 m west of C2's bumper), turning east into the tie plant yard.
    road_origin = pos(186.0, -17.2, 614.20)

    def rpt(u, v, y, rot_y, width):
        x, z = xz(u, v)
        return {
            'position': [
                round(x - road_origin[0], 3),
                round(y - road_origin[1], 3),
                round(z - road_origin[2], 3),
            ],
            'rotation': [0.0, round(rot_y % 360.0, 2), 0.0],
            'width': width,
        }

    road_pts_uv = [
        ('a', 186.0, -28.87, 614.27, 347.55, 6.7),  # highway junction (sy-w-main-st-hwy)
        ('b', 186.0, -22.50, 613.95, 347.55, 6.2),  # south approach to main line
        ('c', 186.0, -17.20, 613.71, 347.55, 6.2),  # main-line grade crossing (Stky0cg9c)
        ('d', 186.0,  -7.00, 614.15, 347.55, 6.0),  # north approach, clear of C2 bumper
        ('e', 186.0,   8.50, 614.25,  12.00, 6.0),  # west of C2, beginning turn east
        ('f', 175.0,  21.00, 614.25,  60.00, 6.0),  # sweeping into the yard
        ('g', 150.0,  23.00, 614.25,  77.55, 6.0),  # behind creosote tanks
        ('h',  95.0,  23.00, 614.20,  77.55, 6.0),  # mid-yard road
        ('i',  45.0,  23.00, 614.20,  77.55, 6.5),  # east yard road
        ('j',  16.0,  22.00, 614.20,  77.55, 7.0),  # office apron / turnaround
    ]
    objs[P + 'plant-road'] = {
        'kind': 'Builtin',
        'builtinId': 'road',
        'params': {
            'points': {k: rpt(u, v, y, r, w) for k, u, v, y, r, w in road_pts_uv},
            'yOffset': -0.08,
            'renderMesh': False,
        },
        'position': road_origin,
        'rotation': [0.0, 0.0, 0.0],
        'scale': [1.0, 1.0, 1.0],
    }

    # 2. Ground clearing masks (biomeClass 23 = gravel/industrial yard, flattenHeightmap false
    #    so existing tracks and highway grades are undisturbed).
    # Note: RectangleMask sizeX is along local X (+v NNW when rotY=257.55), sizeZ along local Z (+u WSW).
    objs[P + 'pad-yard'] = {
        'kind': 'RectangleMask',
        'sizeX': 56.0,    # v from -13 to +43 (covers TO2 tie stacks, L2/C2, road, sheds)
        'sizeZ': 192.0,   # u from 0 to 192
        'order': 0,
        'radius': 4.0,
        'falloff': 8.0,
        'flattenHeightmap': False,
        'biomeClass': 23,
        'position': pos(96.0, 15.0, 614.20),
        'rotation': [0.0, H_DEG, 0.0],
        'scale': [1.0, 1.0, 1.0],
    }
    objs[P + 'pad-crossing'] = {
        'kind': 'RectangleMask',
        'sizeX': 28.0,
        'sizeZ': 22.0,
        'order': 0,
        'radius': 3.0,
        'falloff': 5.0,
        'flattenHeightmap': False,
        'biomeClass': 23,
        'position': pos(186.0, -18.0, 614.00),
        'rotation': [0.0, H_DEG, 0.0],
        'scale': [1.0, 1.0, 1.0],
    }
    # Flat gravel pads right at the bottom of the track roadbed (y = 614.10..614.12, below
    # the 614.48 railhead) so the tie rows, both canopy sheds, wheel loader bay, and vertical
    # creosote tanks all sit on dead-level ground with zero mounds or sloping bases.
    objs[P + 'pad-tank-farm'] = {
        'kind': 'RectangleMask',
        'sizeX': 16.0,    # v from 6.5 to 22.5
        'sizeZ': 34.0,    # u from 143 to 177
        'order': 0,
        'radius': 4.0,
        'falloff': 8.0,
        'flattenHeightmap': True,
        'biomeClass': 23,
        'position': pos(160.0, 14.5, 614.10),
        'rotation': [0.0, H_DEG, 0.0],
        'scale': [1.0, 1.0, 1.0],
    }
    objs[P + 'pad-ties-north'] = {
        'kind': 'RectangleMask',
        'sizeX': 14.0,    # v from 6.8 to 20.8 (north toe of L2 roadbed to yard road)
        'sizeZ': 118.0,   # u from 22 to 140 (east staging, wheel loader, green stacks & north canopy)
        'order': 0,
        'radius': 3.0,
        'falloff': 5.5,
        'flattenHeightmap': True,
        'biomeClass': 23,
        'position': pos(81.0, 13.8, 614.12),
        'rotation': [0.0, H_DEG, 0.0],
        'scale': [1.0, 1.0, 1.0],
    }
    objs[P + 'pad-ties-south'] = {
        'kind': 'RectangleMask',
        'sizeX': 10.5,    # v from -12.85 to -2.35 (south toe of TO2 roadbed, clear of main line)
        'sizeZ': 76.0,    # u from 15 to 91 (treated tie stacks & south canopy)
        'order': 0,
        'radius': 3.0,
        'falloff': 4.5,
        'flattenHeightmap': True,
        'biomeClass': 23,
        'position': pos(53.0, -7.6, 614.12),
        'rotation': [0.0, H_DEG, 0.0],
        'scale': [1.0, 1.0, 1.0],
    }

    # 3. Stock in-game buildings & creosote tank farm (100% stock rr/* assets)
    def prop(ident, u, v, y, rot_y):
        return {
            'kind': 'Prop',
            'identifier': ident,
            'position': pos(u, v, y),
            'rotation': [0.0, round(rot_y % 360.0, 2), 0.0],
            'scale': [1.0, 1.0, 1.0],
        }

    # Creosote tank-car unloading rack & storage tanks along C2 (exact Alarka 6.88 m track offset)
    objs[P + 'creosote-tank-1']   = prop('rr/industrial-tank1',        154.0, 11.48, 614.12, H_DEG)
    objs[P + 'creosote-loader-1'] = prop('rr/industrial-tank1-loader', 154.0, 11.48, 614.12, H_DEG)
    objs[P + 'creosote-tank-2']   = prop('rr/industrial-tank1',        158.3, 11.48, 614.12, H_DEG)
    objs[P + 'creosote-loader-2'] = prop('rr/industrial-tank1-loader', 158.3, 11.48, 614.12, H_DEG)
    objs[P + 'creosote-tall-1']   = prop('rr/industrial-tank2',        166.5, 11.50, 614.10, H_DEG)
    objs[P + 'creosote-tall-2']   = prop('rr/industrial-tank2',        171.9, 11.50, 614.10, H_DEG)
    objs[P + 'creosote-pumphouse'] = prop('rr/oil-supply-house',       143.0, 12.50, 614.12, H_DEG)

    # Plant buildings north of the yard road (west of t1's end at u=100.5)
    objs[P + 'treating-shed']     = prop('rr/wood-shaving-shed',       132.0, 33.50, 614.20, H_DEG)
    objs[P + 'brick-workshop']    = prop('rr/brick-substation-medium', 156.0, 34.50, 614.20, H_DEG)
    objs[P + 'tool-shed']         = prop('rr/linemen-tool-shed',       112.0, 31.50, 614.20, H_DEG - 90.0)

    # East yard office & parked dump truck near turnaround
    objs[P + 'plant-office']      = prop('rr/roadmaster-office',         6.0, 16.00, 614.20, H_DEG - 180.0)
    objs[P + 'yard-dump-truck']   = prop('rr/small-dump-truck',         28.0, 28.50, 613.95, 215.0)

    return objs, road_pts_uv


def build_yard_scenery():
    """Returns list of (model_name, u, v, y, rot_y) for procedural tie stacks & wheel loader."""
    items = []

    def add(model, u, v, rot_y, y=614.25):
        items.append((model, u, v, y, rot_y % 360.0))

    # A. South of TO2 (v = -5.8 and -9.6, between TO2 v=0 and main line v=-17.2):
    #    Dark creosote-treated tie stacks staged for loading onto flatcars/gondolas.
    treated_us = [18, 23, 28, 36, 41, 46, 51, 59, 64, 69, 77, 82, 87]
    for idx, u in enumerate(treated_us):
        jitter = ((idx * 7) % 5 - 2) * 1.4
        m1 = 'tie-stack-low' if idx in (2, 7, 11) else 'tie-stack-treated'
        add(m1, u, -5.8, H_DEG + jitter, y=614.35)
        if idx not in (3, 8, 12):
            m2 = 'tie-stack-low' if idx in (5, 10) else 'tie-stack-treated'
            add(m2, u + 0.6, -9.6, H_DEG - jitter * 0.8, y=614.25)

    # B. North of L2 (v = +10.8 and +15.0, between L2 v=4.6 and yard road v=23.0):
    #    Rows of open-crib green oak seasoning stacks in neat blocks with alleyways.
    green_us = [60, 65, 70, 78, 83, 88, 93, 101, 106, 111, 119, 124, 129, 134]
    for idx, u in enumerate(green_us):
        jitter = ((idx * 11) % 5 - 2) * 1.2
        add('tie-stack-green', u, 10.8, H_DEG + jitter, y=614.30)
        if idx not in (2, 6, 10):
            add('tie-stack-green', u + 0.4, 15.0, H_DEG - jitter, y=614.25)

    # C. East staging yard (north of TO2 / logs-turn, south of yard road):
    #    Treated stacks on either side of the wheel loader working bay (bay centered at u=41, v=11.5).
    for u, v, m, dyaw in [
        (25.0, 10.8, 'tie-stack-treated',  1.5),
        (30.0, 10.8, 'tie-stack-treated', -1.0),
        (27.5, 14.8, 'tie-stack-low',      2.5),
        (50.0, 10.8, 'tie-stack-treated', -1.8),
        (54.8, 10.8, 'tie-stack-low',      1.2),
        (52.0, 14.8, 'tie-stack-treated',  0.8),
    ]:
        add(m, u, v, H_DEG + dyaw, y=614.25)

    # D. North edge of yard road (between road v=23.0 and t1 v=35.0):
    #    Extra seasoning tie cribs framing the yard road.
    for idx, u in enumerate([44, 50, 56, 65, 71, 77, 86, 92]):
        jitter = ((idx * 5) % 5 - 2) * 1.5
        add('tie-stack-green', u, 28.8, H_DEG + jitter, y=614.20)

    # E. 1950s Yellow Wheel Loader carrying dark ties on its forks in the working bay,
    #    facing SSE toward TO2 (so it's visible from tracks, yard road, and main line).
    add('wheel-loader', 41.0, 11.5, 172.0, y=614.25)

    # F. Open-sided heavy-timber drying / storage canopy sheds (32 m x 8.4 m clear) over the
    #    main tie-stack blocks: one over the green oak seasoning stacks north of L2, and one
    #    over the dark creosote-treated tie stacks south of TO2.
    add('tie-canopy', 95.0,  12.9, H_DEG, y=614.25)
    add('tie-canopy', 54.0,  -7.7, H_DEG, y=614.30)

    # G. Vintage 1940s-50s timber gooseneck overhead yard light poles (dusk-to-dawn warm tungsten)
    #    rot_y is the direction the gooseneck arm reaches (+Y in model -> heading in world):
    #      H_DEG - 90 = 167.55 (SSE, toward tracks), H_DEG + 90 = 347.55 (NNW, toward buildings)
    for u, v, rot_y, y in [
        (180.5, -12.5, 210.0,         614.10),  # main-line grade crossing & highway approach
        (156.0,  18.5, H_DEG - 90.0,  614.25),  # C2 creosote tank farm & unloading racks
        (156.0,  27.5, H_DEG + 90.0,  614.20),  # brick workshop & west yard road
        (132.0,  27.5, H_DEG + 90.0,  614.20),  # treating shed & mid-west yard road
        (126.0,  18.5, H_DEG - 90.0,  614.25),  # west L2 log track & seasoning yard
        ( 70.0,  18.5, H_DEG - 90.0,  614.25),  # east L2 log track & mid-yard road
        ( 41.0,  18.5, H_DEG - 90.0,  614.25),  # yellow wheel loader bay & TO2 loading aisle
        ( 16.0,  17.0, H_DEG - 135.0, 614.20),  # plant office, turnaround & dump truck
        ( 84.0, -12.5, H_DEG + 90.0,  614.25),  # west TO2 tie track & treated tie stacks
    ]:
        add('yard-light-pole', u, v, rot_y, y=y)

    return items


def verify_clearances(objs, road_pts_uv, scenery_items, map_data):
    allN = dict(N)
    for k, v in map_data['graph']['nodes'].items():
        allN[k] = {**allN.get(k, {}), **v}
    allS = dict(S)
    allS.update(map_data['graph']['segments'])

    track_pts = []
    for sid, seg in allS.items():
        na, nb = allN[seg['a']], allN[seg['b']]
        if math.dist((na['position'][0], na['position'][2]), (OX, OZ)) < 450:
            for p in bez(na, nb, 80):
                track_pts.append((sid, p[0], p[2]))

    road_world = []
    for i in range(len(road_pts_uv) - 1):
        _, u0, v0, *_ = road_pts_uv[i]
        _, u1, v1, *_ = road_pts_uv[i + 1]
        x0, z0 = xz(u0, v0)
        x1, z1 = xz(u1, v1)
        for s in range(21):
            t = s / 20.0
            road_world.append((x0 + t * (x1 - x0), z0 + t * (z1 - z0)))

    def min_track(x, z):
        best_d = 1e9
        best_s = ''
        for sid, tx, tz in track_pts:
            d = math.hypot(x - tx, z - tz)
            if d < best_d:
                best_d = d
                best_s = sid
        return best_d, best_s

    def min_road(x, z):
        return min(math.hypot(x - rx, z - rz) for rx, rz in road_world)

    print('=== Stock Prop Clearances ===')
    for oid, o in objs.items():
        if o.get('kind') != 'Prop':
            continue
        x, y, z = o['position']
        td, ts = min_track(x, z)
        rd = min_road(x, z)
        print(f"  {oid.split('/')[-1]:20s} ({o['identifier']:26s}): track={td:5.1f}m ({ts:22s}) road={rd:5.1f}m")

    print('\n=== Procedural Yard Scenery Summary ===')
    min_td = 1e9
    min_rd = 1e9
    worst_t = None
    worst_r = None
    for m, u, v, y, ry in scenery_items:
        x, z = xz(u, v)
        td, ts = min_track(x, z)
        rd = min_road(x, z)
        if td < min_td:
            min_td, worst_t = td, (m, u, v, ts)
        if rd < min_rd:
            min_rd, worst_r = rd, (m, u, v)
    print(f"  Total items: {len(scenery_items)}")
    print(f"  Closest to any track: {min_td:.2f} m -> {worst_t}")
    print(f"  Closest to yard road: {min_rd:.2f} m -> {worst_r}")


def main():
    map_data = json.load(open(MAP_PATH))
    objs, road_pts_uv = build_objects()
    map_data['objects'] = objs
    with open(MAP_PATH, 'w') as f:
        json.dump(map_data, f, indent=2)
        f.write('\n')
    print(f"Updated {MAP_PATH} with {len(objs)} objects.")

    scenery_items = build_yard_scenery()
    # Exact timber grade crossing + crossbucks locked to Stky0cg9c at the road intersection
    # (exact railhead world position, WSW heading 257.614 deg, pitch +0.639 deg).
    with open(SCENERY_PATH, 'w') as f:
        f.write('# model x y z yaw [pitch]\n')
        for m, u, v, y, ry in scenery_items:
            x, z = xz(u, v)
            f.write(f'{m} {x:.3f} {y:.3f} {z:.3f} {ry:.2f}\n')
        f.write('grade-crossing 23531.833 613.711 -1011.535 257.61 0.64\n')
    print(f"Wrote {SCENERY_PATH} with {len(scenery_items) + 1} items.")

    verify_clearances(objs, road_pts_uv, scenery_items, map_data)


if __name__ == '__main__':
    main()
