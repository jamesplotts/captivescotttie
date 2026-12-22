"""Builds procedural scenery OBJ models for Captive Scott Tie Service:
  - tie-stack-green.obj   : open-crib air-seasoning stack of untreated oak ties
  - tie-stack-treated.obj : tightly bundled dark creosote-treated tie stack with iron bands
  - tie-stack-low.obj     : half-height treated tie stack for visual variety
  - wheel-loader.obj      : 1950s-era yellow wheel loader with tie forks carrying a bundle of ties

Blender axes (+X right, +Y forward, +Z up, metres, Z=0 ground). Reuses MeshBuilder from
Ela Meat Packing's tools.
"""
import os
import sys
import math

sys.path.insert(0, os.path.expanduser('~/railroadermods/elameatpacking/tools'))
from build_models import MeshBuilder
from build_animated_parts import add_loft_z

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'Models')

# Standard wooden crosstie: 9 in (0.23 m) wide x 7 in (0.18 m) high x 8 ft 6 in (2.60 m) long.
TIE_W = 0.23
TIE_H = 0.18
TIE_L = 2.60


def add_tie_x(mb, mat, cx, cy, z0, length=TIE_L, width=TIE_W, height=TIE_H):
    mb.add_box(mat, cx - length / 2, cx + length / 2, cy - width / 2, cy + width / 2, z0, z0 + height)


def add_tie_y(mb, mat, cx, cy, z0, length=TIE_L, width=TIE_W, height=TIE_H):
    mb.add_box(mat, cx - width / 2, cx + width / 2, cy - length / 2, cy + length / 2, z0, z0 + height)


def tie_stack_green():
    """9-layer open-crib seasoning stack (alternating 7 spaced ties and 2 cross stringers)."""
    mb = MeshBuilder()
    # Two bottom ground skids (weathered dark wood)
    for sx in (-0.95, 0.95):
        add_tie_y(mb, 'tie_oak_b', sx, 0.0, 0.0, length=2.55, width=0.20, height=0.14)

    z = 0.14
    for layer in range(9):
        if layer % 2 == 0:
            # 7 ties running along X, spaced across Y (-1.15 .. +1.15) for air flow
            for i in range(7):
                cy = -1.11 + i * 0.37
                mat = 'tie_oak_a' if (i + layer) % 3 != 0 else 'tie_oak_b'
                # Slight realistic end stagger
                dx = ((i * 3 + layer * 5) % 5 - 2) * 0.025
                add_tie_x(mb, mat, dx, cy, z)
        else:
            # 2 cross stringer ties running along Y
            for j, cx in enumerate((-1.02, 1.02)):
                mat = 'tie_oak_b' if (j + layer) % 2 == 0 else 'tie_oak_a'
                add_tie_y(mb, mat, cx, 0.0, z)
        z += TIE_H
    return mb


def tie_stack_treated(layers=8, extra_top=False):
    """Tightly stacked creosote-treated tie bundle with steel banding straps."""
    mb = MeshBuilder()
    # Bottom dunnage skids
    for sx in (-0.90, 0.90):
        add_tie_y(mb, 'tie_creo_b', sx, 0.0, 0.0, length=2.25, width=0.18, height=0.12)

    z = 0.12
    cols = 9
    pitch = 0.245
    y0 = -(cols - 1) * pitch / 2.0
    for layer in range(layers):
        for i in range(cols):
            cy = y0 + i * pitch
            mat = 'tie_creo_a' if (i + layer) % 3 != 0 else 'tie_creo_b'
            dx = ((i * 7 + layer * 3) % 5 - 2) * 0.015
            add_tie_x(mb, mat, dx, cy, z)
        z += TIE_H

    # Steel strapping bands around the finished bundle
    half_y = (cols - 1) * pitch / 2.0 + TIE_W / 2.0 + 0.015
    for bx in (-0.75, 0.75):
        mb.add_box('band_iron', bx - 0.025, bx + 0.025, -half_y, half_y, z, z + 0.015)
        mb.add_box('band_iron', bx - 0.025, bx + 0.025, -half_y, -half_y + 0.015, 0.12, z + 0.015)
        mb.add_box('band_iron', bx - 0.025, bx + 0.025, half_y - 0.015, half_y, 0.12, z + 0.015)

    if extra_top:
        # Partial next layer (3 ties) for a stack actively being picked from
        for i in range(3):
            add_tie_x(mb, 'tie_creo_a', 0.03 * (i - 1), -0.55 + i * 0.30, z + 0.015)
    return mb


def wheel_loader():
    """1950s-era yellow wheel loader with tie forks carrying a bundle of dark ties.
    Faces +Y (forward), Z=0 ground, origin under the middle of the chassis."""
    mb = MeshBuilder()

    # Heavy industrial tires (4 chunky wheels: front axle y=+1.15, rear axle y=-1.15)
    tire_r = 0.62
    tire_w = 0.42
    half_track = 0.92
    for ay in (1.15, -1.15):
        # Axle housing
        mb.add_cyl_x('dark', -half_track, half_track, ay, tire_r, 0.14, segs=12)
        for s in (-1, 1):
            xo = s * half_track
            mb.add_cyl_x('rubber', xo - tire_w / 2, xo + tire_w / 2, ay, tire_r, tire_r, segs=18)
            # Yellow wheel rim + dark hub
            rim_in = xo - tire_w / 2 - 0.01 if s < 0 else xo + tire_w / 2 - 0.04
            rim_out = xo - tire_w / 2 + 0.04 if s < 0 else xo + tire_w / 2 + 0.01
            mb.add_cyl_x('loader_yellow', rim_in, rim_out, ay, tire_r, tire_r * 0.56, segs=14)
            hub_in = rim_in - 0.02 if s < 0 else rim_out
            hub_out = rim_in if s < 0 else rim_out + 0.02
            mb.add_cyl_x('dark', hub_in, hub_out, ay, tire_r, tire_r * 0.24, segs=12)

    # Lower frame & chassis
    mb.add_box('dark', -0.68, 0.68, -1.95, 1.55, 0.48, 0.88)
    # Rear cast-iron counterweight bumper
    mb.add_box('dark', -0.96, 0.96, -2.28, -1.80, 0.55, 1.32)
    mb.add_box('loader_yellow', -0.94, 0.94, -2.22, -1.78, 0.65, 1.28)

    # Engine compartment (rear half, y = -1.90 .. -0.35)
    mb.add_box('loader_yellow', -0.78, 0.78, -1.88, -0.32, 0.88, 1.82)
    # Dark radiator grille at the rear
    mb.add_box('dark', -0.62, 0.62, -1.92, -1.87, 1.00, 1.72)
    # Exhaust stack + muffler
    mb.add_cyl_z('dark', 0.48, -1.35, 1.82, 2.28, 0.08, segs=10)
    mb.add_cyl_z('dark', 0.48, -1.35, 2.28, 2.68, 0.045, segs=10)

    # Side fenders / mudguards
    for s in (-1, 1):
        mb.add_box('loader_yellow', s * 0.68, s * 1.12, -1.65, -0.65, 1.28, 1.38)
        mb.add_box('loader_yellow', s * 0.68, s * 1.12, 0.65, 1.58, 1.28, 1.38)
        # Boarding steps
        mb.add_box('dark', s * 0.68, s * 0.94, -0.30, 0.25, 0.52, 0.58)
        mb.add_box('dark', s * 0.68, s * 0.94, -0.30, 0.25, 0.86, 0.92)

    # Operator platform, cab console, seat & steering wheel (middle, y = -0.32 .. +0.72)
    mb.add_box('dark', -0.74, 0.74, -0.32, 0.72, 0.88, 1.05)
    mb.add_box('loader_yellow', -0.72, 0.72, 0.35, 0.88, 1.05, 1.62)  # dash / hydraulic tower
    # Operator seat
    mb.add_box('dark', -0.26, 0.26, -0.20, 0.16, 1.15, 1.32)
    mb.add_box('dark', -0.26, 0.26, -0.24, -0.14, 1.32, 1.76)
    # Steering column & wheel
    mb.add_box('dark', -0.04, 0.04, 0.28, 0.42, 1.35, 1.78)
    mb.add_cyl_z('dark', 0.0, 0.30, 1.76, 1.81, 0.20, segs=14)
    # Open 4-post ROPS / steel canopy roof (classic 1950s yard loader look)
    for sx in (-0.64, 0.64):
        for sy in (-0.28, 0.68):
            mb.add_box('dark', sx - 0.045, sx + 0.045, sy - 0.045, sy + 0.045, 1.05, 2.66)
    mb.add_box('loader_yellow', -0.74, 0.74, -0.38, 0.78, 2.64, 2.74)
    # Work headlights on the canopy front
    for sx in (-0.54, 0.54):
        mb.add_cyl_y('lamp_headlight', sx, 0.74, 0.84, 2.56, 0.08, segs=10)

    # Front nose / boom pivot tower
    mb.add_box('loader_yellow', -0.64, 0.64, 0.88, 1.68, 0.88, 1.72)

    # Twin hydraulic boom arms extending forward & slightly raised (y = +0.55 .. +2.55, z = 1.65 .. 1.32)
    for s in (-1, 1):
        bx = s * 0.58
        # Upper boom arm beam (angled down-forward from pivot to fork carriage)
        mb.add_box('loader_yellow', bx - 0.08, bx + 0.08, 0.50, 1.65, 1.56, 1.80)
        mb.add_box('loader_yellow', bx - 0.08, bx + 0.08, 1.55, 2.52, 1.18, 1.68)
        # Lift hydraulic cylinder barrel + chrome piston rod
        mb.add_cyl_y('dark', bx, 0.65, 1.48, 1.24, 0.075, segs=10)
        mb.add_cyl_y('chrome', bx, 1.48, 2.15, 1.24, 0.045, segs=10)
        # Tilt cylinder on top
        mb.add_cyl_y('dark', bx * 0.62, 0.95, 1.75, 1.84, 0.065, segs=10)
        mb.add_cyl_y('chrome', bx * 0.62, 1.75, 2.45, 1.68, 0.04, segs=10)

    # Cross-bar between boom arms
    mb.add_box('loader_yellow', -0.66, 0.66, 1.95, 2.18, 1.30, 1.50)

    # Heavy steel fork carriage & backstop guard (y = 2.45 .. 2.62)
    mb.add_box('dark', -1.08, 1.08, 2.44, 2.58, 0.72, 1.52)
    mb.add_box('dark', -1.08, 1.08, 2.46, 2.54, 1.52, 1.92)  # load backrest top bar
    for gx in (-0.92, -0.46, 0.0, 0.46, 0.92):
        mb.add_box('dark', gx - 0.03, gx + 0.03, 2.47, 2.53, 1.52, 1.92)

    # Twin heavy steel forks sticking forward (y = 2.58 .. 3.92, z = 0.72 .. 0.80)
    for fx in (-0.64, 0.64):
        mb.add_box('dark', fx - 0.08, fx + 0.08, 2.56, 3.92, 0.72, 0.81)
        mb.add_box('dark', fx - 0.08, fx + 0.08, 2.52, 2.62, 0.72, 1.50)

    # Bundle of 8 dark creosote ties resting on the forks (2 layers x 4 ties)
    for layer in range(2):
        z0 = 0.81 + layer * TIE_H
        for i in range(4):
            cy = 2.74 + i * 0.25
            mat = 'tie_creo_a' if (i + layer) % 2 == 0 else 'tie_creo_b'
            add_tie_x(mb, mat, 0.0, cy, z0, length=2.60)

    return mb


def tie_canopy(length=32.0, post_half_x=3.85, eave_z=3.45, ridge_z=4.90, bays=8):
    """Open-sided heavy-timber tie-drying / storage canopy shed (length along Y, width along X).
    Heavy timber posts on concrete piers, 45-deg knee braces, king-post roof trusses every 4 m,
    pitched corrugated metal gable roof with overhang, and hanging industrial enamel lamps."""
    mb = MeshBuilder()
    half_y = length / 2.0
    bay_len = length / bays
    eave_overhang = 0.65
    end_overhang = 0.60
    roof_half_x = post_half_x + eave_overhang   # 4.50 m -> 9.0 m roof span
    roof_half_y = half_y + end_overhang         # 16.6 m roof length
    slope = (ridge_z - eave_z) / post_half_x
    roof_eave_z = ridge_z - slope * roof_half_x

    # Longitudinal top wall plates (header beams) running the full length on both sides
    for sx in (-1, 1):
        px = sx * post_half_x
        mb.add_box('canopy_timber', px - 0.13, px + 0.13, -half_y - 0.25, half_y + 0.25, eave_z - 0.24, eave_z)

    # Posts, concrete footings, knee braces & king-post trusses at each bay frame
    for i in range(bays + 1):
        py = -half_y + i * bay_len
        for sx in (-1, 1):
            px = sx * post_half_x
            # Concrete pier footing
            mb.add_box('concrete', px - 0.22, px + 0.22, py - 0.22, py + 0.22, 0.0, 0.32)
            # Vertical timber post
            mb.add_box('canopy_timber', px - 0.13, px + 0.13, py - 0.13, py + 0.13, 0.30, eave_z)
            # Transverse knee brace (post to tie beam)
            mb.add_strut('canopy_timber', (px, py, eave_z - 1.05), (px - sx * 1.05, py, eave_z - 0.12), w=0.14)
            # Longitudinal knee braces (post to wall plate along Y)
            if i < bays:
                mb.add_strut('canopy_timber', (px, py, eave_z - 0.95), (px, py + 0.95, eave_z - 0.12), w=0.13)
            if i > 0:
                mb.add_strut('canopy_timber', (px, py, eave_z - 0.95), (px, py - 0.95, eave_z - 0.12), w=0.13)
            # Sloped truss top chord (rafter)
            mb.add_strut('canopy_timber', (sx * (post_half_x + 0.45), py, roof_eave_z + 0.02), (0.0, py, ridge_z - 0.06), w=0.16)
            # Inner web strut from king-post base to mid-rafter
            mid_x = sx * post_half_x * 0.50
            mid_z = (eave_z + ridge_z) * 0.50
            mb.add_strut('canopy_timber', (0.0, py, eave_z - 0.06), (mid_x, py, mid_z - 0.04), w=0.12)

        # Horizontal tie beam spanning across the bay
        mb.add_box('canopy_timber', -post_half_x, post_half_x, py - 0.10, py + 0.10, eave_z - 0.20, eave_z)
        # Vertical king post in center
        mb.add_box('canopy_timber', -0.09, 0.09, py - 0.09, py + 0.09, eave_z - 0.05, ridge_z - 0.06)

    # Longitudinal purlins along both roof slopes + ridge beam
    mb.add_box('canopy_timber', -0.09, 0.09, -roof_half_y + 0.1, roof_half_y - 0.1, ridge_z - 0.24, ridge_z - 0.06)
    for frac in (0.33, 0.67):
        for sx in (-1, 1):
            px = sx * post_half_x * frac
            pz = ridge_z - slope * abs(px)
            mb.add_box('canopy_timber', px - 0.08, px + 0.08, -roof_half_y + 0.1, roof_half_y - 0.1, pz - 0.20, pz - 0.05)

    # Pitched dark weathered corrugated metal roof panels (left and right slopes) + ridge cap
    mb.add_ramp_box('canopy_roof', -roof_half_x, 0.0, -roof_half_y, roof_half_y, roof_eave_z, ridge_z, 0.09, axis='x')
    mb.add_ramp_box('canopy_roof', 0.0, roof_half_x, -roof_half_y, roof_half_y, ridge_z, roof_eave_z, 0.09, axis='x')
    mb.add_box('canopy_roof', -0.18, 0.18, -roof_half_y, roof_half_y, ridge_z + 0.04, ridge_z + 0.14)

    # Hanging industrial enamel pendant lamps down the centerline (every 2 bays)
    for i in range(1, bays, 2):
        ly = -half_y + i * bay_len
        mb.add_cyl_z('dark', 0.0, ly, eave_z - 0.35, ridge_z - 0.20, 0.025, segs=8)
        mb.add_cyl_z('dark', 0.0, ly, eave_z - 0.42, eave_z - 0.32, 0.26, segs=12)
        mb.add_cyl_z('lamp_warm', 0.0, ly, eave_z - 0.48, eave_z - 0.41, 0.14, segs=10)

    return mb


def yard_light_pole():
    """1940s-50s tapered creosote timber gooseneck yard light pole (~8 m tall, arm reaches +1.35 m along +Y)."""
    mb = MeshBuilder()
    # Tapered creosote timber utility pole (Z = -0.25 .. 7.95 m)
    add_loft_z(mb, 'canopy_timber', [
        (-0.25, 0.0, 0.0, 0.145, 0.145),
        ( 2.00, 0.0, 0.0, 0.130, 0.130),
        ( 5.00, 0.0, 0.0, 0.115, 0.115),
        ( 7.95, 0.0, 0.0, 0.098, 0.098),
    ], segs=10, uv_scale=0.45)
    # Pole cap, mounting collar, eye-level switch box & conduit riser
    mb.add_cyl_z('dark', 0.0, 0.0, 7.90, 8.02, 0.105, segs=10)
    mb.add_box('dark', -0.14, 0.14, -0.14, 0.14, 7.30, 7.46)
    mb.add_box('dark', -0.12, 0.12, 0.12, 0.24, 1.55, 1.98)
    mb.add_cyl_z('dark', 0.0, 0.15, 1.98, 7.36, 0.022, segs=8)

    # Gooseneck iron arm extending +1.35 m along +Y + diagonal brace
    mb.add_strut('dark', (0.0, 0.10, 7.40), (0.0, 1.15, 7.62), 0.045)
    mb.add_strut('dark', (0.0, 1.12, 7.62), (0.0, 1.35, 7.44), 0.042)
    mb.add_strut('dark', (0.0, 0.10, 6.72), (0.0, 0.92, 7.54), 0.032)

    # Deep-bowl green porcelain-enamel industrial RLM shade
    add_loft_z(mb, 'shade_green', [
        (7.20, 0.0, 1.35, 0.34, 0.34),
        (7.32, 0.0, 1.35, 0.22, 0.22),
        (7.42, 0.0, 1.35, 0.08, 0.08),
        (7.48, 0.0, 1.35, 0.06, 0.06),
    ], segs=12, uv_scale=1.0)
    # Incandescent tungsten bulb peeking under the reflector rim
    add_loft_z(mb, 'lamp_yard', [
        (7.04, 0.0, 1.35, 0.055, 0.055),
        (7.11, 0.0, 1.35, 0.095, 0.095),
        (7.21, 0.0, 1.35, 0.075, 0.075),
    ], segs=10, uv_scale=1.0)
    return mb


def add_crossbuck_blade(mb, mat, cx, cy, cz, length=1.18, width=0.18, thick=0.036, angle_deg=45.0):
    """Flat rectangular sign board lying in the Y-Z plane (facing +/-X), rotated around X."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    hl, hw, ht = length / 2.0, width / 2.0, thick / 2.0

    def pt(dx, dl, dw):
        return (cx + dx, cy + dl * ca - dw * sa, cz + dl * sa + dw * ca)

    # 8 corners: front (-ht) and back (+ht)
    f0 = pt(-ht, -hl, -hw); f1 = pt(-ht,  hl, -hw); f2 = pt(-ht,  hl,  hw); f3 = pt(-ht, -hl,  hw)
    b0 = pt( ht, -hl, -hw); b1 = pt( ht,  hl, -hw); b2 = pt( ht,  hl,  hw); b3 = pt( ht, -hl,  hw)
    ctr = (cx, cy, cz)
    mb.add_quad(mat, f0, f3, f2, f1, check_center=ctr)
    mb.add_quad(mat, b0, b1, b2, b3, check_center=ctr)
    mb.add_quad(mat, f0, f1, b1, b0, check_center=ctr)
    mb.add_quad(mat, f3, b3, b2, f2, check_center=ctr)
    mb.add_quad(mat, f0, b0, b3, f3, check_center=ctr)
    mb.add_quad(mat, f1, f2, b2, b1, check_center=ctr)


def grade_crossing():
    """Wooden-plank railroad grade crossing deck + twin wooden crossbuck signs.
    Origin at railhead center (Z=0 = top of railhead). +Y runs along track, +X runs across track
    (along the road). Standard gauge rails sit at X = +/-0.7555 m (inside +/-0.7175, outside +/-0.7935)."""
    mb = MeshBuilder()
    half_y = 3.70       # 7.4 m crossing width (spans 6.2 m road + 0.6 m margin each side)
    bevel_y = 3.92      # beveled timber ends along the track
    top_z = -0.015      # 1.5 cm below top of steel railhead (clears wheel flanges cleanly)
    bot_z = -0.25       # buried cleanly into ballast/roadbed

    # 1. Center crossing timbers between the rails (X = -0.635 .. +0.635, leaving 8.2 cm flangeways)
    for i in range(5):
        xc = -0.50 + i * 0.25
        pw = 0.232
        mat = 'crossing_wood' if i % 2 == 0 else 'tie_creo_a'
        mb.add_box(mat, xc - pw / 2, xc + pw / 2, -half_y, half_y, bot_z, top_z)
        # Beveled timber ends at +/-Y
        mb.add_ramp_box(mat, xc - pw / 2, xc + pw / 2,  half_y,  bevel_y, top_z, -0.17, 0.08, axis='y')
        mb.add_ramp_box(mat, xc - pw / 2, xc + pw / 2, -bevel_y, -half_y, -0.17, top_z, 0.08, axis='y')

    # 2. Outer crossing timbers outside both rails (|X| = 0.815 .. 1.655) + gravel-edge approach ramps
    for s in (-1, 1):
        for j in range(3):
            xc = s * (0.945 + j * 0.275)
            pw = 0.255
            mat = 'crossing_wood' if j % 2 == 0 else 'tie_creo_a'
            mb.add_box(mat, xc - pw / 2, xc + pw / 2, -half_y, half_y, bot_z, top_z)
            mb.add_ramp_box(mat, xc - pw / 2, xc + pw / 2,  half_y,  bevel_y, top_z, -0.17, 0.08, axis='y')
            mb.add_ramp_box(mat, xc - pw / 2, xc + pw / 2, -bevel_y, -half_y, -0.17, top_z, 0.08, axis='y')
        # Sloped outer timber apron tapering smoothly down to the gravel road surface
        if s > 0:
            mb.add_ramp_box('crossing_wood', 1.63, 2.35, -half_y, half_y, top_z - 0.01, -0.22, 0.09, axis='x')
        else:
            mb.add_ramp_box('crossing_wood', -2.35, -1.63, -half_y, half_y, -0.22, top_z - 0.01, 0.09, axis='x')

    # 3. Twin wooden Railroad Crossbuck signs on right-hand approach sides of the crossing
    for sx, sy in ((-3.30, -4.25), (3.30, 4.25)):
        # Weathered timber post (planted 0.55 m deep so it never floats on the road shoulder)
        mb.add_box('canopy_timber', sx - 0.07, sx + 0.07, sy - 0.07, sy + 0.07, -0.55, 3.05)
        mb.add_box('dark', sx - 0.08, sx + 0.08, sy - 0.08, sy + 0.08, 3.03, 3.09)  # post cap
        # Crossed white X-blades facing approaching road traffic (along +/-X)
        bx = sx + (0.09 if sx > 0 else -0.09)
        add_crossbuck_blade(mb, 'sign_white', bx, sy, 2.55, angle_deg=45.0)
        add_crossbuck_blade(mb, 'sign_white', bx + (0.038 if sx > 0 else -0.038), sy, 2.55, angle_deg=-45.0)
        # Center mounting bolt plate
        mb.add_box('dark', sx - 0.09 if sx > 0 else sx - 0.16, sx + 0.16 if sx > 0 else sx + 0.09, sy - 0.05, sy + 0.05, 2.50, 2.60)

    return mb


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    specs = [
        ('tie-stack-green.obj', tie_stack_green()),
        ('tie-stack-treated.obj', tie_stack_treated(layers=8, extra_top=False)),
        ('tie-stack-low.obj', tie_stack_treated(layers=4, extra_top=True)),
        ('wheel-loader.obj', wheel_loader()),
        ('tie-canopy.obj', tie_canopy()),
        ('yard-light-pole.obj', yard_light_pole()),
        ('grade-crossing.obj', grade_crossing()),
    ]
    for fn, mb in specs:
        path = os.path.join(OUT, fn)
        mb.write_obj(path)
        xs = [v[0] for v in mb.verts]
        ys = [v[1] for v in mb.verts]
        zs = [v[2] for v in mb.verts]
        print(f"Wrote {fn:24s}: {len(mb.verts):5d} verts | X=[{min(xs):.2f},{max(xs):.2f}] Y=[{min(ys):.2f},{max(ys):.2f}] Z=[{min(zs):.2f},{max(zs):.2f}]")
