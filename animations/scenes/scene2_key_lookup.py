"""
Scene 2 — Key Lookup
Shows: How 'product_1' is hashed to a position and routed to cache_node_2.

Steps:
  1. Ring with 3 nodes already set up (added instantly)
  2. Key name and hash appear in info panel
  3. Key dot appears on ring at its position
  4. Lookup arc sweeps counterclockwise from key to the next node
  5. cache_node_2 flashes, result text appears
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from manim import *
from hash_utils import (
    NODE_DATA, KEY_DATA, RING_RADIUS, HASH_SPACE,
    position_to_angle, angle_to_point, arc_sweep, arc_midpoint_angle,
)


class KeyLookup(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Key Lookup on the Ring", font_size=38, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=0.7)

        # ── Build ring (add without animation — it's background) ───────────────
        ring_center = DOWN * 0.3
        ring = Circle(radius=RING_RADIUS, color=WHITE, stroke_width=2)
        ring.move_to(ring_center)

        node_names = ["cache_node_1", "cache_node_2", "cache_node_0"]
        angles = {n: position_to_angle(NODE_DATA[n]["position"]) for n in node_names}
        colors = {n: NODE_DATA[n]["color"] for n in node_names}
        sorted_names = sorted(node_names, key=lambda n: angles[n], reverse=True)  # clockwise = descending angle

        # Arcs
        arc_mobs = {}
        for i, name in enumerate(sorted_names):
            prev = sorted_names[(i - 1) % len(sorted_names)]
            start_a = angles[prev]
            end_a = angles[name]
            sweep = arc_sweep(start_a, end_a)
            arc = Arc(
                radius=RING_RADIUS, start_angle=start_a, angle=sweep,
                color=colors[name], stroke_width=9,
                arc_center=ring_center,
            )
            arc_mobs[name] = arc

        # Dots and labels
        dot_mobs = {}
        lbl_mobs = {}
        for name in node_names:
            angle = angles[name]
            pt = ring_center + angle_to_point(angle)
            dot = Dot(pt, color=colors[name], radius=0.13)
            lbl = Text(name, font_size=16, color=colors[name])
            lbl.move_to(ring_center + angle_to_point(angle, RING_RADIUS + 0.55))
            dot_mobs[name] = dot
            lbl_mobs[name] = lbl

        self.add(ring, *arc_mobs.values(), *dot_mobs.values(), *lbl_mobs.values())
        self.wait(0.5)

        # ── Info panel (top-left) ──────────────────────────────────────────────
        key_name = "product_1"
        key_pos = KEY_DATA[key_name]["position"]
        key_color = KEY_DATA[key_name]["color"]
        key_angle = position_to_angle(key_pos)

        ratio_pct = key_pos / HASH_SPACE * 100

        line1 = Text(f'key = "{key_name}"', font_size=23, color=WHITE)
        line2 = Text(f"hash  =  {key_pos:,}", font_size=20, color=key_color)
        line3 = Text(f"position on ring  ≈  {ratio_pct:.1f}%", font_size=20, color=key_color)

        info = VGroup(line1, line2, line3).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        info.to_corner(UL).shift(DOWN * 0.9 + RIGHT * 0.1)

        self.play(FadeIn(line1), run_time=0.5)
        self.wait(0.2)
        self.play(FadeIn(line2), run_time=0.4)
        self.play(FadeIn(line3), run_time=0.4)
        self.wait(0.4)

        # ── Key dot appears on ring ────────────────────────────────────────────
        key_pt = ring_center + angle_to_point(key_angle)
        key_dot = Dot(key_pt, color=key_color, radius=0.15)
        key_ring_lbl = Text(key_name, font_size=16, color=key_color)
        key_ring_lbl.move_to(ring_center + angle_to_point(key_angle, RING_RADIUS + 0.52))

        self.play(FadeIn(key_dot, scale=0.3), FadeIn(key_ring_lbl), run_time=0.7)
        self.wait(0.5)

        # ── Lookup arc: sweep from key position counterclockwise to cache_node_2 ─
        # product_1 at 190.4° → cache_node_2 at 275.0°
        # (cache_node_2 is the first node with position >= product_1's position)
        node2_angle = angles["cache_node_2"]
        sweep = arc_sweep(key_angle, node2_angle)

        lookup_arc = Arc(
            radius=RING_RADIUS + 0.12,  # slightly outside ring so it's visible
            start_angle=key_angle,
            angle=sweep,
            color=key_color,
            stroke_width=4,
            arc_center=ring_center,
        )

        arrow_tip = angle_to_point(node2_angle, RING_RADIUS + 0.12) + ring_center
        arrow_label = Text("next node →", font_size=18, color=key_color)
        arrow_label.next_to(lookup_arc, LEFT, buff=0.15)

        self.play(Create(lookup_arc), run_time=1.4)
        self.play(FadeIn(arrow_label), run_time=0.4)
        self.wait(0.3)

        # ── Highlight cache_node_2 ─────────────────────────────────────────────
        target_dot = dot_mobs["cache_node_2"]
        self.play(
            Indicate(target_dot, scale_factor=2.5, color=WHITE),
            run_time=0.8,
        )
        self.play(Flash(target_dot, color=ORANGE, line_length=0.25, num_lines=12), run_time=0.6)

        # ── Result text ────────────────────────────────────────────────────────
        result = Text('→  stored on  cache_node_2', font_size=24, color=ORANGE)
        result.to_corner(DR).shift(UP * 0.2 + LEFT * 0.1)
        self.play(Write(result), run_time=0.7)

        self.wait(2.5)
