"""
Scene 6 — Virtual Nodes on the Ring
Shows: How each physical node is placed multiple times using virtual nodes,
       creating a naturally interleaved and balanced ring.

Steps:
  1. Empty ring with title
  2. Add 4 virtual nodes for cache_node_0 (blue dots appear)
  3. Add 4 virtual nodes for cache_node_1 (green dots appear)
  4. Add 4 virtual nodes for cache_node_2 (orange dots appear)
  5. Draw small ownership arcs — now equal-ish for each physical node
  6. Bottom note: "In production: 150 virtual nodes per physical node"
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from manim import *

RING_R = 2.4
RING_CENTER = DOWN * 0.2

# 12 evenly-spaced slots clockwise from top.
# slot_to_angle: position increases clockwise = angle decreases
def slot_to_angle(slot, total=12):
    return PI / 2 - (slot / total) * TAU


# Physical node → virtual slots (evenly interleaved)
VNODE_SLOTS = {
    "cache_node_0": [0, 3, 6, 9],
    "cache_node_1": [1, 4, 7, 10],
    "cache_node_2": [2, 5, 8, 11],
}
COLORS = {
    "cache_node_0": BLUE,
    "cache_node_1": GREEN,
    "cache_node_2": ORANGE,
}


def ring_pt(angle, center=RING_CENTER, r=RING_R):
    return center + np.array([r * np.cos(angle), r * np.sin(angle), 0])


class VNodesRing(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Virtual Nodes on the Hash Ring", font_size=36, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=0.8)

        # ── Empty ring ─────────────────────────────────────────────────────────
        ring = Circle(radius=RING_R, color=WHITE, stroke_width=2)
        ring.move_to(RING_CENTER)
        self.play(Create(ring), run_time=0.8)
        self.wait(0.3)

        # ── Add virtual nodes for each physical node ───────────────────────────
        all_dots = {}
        intro_order = ["cache_node_0", "cache_node_1", "cache_node_2"]

        for pnode in intro_order:
            color = COLORS[pnode]
            slots = VNODE_SLOTS[pnode]

            announce = Text(
                f"Placing virtual nodes for {pnode}...",
                font_size=22, color=color,
            )
            announce.to_corner(UL).shift(DOWN * 0.9 + RIGHT * 0.1)
            self.play(FadeIn(announce), run_time=0.4)

            dots_for_node = []
            for i, slot in enumerate(slots):
                angle = slot_to_angle(slot)
                pt = ring_pt(angle)
                dot = Dot(pt, color=color, radius=0.12)
                vname = Text(f"vn{i}", font_size=13, color=color)
                vname.move_to(ring_pt(angle, r=RING_R + 0.38))
                dots_for_node.append((dot, vname))
                all_dots[slot] = (dot, vname, color)

            self.play(
                *[FadeIn(d, scale=0.4) for d, _ in dots_for_node],
                *[FadeIn(l) for _, l in dots_for_node],
                run_time=0.8,
            )
            self.wait(0.4)
            self.play(FadeOut(announce), run_time=0.3)

        self.wait(0.5)

        # ── Draw ownership arcs ────────────────────────────────────────────────
        # All 12 slots sorted clockwise — each dot owns the arc from prev to itself
        all_slots_sorted = sorted(all_dots.keys())  # already 0..11

        arcs = []
        for i, slot in enumerate(all_slots_sorted):
            prev_slot = all_slots_sorted[(i - 1) % 12]
            start_a = slot_to_angle(prev_slot)
            end_a = slot_to_angle(slot)
            # clockwise sweep
            diff = end_a - start_a
            sweep = diff if diff < 0 else diff - TAU

            _, _, color = all_dots[slot]
            arc = Arc(
                radius=RING_R, start_angle=start_a, angle=sweep,
                color=color, stroke_width=7,
                arc_center=RING_CENTER,
            )
            arcs.append(arc)

        self.play(*[Create(a) for a in arcs], run_time=2.0)
        self.wait(0.5)

        # ── Show that each physical node covers ~equal total arc ───────────────
        coverage_note = VGroup(
            Text("Each physical node owns ~4 small arcs", font_size=20, color=WHITE),
            Text("→  total coverage ≈ 33% per node", font_size=20, color=YELLOW),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        coverage_note.to_corner(DR).shift(UP * 0.5 + LEFT * 0.2)
        self.play(FadeIn(coverage_note), run_time=0.8)
        self.wait(0.5)

        # ── Production note ────────────────────────────────────────────────────
        prod_note = Text(
            "In production: 150 virtual nodes per physical node (450 total)",
            font_size=18, color=GRAY_B,
        )
        prod_note.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(prod_note), run_time=0.6)

        self.wait(2.5)
