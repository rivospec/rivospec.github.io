import math
import matplotlib.font_manager as fm
from matplotlib.textpath import TextPath
from matplotlib.path import Path

# Font named in the handoff: DejaVu Sans Bold (ships with matplotlib)
font_path = fm.findfont(fm.FontProperties(family='DejaVu Sans', weight='bold'))
prop_bold = fm.FontProperties(fname=font_path)

def text_to_svg_path(text, cx, y_baseline, font_size, letter_spacing, fill):
    """
    Convert text string into crisp centered SVG <path> outlines (no font dependency).
    """
    # Build individual glyphs with custom letter spacing
    glyph_paths = []
    cursor_x = 0.0
    for idx, ch in enumerate(text):
        tp = TextPath((0, 0), ch, size=font_size, prop=prop_bold)
        verts = tp.vertices
        codes = tp.codes
        bbox = tp.get_extents()
        # Advance width: use glyph width + letter_spacing
        # For 'I' or narrow chars, use a clean kerning advance
        w = bbox.width
        x_min = bbox.x0
        glyph_paths.append((verts, codes, cursor_x - x_min))
        cursor_x += w + letter_spacing

    total_w = cursor_x - letter_spacing
    start_x = cx - total_w / 2.0

    d_parts = []
    for verts, codes, x_off in glyph_paths:
        i = 0
        n = len(codes)
        while i < n:
            code = codes[i]
            if code == Path.MOVETO:
                x, y = verts[i]
                d_parts.append(f"M {start_x + x_off + x:.2f},{y_baseline - y:.2f}")
                i += 1
            elif code == Path.LINETO:
                x, y = verts[i]
                d_parts.append(f"L {start_x + x_off + x:.2f},{y_baseline - y:.2f}")
                i += 1
            elif code == Path.CURVE3:
                x1, y1 = verts[i]
                x2, y2 = verts[i+1]
                d_parts.append(
                    f"Q {start_x + x_off + x1:.2f},{y_baseline - y1:.2f} "
                    f"{start_x + x_off + x2:.2f},{y_baseline - y2:.2f}"
                )
                i += 2
            elif code == Path.CURVE4:
                x1, y1 = verts[i]
                x2, y2 = verts[i+1]
                x3, y3 = verts[i+2]
                d_parts.append(
                    f"C {start_x + x_off + x1:.2f},{y_baseline - y1:.2f} "
                    f"{start_x + x_off + x2:.2f},{y_baseline - y2:.2f} "
                    f"{start_x + x_off + x3:.2f},{y_baseline - y3:.2f}"
                )
                i += 3
            elif code == Path.CLOSEPOLY:
                d_parts.append("Z")
                i += 1
            else:
                i += 1

    return f'   <path d="{" ".join(d_parts)}" fill="{fill}"/>'

GRAY = "#3A4149"
ORANGE = "#FF5A1F"
BLUE = "#2563EB"
AMBER = "#FFB703"

def hex_outer_frame(cx, cy, R_out, R_in, accent_color, gap=4.5):
    angles = [math.radians(-90 + 60 * i) for i in range(6)]
    out_pts = [(cx + R_out * math.cos(a), cy + R_out * math.sin(a)) for a in angles]
    in_pts = [(cx + R_in * math.cos(a), cy + R_in * math.sin(a)) for a in angles]

    edges = [
        (5, 0, GRAY),
        (0, 1, GRAY),
        (1, 2, accent_color),
        (2, 3, accent_color),
        (3, 4, accent_color),
        (4, 5, GRAY),
    ]

    paths = []
    for i, j, col in edges:
        dx = out_pts[j][0] - out_pts[i][0]
        dy = out_pts[j][1] - out_pts[i][1]
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        d = gap
        p1 = (out_pts[i][0] + d * ux, out_pts[i][1] + d * uy)
        p2 = (out_pts[j][0] - d * ux, out_pts[j][1] - d * uy)
        p3 = (in_pts[j][0] - d * ux, in_pts[j][1] - d * uy)
        p4 = (in_pts[i][0] + d * ux, in_pts[i][1] + d * uy)
        d_str = f"M {p1[0]:.2f},{p1[1]:.2f} L {p2[0]:.2f},{p2[1]:.2f} L {p3[0]:.2f},{p3[1]:.2f} L {p4[0]:.2f},{p4[1]:.2f} Z"
        paths.append(f'    <path d="{d_str}" fill="{col}"/>')
    return "\n".join(paths)

def hardware_icon(cx, cy):
    ny = cy - 34
    nr = 27
    nut_pts = [
        f"{cx + nr * math.cos(math.radians(-90 + 60 * i)):.2f},{ny + nr * math.sin(math.radians(-90 + 60 * i)):.2f}"
        for i in range(6)
    ]
    nut_poly = " ".join(nut_pts)

    hy_bot = cy + 92
    hw = 21
    hy_side = hy_bot - hw * math.tan(math.radians(30))

    # Clean solid left/right handle halves meeting cleanly at x=cx (no gap, no overlapping round caps)
    left_handle = (
        f"M {cx:.2f},{cy+22:.2f} "
        f"L {cx:.2f},{hy_bot:.2f} "
        f"L {cx-hw:.2f},{hy_side:.2f} "
        f"L {cx-hw:.2f},{cy+34:.2f} "
        f"C {cx-hw:.2f},{cy+24:.2f} {cx-28:.2f},{cy+16:.2f} {cx-35:.2f},{cy+10:.2f} "
        f"C {cx-22:.2f},{cy+20:.2f} {cx-10:.2f},{cy+22:.2f} {cx:.2f},{cy+22:.2f} Z"
    )
    right_handle = (
        f"M {cx:.2f},{cy+22:.2f} "
        f"L {cx:.2f},{hy_bot:.2f} "
        f"L {cx+hw:.2f},{hy_side:.2f} "
        f"L {cx+hw:.2f},{cy+34:.2f} "
        f"C {cx+hw:.2f},{cy+24:.2f} {cx+28:.2f},{cy+16:.2f} {cx+35:.2f},{cy+10:.2f} "
        f"C {cx+22:.2f},{cy+20:.2f} {cx+10:.2f},{cy+22:.2f} {cx:.2f},{cy+22:.2f} Z"
    )

    # Outer jaw arcs with butt cap at bottom center so left (GRAY) and right (ORANGE) meet razor-clean at x=cx
    left_jaw_outer = (
        f"M {cx-34:.2f},{cy-76:.2f} "
        f"C {cx-56:.2f},{cy-62:.2f} {cx-62:.2f},{cy-24:.2f} {cx-46:.2f},{cy+2:.2f} "
        f"C {cx-36:.2f},{cy+18:.2f} {cx-18:.2f},{cy+27:.2f} {cx:.2f},{cy+27:.2f}"
    )
    right_jaw_outer = (
        f"M {cx+34:.2f},{cy-76:.2f} "
        f"C {cx+56:.2f},{cy-62:.2f} {cx+62:.2f},{cy-24:.2f} {cx+46:.2f},{cy+2:.2f} "
        f"C {cx+36:.2f},{cy+18:.2f} {cx+18:.2f},{cy+27:.2f} {cx:.2f},{cy+27:.2f}"
    )

    inner_jaw = (
        f"M {cx-34:.2f},{cy-76:.2f} "
        f"L {cx-34:.2f},{cy-18:.2f} "
        f"L {cx:.2f},{cy+2:.2f} "
        f"L {cx+34:.2f},{cy-18:.2f} "
        f"L {cx+34:.2f},{cy-76:.2f}"
    )

    return f"""    <!-- Hardware Wrench & Hex Nut -->
    <path d="{left_handle}" fill="{GRAY}"/>
    <path d="{right_handle}" fill="{ORANGE}"/>
    <path d="{left_jaw_outer}" fill="none" stroke="{GRAY}" stroke-width="10" stroke-linecap="butt" stroke-linejoin="round"/>
    <path d="{right_jaw_outer}" fill="none" stroke="{ORANGE}" stroke-width="10" stroke-linecap="butt" stroke-linejoin="round"/>
    <circle cx="{cx-34:.2f}" cy="{cy-76:.2f}" r="5" fill="{GRAY}"/>
    <circle cx="{cx+34:.2f}" cy="{cy-76:.2f}" r="5" fill="{ORANGE}"/>
    <path d="{inner_jaw}" fill="none" stroke="{GRAY}" stroke-width="8" stroke-linecap="round" stroke-linejoin="miter"/>
    <polygon points="{nut_poly}" fill="{ORANGE}"/>
    <circle cx="{cx:.2f}" cy="{ny:.2f}" r="11" fill="#FFFFFF"/>"""

def iso_pt(cx, cy, u, v, z=0):
    cos30 = math.cos(math.radians(30))
    sin30 = math.sin(math.radians(30))
    return (cx + (u - v) * cos30, cy + (u + v) * sin30 - z)

def pts_str(pts):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)

def goods_icon(cx, cy):
    def draw_tray(base_cy, color, is_top=True):
        s = 49.0
        h = 22.0
        w = 8.0
        g = 4.0

        t_top = iso_pt(cx, base_cy, -s, -s, h)
        t_right = iso_pt(cx, base_cy, s, -s, h)
        t_bot = iso_pt(cx, base_cy, s, s, h)
        t_left = iso_pt(cx, base_cy, -s, s, h)

        b_right = iso_pt(cx, base_cy, s, -s, 0)
        b_bot = iso_pt(cx, base_cy, s, s, 0)
        b_left = iso_pt(cx, base_cy, -s, s, 0)

        outer_silhouette = pts_str([t_top, t_right, b_right, b_bot, b_left, t_left])

        quads = [
            (-s+w, -g, -s+w, -g),
            (g, s-w, -s+w, -g),
            (-s+w, -g, g, s-w),
            (g, s-w, g, s-w),
        ]

        elems = []
        elems.append(f'      <polygon points="{outer_silhouette}" fill="{color}" stroke="{color}" stroke-width="5" stroke-linejoin="round"/>')
        elems.append(f'      <polyline points="{pts_str([t_left, t_bot, t_right])}" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linejoin="round"/>')
        elems.append(f'      <line x1="{t_bot[0]:.2f}" y1="{t_bot[1]:.2f}" x2="{b_bot[0]:.2f}" y2="{b_bot[1]:.2f}" stroke="#FFFFFF" stroke-width="2.5"/>')

        for frac in [0.35, 0.70]:
            p1 = iso_pt(cx, base_cy, -s + 2*s*frac - 8, s, 0)
            p2 = iso_pt(cx, base_cy, -s + 2*s*frac + 8, s, 0)
            p3 = iso_pt(cx, base_cy, -s + 2*s*frac + 8, s, 6)
            p4 = iso_pt(cx, base_cy, -s + 2*s*frac - 8, s, 6)
            elems.append(f'      <polygon points="{pts_str([p1, p2, p3, p4])}" fill="#FFFFFF"/>')

            q1 = iso_pt(cx, base_cy, s, -s + 2*s*frac - 8, 0)
            q2 = iso_pt(cx, base_cy, s, -s + 2*s*frac + 8, 0)
            q3 = iso_pt(cx, base_cy, s, -s + 2*s*frac + 8, 6)
            q4 = iso_pt(cx, base_cy, s, -s + 2*s*frac - 8, 6)
            elems.append(f'      <polygon points="{pts_str([q1, q2, q3, q4])}" fill="#FFFFFF"/>')

        for u1, u2, v1, v2 in quads:
            p_top = iso_pt(cx, base_cy, u1, v1, h)
            p_right = iso_pt(cx, base_cy, u2, v1, h)
            p_bot = iso_pt(cx, base_cy, u2, v2, h)
            p_left = iso_pt(cx, base_cy, u1, v2, h)
            elems.append(f'      <polygon points="{pts_str([p_top, p_right, p_bot, p_left])}" fill="#FFFFFF"/>')

            if is_top:
                # Inner dark pocket cleanly inset inside the white rim
                m = 3.2
                in_top = iso_pt(cx, base_cy, u1+m, v1+m, h)
                in_right = iso_pt(cx, base_cy, u2-m, v1+m, h)
                in_bot = iso_pt(cx, base_cy, u2-m, v2-m, h)
                in_left = iso_pt(cx, base_cy, u1+m, v2-m, h)
                elems.append(f'      <polygon points="{pts_str([in_top, in_right, in_bot, in_left])}" fill="{color}"/>')

                # Inner 3D corner depth lines strictly bounded inside the pocket!
                # Back vertical edge drops straight down from in_top by depth d_in,
                # then goes along floor to the inner left/right pocket walls.
                d_in = 13.0
                # Floor corner in (u,v,z) is (u1+m, v1+m, h - d_in) -> in 2D that is (in_top.x, in_top.y + d_in)
                # It stays inside the diamond as long as it's above in_bot.
                f_back = iso_pt(cx, base_cy, u1+m, v1+m, h - d_in)
                # Intersect floor edges with front walls: u increases by (u2-u1-2m - d_in) in iso projection!
                # In isometric, moving z down by d_in is equivalent to moving (u, v) by (+d_in, +d_in).
                # So the floor corner projects to the same 2D point as (u1+m+d_in, v1+m+d_in, h)!
                # Therefore, to stay strictly inside the pocket [u1+m, u2-m] x [v1+m, v2-m]:
                u_f = u1 + m + d_in
                v_f = v1 + m + d_in
                if u_f < u2 - m and v_f < v2 - m:
                    f_r = iso_pt(cx, base_cy, u2 - m, v_f, h)
                    f_l = iso_pt(cx, base_cy, u_f, v2 - m, h)
                    elems.append(f'      <line x1="{in_top[0]:.2f}" y1="{in_top[1]:.2f}" x2="{f_back[0]:.2f}" y2="{f_back[1]:.2f}" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>')
                    elems.append(f'      <line x1="{f_back[0]:.2f}" y1="{f_back[1]:.2f}" x2="{f_r[0]:.2f}" y2="{f_r[1]:.2f}" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>')
                    elems.append(f'      <line x1="{f_back[0]:.2f}" y1="{f_back[1]:.2f}" x2="{f_l[0]:.2f}" y2="{f_l[1]:.2f}" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>')

        return "\n".join(elems)

    bottom_tray = draw_tray(cy + 46, BLUE, is_top=False)
    s = 52.0
    h = 22.0
    bc = cy - 10
    halo_pts = pts_str([
        iso_pt(cx, bc, -s, -s, h),
        iso_pt(cx, bc, s, -s, h),
        iso_pt(cx, bc, s, -s, -4),
        iso_pt(cx, bc, s, s, -4),
        iso_pt(cx, bc, -s, s, -4),
        iso_pt(cx, bc, -s, s, h),
    ])
    top_tray = draw_tray(bc, GRAY, is_top=True)

    return f"""    <!-- Goods Stacked Modular 2x2 Trays -->
    <g id="goods-bottom-tray">
{bottom_tray}
    </g>
    <polygon points="{halo_pts}" fill="#FFFFFF"/>
    <g id="goods-top-tray">
{top_tray}
    </g>"""

def glow_icon(cx, cy):
    elems = []
    num_rays = 18
    for i in range(num_rays):
        deg = -90 + i * (360 / num_rays)
        rad = math.radians(deg)
        rel = abs(((deg + 30) % 60) - 30)
        hex_r = 86.0 / math.cos(math.radians(rel))
        r_start = 52.0 if (i % 3 != 0) else 56.0
        r_end = min(hex_r, 92.0) if (i % 3 == 0) else min(hex_r - 4.0, 82.0)
        x1 = cx + r_start * math.cos(rad)
        y1 = cy + r_start * math.sin(rad)
        x2 = cx + r_end * math.cos(rad)
        y2 = cy + r_end * math.sin(rad)
        elems.append(f'    <line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{AMBER}" stroke-width="3.2" stroke-linecap="round"/>')

    r_core = 24.0
    core_pts = [
        (cx + r_core * math.cos(math.radians(-90 + 60 * i)),
         cy + r_core * math.sin(math.radians(-90 + 60 * i)))
        for i in range(6)
    ]
    elems.append(f'    <polygon points="{pts_str(core_pts)}" fill="{AMBER}"/>')

    r_cube = 44.0
    c_pts = [
        (cx + r_cube * math.cos(math.radians(-90 + 60 * i)),
         cy + r_cube * math.sin(math.radians(-90 + 60 * i)))
        for i in range(6)
    ]
    for idx in [0, 2, 4]:
        px, py = c_pts[idx]
        elems.append(f'    <line x1="{cx:.2f}" y1="{cy:.2f}" x2="{px:.2f}" y2="{py:.2f}" stroke="{AMBER}" stroke-width="2.6" stroke-dasharray="5,5" stroke-linecap="round"/>')

    elems.append(f'    <polygon points="{pts_str(c_pts)}" fill="none" stroke="{GRAY}" stroke-width="3.6" stroke-linejoin="round"/>')

    for idx in [1, 3, 5]:
        px, py = c_pts[idx]
        elems.append(f'    <line x1="{cx:.2f}" y1="{cy:.2f}" x2="{px:.2f}" y2="{py:.2f}" stroke="{GRAY}" stroke-width="3.6" stroke-linecap="round"/>')

    return "\n".join(elems)

def build_logo_group(group_id, cx, cy, accent, sub_label, icon_svg):
    frame = hex_outer_frame(cx, cy, R_out=126, R_in=112, accent_color=accent, gap=4.5)
    t_main = text_to_svg_path("RIVOSPEC", cx, cy + 178, font_size=40, letter_spacing=4.5, fill=GRAY)
    t_sub = text_to_svg_path(sub_label, cx, cy + 214, font_size=21, letter_spacing=6.0, fill=accent)
    return f""" <g id="{group_id}">
{frame}
{icon_svg}
    <!-- Outlined Vector Wordmark -->
{t_main}
{t_sub}
  </g>"""

# Combined 16:9 Suite SVG
W, H = 1280, 620
cy = 235
centers = [235, 640, 1045]

g_hw = build_logo_group("rivospec-hardware", centers[0], cy, ORANGE, "HARDWARE", hardware_icon(centers[0], cy))
g_gd = build_logo_group("rivospec-goods", centers[1], cy, BLUE, "GOODS", goods_icon(centers[1], cy))
g_gl = build_logo_group("rivospec-glow", centers[2], cy, AMBER, "GLOW", glow_icon(centers[2], cy))

suite_svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <title>RivoSpec Brand Logo Suite — Hardware, Goods, Glow</title>
{g_hw}
{g_gd}
{g_gl}
</svg>
"""

with open("rivospec_logo_suite.svg", "w", encoding="utf-8") as f:
    f.write(suite_svg)

# Individual square SVGs
for fname, gid, accent, label, icon_fn in [
    ("rivospec_hardware.svg", "rivospec-hardware", ORANGE, "HARDWARE", hardware_icon),
    ("rivospec_goods.svg", "rivospec-goods", BLUE, "GOODS", goods_icon),
    ("rivospec_glow.svg", "rivospec-glow", AMBER, "GLOW", glow_icon),
]:
    icx, icy = 250, 195
    grp = build_logo_group(gid, icx, icy, accent, label, icon_fn(icx, icy))
    single_svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 470" width="500" height="470">
  <title>RivoSpec {label.title()} Logo</title>
{grp}
</svg>
"""
    with open(fname, "w", encoding="utf-8") as f:
        f.write(single_svg)

print("Polished v2 SVGs with outlined vector typography generated successfully.")