from manim import *
import numpy as np

HASH_SPACE = 2**32  # 4,294,967,296

RING_RADIUS = 2.5

# Actual positions computed from SHA-256 of node names (first 8 hex chars % 2^32)
NODE_DATA = {
    "cache_node_0": {"position": 3_964_236_429, "color": BLUE},
    "cache_node_1": {"position": 1_224_864_742, "color": GREEN},
    "cache_node_2": {"position": 3_281_498_950, "color": ORANGE},
    "cache_node_3": {"position": 1_576_998_339, "color": PURPLE},
}

# Actual key positions
KEY_DATA = {
    "product_1": {"position": 2_271_713_517, "color": YELLOW},
}


def position_to_angle(position):
    """
    Map a hash ring position to a Manim angle.

    Starts at the top of the ring (PI/2 = 12 o'clock) and increases clockwise,
    matching the conventional consistent-hashing diagram.
    Clockwise = decreasing angle in Manim's coordinate system.
    """
    ratio = position / HASH_SPACE
    return PI / 2 - ratio * TAU  # TAU = 2*PI


def angle_to_point(angle, radius=RING_RADIUS):
    """Return the (x, y, 0) point on the ring at the given angle."""
    return np.array([radius * np.cos(angle), radius * np.sin(angle), 0])


def arc_sweep(start_angle, end_angle):
    """
    Return the clockwise sweep angle from start_angle to end_angle.
    Always negative (clockwise in Manim's convention).
    """
    diff = end_angle - start_angle
    if diff < 0:
        return diff          # already clockwise, no wrap
    return diff - TAU        # crosses the 12-o'clock seam, still clockwise


def arc_midpoint_angle(start_angle, end_angle):
    """Return the angle at the midpoint of the clockwise arc."""
    return start_angle + arc_sweep(start_angle, end_angle) / 2


def build_ring_group(node_names, ring_radius=RING_RADIUS, label_offset=0.55, font_size=18):
    """
    Build a VGroup containing:
      - the ring circle
      - ownership arcs (colored by node)
      - node dots
      - node name labels

    Returns (group, dots_dict, arcs_dict) where dicts map node name -> mobject.
    """
    ring = Circle(radius=ring_radius, color=WHITE, stroke_width=2)

    angles = {n: position_to_angle(NODE_DATA[n]["position"]) for n in node_names}
    colors = {n: NODE_DATA[n]["color"] for n in node_names}
    sorted_names = sorted(node_names, key=lambda n: angles[n], reverse=True)  # clockwise = descending angle

    arcs = {}
    dots = {}
    labels = {}

    for i, name in enumerate(sorted_names):
        prev = sorted_names[(i - 1) % len(sorted_names)]
        start_a = angles[prev]
        end_a = angles[name]
        sweep = arc_sweep(start_a, end_a)

        arc = Arc(
            radius=ring_radius,
            start_angle=start_a,
            angle=sweep,
            color=colors[name],
            stroke_width=9,
        )
        arcs[name] = arc

    for name in node_names:
        angle = angles[name]
        dot = Dot(angle_to_point(angle, ring_radius), color=colors[name], radius=0.13)
        lbl = Text(name, font_size=font_size, color=colors[name])
        lbl.move_to(angle_to_point(angle, ring_radius + label_offset))
        dots[name] = dot
        labels[name] = lbl

    all_mobs = [ring] + list(arcs.values()) + list(dots.values()) + list(labels.values())
    group = VGroup(*all_mobs)

    return group, dots, arcs, labels, ring
