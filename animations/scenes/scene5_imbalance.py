"""
Scene 5 — The Load Imbalance Problem
Shows: 3-node ring with uneven arc sizes + bar chart showing the resulting load imbalance.

Steps:
  1. Draw the ring on the left with 3 nodes and colored arcs (36%, 48%, 16%)
  2. Draw a bar chart on the right showing requests per node
  3. Highlight the problem: one node handles 3x more than another
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from manim import *
from hash_utils import (
    NODE_DATA, RING_RADIUS,
    position_to_angle, angle_to_point, arc_sweep, arc_midpoint_angle,
)

SMALL_R = 2.0


class Imbalance(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("The Load Imbalance Problem", font_size=36, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=0.8)

        ring_center = LEFT * 3.0 + DOWN * 0.2

        # ── Ring circle ────────────────────────────────────────────────────────
        ring = Circle(radius=SMALL_R, color=WHITE, stroke_width=2)
        ring.move_to(ring_center)
        self.play(Create(ring), run_time=0.8)

        # ── Node setup ─────────────────────────────────────────────────────────
        node_names = ["cache_node_0", "cache_node_1", "cache_node_2"]
        angles = {n: position_to_angle(NODE_DATA[n]["position"]) for n in node_names}
        colors = {n: NODE_DATA[n]["color"] for n in node_names}

        # Add node dots + short labels
        for name in node_names:
            angle = angles[name]
            pt = ring_center + np.array([SMALL_R * np.cos(angle), SMALL_R * np.sin(angle), 0])
            dot = Dot(pt, color=colors[name], radius=0.11)
            short = name.replace("cache_node_", "n")
            lbl = Text(short, font_size=15, color=colors[name])
            lbl_pt = ring_center + np.array([(SMALL_R + 0.42) * np.cos(angle), (SMALL_R + 0.42) * np.sin(angle), 0])
            lbl.move_to(lbl_pt)
            self.play(FadeIn(dot), FadeIn(lbl), run_time=0.3)

        # ── Ownership arcs ─────────────────────────────────────────────────────
        sorted_names = sorted(node_names, key=lambda n: angles[n], reverse=True)
        arc_pcts = {
            "cache_node_1": "36%",
            "cache_node_2": "48%",
            "cache_node_0": "16%",
        }

        arcs = {}
        for i, name in enumerate(sorted_names):
            prev = sorted_names[(i - 1) % len(sorted_names)]
            start_a = angles[prev]
            end_a = angles[name]
            sweep = arc_sweep(start_a, end_a)
            arc = Arc(
                radius=SMALL_R, start_angle=start_a, angle=sweep,
                color=colors[name], stroke_width=8,
                arc_center=ring_center,
            )
            arcs[name] = arc

        self.play(*[Create(a) for a in arcs.values()], run_time=1.5)

        # Arc percentage labels
        for i, name in enumerate(sorted_names):
            prev = sorted_names[(i - 1) % len(sorted_names)]
            mid_a = arc_midpoint_angle(angles[prev], angles[name])
            r_inner = SMALL_R * 0.56
            pt = ring_center + np.array([r_inner * np.cos(mid_a), r_inner * np.sin(mid_a), 0])
            lbl = Text(arc_pcts[name], font_size=18, color=colors[name], weight=BOLD)
            lbl.move_to(pt)
            self.play(FadeIn(lbl), run_time=0.3)

        # ── Bar chart (right side) ──────────────────────────────────────────────
        bar_data = [
            ("node_0", 0.16, BLUE),
            ("node_1", 0.36, GREEN),
            ("node_2", 0.48, ORANGE),
        ]

        max_bar_height = 2.6
        bar_width = 0.75
        bar_x_start = 0.5
        bar_y_base = -1.6
        bar_spacing = 1.3

        bar_title = Text("Requests handled", font_size=20, color=GRAY_B)
        bar_title.move_to(np.array([bar_x_start + bar_spacing, bar_y_base + max_bar_height + 0.55, 0]))
        self.play(FadeIn(bar_title), run_time=0.4)

        # Baseline
        baseline = Line(
            np.array([bar_x_start - 0.3, bar_y_base, 0]),
            np.array([bar_x_start + bar_spacing * 3, bar_y_base, 0]),
            color=GRAY, stroke_width=1,
        )
        self.play(Create(baseline), run_time=0.3)

        for i, (name, pct, color) in enumerate(bar_data):
            height = pct * max_bar_height
            bar_x = bar_x_start + i * bar_spacing
            bar = Rectangle(width=bar_width, height=height, fill_color=color, fill_opacity=0.7)
            bar.set_stroke(color=color, width=1)
            bar.move_to(np.array([bar_x, bar_y_base + height / 2, 0]))

            name_lbl = Text(name, font_size=14, color=color)
            name_lbl.move_to(np.array([bar_x, bar_y_base - 0.3, 0]))

            pct_lbl = Text(f"{int(pct * 100)}%", font_size=17, color=color, weight=BOLD)
            pct_lbl.move_to(np.array([bar_x, bar_y_base + height + 0.22, 0]))

            self.play(GrowFromEdge(bar, DOWN), run_time=0.6)
            self.play(FadeIn(name_lbl), FadeIn(pct_lbl), run_time=0.3)

        # ── Problem callout ────────────────────────────────────────────────────
        problem = Text("node_2 handles 3× more load than node_0!", font_size=21, color=RED)
        problem.to_edge(DOWN, buff=0.3)
        self.play(Write(problem), run_time=0.8)
        self.wait(2.5)
