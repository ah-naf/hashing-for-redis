"""
Scene 3 — Adding a Node
Shows: cache_node_3 appears on the ring and steals only the adjacent arc from cache_node_2.

Steps:
  1. Ring with 3 nodes and colored arcs (node_2's orange arc is the largest at ~48%)
  2. "Adding cache_node_3..." text appears
  3. Purple dot appears at node_3's position (between node_1 and node_2)
  4. node_2's big arc is replaced by:
       - small purple arc (node_1 → node_3) — the stolen portion
       - shorter orange arc (node_3 → node_2) — what remains for node_2
  5. Counter: "107 / 1000 keys moved  (10.7%)"
  6. "893 keys untouched" confirmation
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from manim import *
from hash_utils import (
    NODE_DATA, RING_RADIUS,
    position_to_angle, angle_to_point, arc_sweep, arc_midpoint_angle,
)


class AddNode(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Adding a 4th Node", font_size=38, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=0.7)

        ring_center = DOWN * 0.3

        # ── Build 3-node ring ──────────────────────────────────────────────────
        ring = Circle(radius=RING_RADIUS, color=WHITE, stroke_width=2)
        ring.move_to(ring_center)

        node_names_3 = ["cache_node_1", "cache_node_2", "cache_node_0"]
        angles = {n: position_to_angle(NODE_DATA[n]["position"]) for n in NODE_DATA}
        colors = {n: NODE_DATA[n]["color"] for n in NODE_DATA}
        sorted_3 = sorted(node_names_3, key=lambda n: angles[n], reverse=True)  # clockwise = descending angle
        # clockwise order: node_1 → node_2 → node_0

        # Arcs for 3-node ring
        arc_mobs = {}
        for i, name in enumerate(sorted_3):
            prev = sorted_3[(i - 1) % len(sorted_3)]
            start_a = angles[prev]
            end_a = angles[name]
            sweep = arc_sweep(start_a, end_a)
            arc = Arc(
                radius=RING_RADIUS, start_angle=start_a, angle=sweep,
                color=colors[name], stroke_width=9,
                arc_center=ring_center,
            )
            arc_mobs[name] = arc

        dot_mobs = {}
        lbl_mobs = {}
        for name in node_names_3:
            pt = ring_center + angle_to_point(angles[name])
            dot = Dot(pt, color=colors[name], radius=0.13)
            lbl = Text(name, font_size=16, color=colors[name])
            lbl.move_to(ring_center + angle_to_point(angles[name], RING_RADIUS + 0.55))
            dot_mobs[name] = dot
            lbl_mobs[name] = lbl

        self.add(ring, *arc_mobs.values(), *dot_mobs.values(), *lbl_mobs.values())
        self.wait(0.8)

        # ── Annotate node_2's large arc ────────────────────────────────────────
        node2_arc_mid = arc_midpoint_angle(angles["cache_node_1"], angles["cache_node_2"])
        node2_inner_pt = ring_center + angle_to_point(node2_arc_mid, RING_RADIUS * 0.55)
        node2_pct = Text("~48%", font_size=22, color=ORANGE)
        node2_pct.move_to(node2_inner_pt)
        self.play(FadeIn(node2_pct), run_time=0.5)
        self.wait(0.6)

        # ── "Adding cache_node_3..." ───────────────────────────────────────────
        adding_text = Text("Adding cache_node_3...", font_size=24, color=PURPLE)
        adding_text.to_corner(UL).shift(DOWN * 0.9 + RIGHT * 0.1)
        self.play(Write(adding_text), run_time=0.7)
        self.wait(0.4)

        # ── New node dot appears ───────────────────────────────────────────────
        n3_angle = angles["cache_node_3"]
        n3_pt = ring_center + angle_to_point(n3_angle)

        n3_dot = Dot(n3_pt, color=PURPLE, radius=0.13)
        n3_lbl = Text("cache_node_3", font_size=16, color=PURPLE)
        n3_lbl.move_to(ring_center + angle_to_point(n3_angle, RING_RADIUS + 0.55))

        self.play(
            FadeIn(n3_dot, scale=0.3),
            FadeIn(n3_lbl),
            run_time=0.7,
        )
        self.play(Flash(n3_dot, color=PURPLE, line_length=0.2, num_lines=10), run_time=0.5)
        self.wait(0.4)

        # ── Split node_2's arc into stolen (purple) + remaining (orange) ────────
        # node_3 sits at angle 132.1°, between node_1 (102.6°) and node_2 (275°)
        #
        # Stolen arc  : from node_1 (102.6°) to node_3 (132.1°)  → now purple
        # Remaining arc: from node_3 (132.1°) to node_2 (275°)    → still orange

        stolen_sweep = arc_sweep(angles["cache_node_1"], n3_angle)
        stolen_arc = Arc(
            radius=RING_RADIUS, start_angle=angles["cache_node_1"], angle=stolen_sweep,
            color=PURPLE, stroke_width=9,
            arc_center=ring_center,
        )

        remaining_sweep = arc_sweep(n3_angle, angles["cache_node_2"])
        remaining_arc = Arc(
            radius=RING_RADIUS, start_angle=n3_angle, angle=remaining_sweep,
            color=ORANGE, stroke_width=9,
            arc_center=ring_center,
        )

        # Fade out old node_2 arc and old pct label, fade in the two new arcs
        self.play(
            FadeOut(arc_mobs["cache_node_2"]),
            FadeOut(node2_pct),
            run_time=0.4,
        )
        self.play(
            FadeIn(stolen_arc),
            FadeIn(remaining_arc),
            run_time=0.8,
        )

        # Label the stolen portion
        stolen_mid = arc_midpoint_angle(angles["cache_node_1"], n3_angle)
        stolen_inner = ring_center + angle_to_point(stolen_mid, RING_RADIUS * 0.6)
        stolen_lbl = Text("stolen\narc", font_size=16, color=PURPLE)
        stolen_lbl.move_to(stolen_inner)
        self.play(FadeIn(stolen_lbl), run_time=0.5)
        self.wait(0.5)

        # ── Counter: keys moved ────────────────────────────────────────────────
        moved_label = Text("Keys moved:", font_size=22, color=WHITE)
        moved_count = Text("107 / 1000  (10.7%)", font_size=26, color=RED)
        stayed_label = Text("Keys untouched:", font_size=22, color=WHITE)
        stayed_count = Text("893 / 1000  (89.3%)", font_size=26, color=GREEN)

        stats = VGroup(
            VGroup(moved_label, moved_count).arrange(RIGHT, buff=0.2),
            VGroup(stayed_label, stayed_count).arrange(RIGHT, buff=0.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        stats.to_corner(UR).shift(DOWN * 1.0 + LEFT * 0.1)

        self.play(FadeIn(stats[0]), run_time=0.6)
        self.wait(0.3)
        self.play(FadeIn(stats[1]), run_time=0.6)

        # ── Callout: only one arc was affected ─────────────────────────────────
        note = Text(
            "Only keys in the new node's arc moved.\nEverything else stayed put.",
            font_size=19, color=GRAY_B, line_spacing=1.3,
        )
        note.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(note), run_time=0.6)

        self.wait(2.5)
