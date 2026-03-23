"""
Scene 1 — Ring Layout
Shows: How nodes are placed on the ring and which arc each node owns.

Steps:
  1. Draw the circle with hash space label
  2. Add the 3 nodes one by one as colored dots with labels
  3. Fill ownership arcs with each node's color
  4. Show the arc percentage for each node
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from manim import *
from hash_utils import (
    NODE_DATA, RING_RADIUS, HASH_SPACE,
    position_to_angle, angle_to_point, arc_sweep, arc_midpoint_angle,
)


class RingLayout(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Consistent Hash Ring", font_size=38, color=WHITE)
        title.to_edge(UP, buff=0.3)

        subtitle = Text(
            "Hash space: 0 → 2³²  (4.3 billion positions)",
            font_size=22, color=GRAY_B,
        )
        subtitle.next_to(title, DOWN, buff=0.15)

        self.play(Write(title), run_time=0.8)
        self.play(FadeIn(subtitle), run_time=0.5)

        # ── Ring circle ────────────────────────────────────────────────────────
        ring = Circle(radius=RING_RADIUS, color=WHITE, stroke_width=2)
        ring.shift(DOWN * 0.3)  # nudge down to leave room for title

        self.play(Create(ring), run_time=1.2)
        self.wait(0.3)

        # ── Node setup ─────────────────────────────────────────────────────────
        node_names = ["cache_node_1", "cache_node_2", "cache_node_0"]

        angles = {n: position_to_angle(NODE_DATA[n]["position"]) for n in node_names}
        colors = {n: NODE_DATA[n]["color"] for n in node_names}

        # Order in which we introduce nodes (index order, not ring order)
        intro_order = ["cache_node_0", "cache_node_1", "cache_node_2"]

        dots = {}
        name_labels = {}

        # ── Introduce each node one by one ─────────────────────────────────────
        for name in intro_order:
            angle = angles[name]
            pt = ring.get_center() + angle_to_point(angle)

            dot = Dot(pt, color=colors[name], radius=0.13)
            lbl = Text(name, font_size=17, color=colors[name])
            lbl.move_to(ring.get_center() + angle_to_point(angle, RING_RADIUS + 0.58))

            self.play(FadeIn(dot, scale=0.5), FadeIn(lbl), run_time=0.6)
            dots[name] = dot
            name_labels[name] = lbl

        self.wait(0.5)

        # ── Draw ownership arcs ────────────────────────────────────────────────
        # Arc ownership: each node owns the arc FROM the previous node TO itself
        # (counterclockwise, i.e., increasing angle = increasing position)
        sorted_names = sorted(node_names, key=lambda n: angles[n], reverse=True)  # clockwise = descending angle
        # clockwise order: node_1 → node_2 → node_0

        # Actual arc sizes:
        #   cache_node_1: ~36%  (wraps from node_0 through 0 back to node_1)
        #   cache_node_2: ~48%  (node_1 → node_2)
        #   cache_node_0: ~16%  (node_2 → node_0)
        pct_labels_text = {
            "cache_node_1": "~36%",
            "cache_node_2": "~48%",
            "cache_node_0": "~16%",
        }

        arcs = []
        pct_labels = []

        for i, name in enumerate(sorted_names):
            prev = sorted_names[(i - 1) % len(sorted_names)]
            start_a = angles[prev]
            end_a = angles[name]
            sweep = arc_sweep(start_a, end_a)

            arc = Arc(
                radius=RING_RADIUS,
                start_angle=start_a,
                angle=sweep,
                color=colors[name],
                stroke_width=9,
                arc_center=ring.get_center(),
            )

            mid_a = arc_midpoint_angle(start_a, end_a)
            mid_pt = ring.get_center() + angle_to_point(mid_a, RING_RADIUS * 0.58)
            pct_lbl = Text(pct_labels_text[name], font_size=21, color=colors[name])
            pct_lbl.move_to(mid_pt)

            arcs.append(arc)
            pct_labels.append(pct_lbl)

        self.play(*[Create(a) for a in arcs], run_time=2.0)
        self.play(*[FadeIn(p) for p in pct_labels], run_time=0.8)

        # ── Bring dots back to front ───────────────────────────────────────────
        self.play(*[dot.animate.set_z_index(2) for dot in dots.values()], run_time=0.1)

        # ── Annotation: ring is ordered by hash position ───────────────────────
        note = Text(
            "Each node owns the arc up to its position on the ring",
            font_size=19, color=GRAY_B,
        )
        note.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(note), run_time=0.6)

        self.wait(2.5)
