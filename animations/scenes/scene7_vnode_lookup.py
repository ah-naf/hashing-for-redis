"""
Scene 7 — Key Lookup with Virtual Nodes
Shows: How a key is routed to a physical node through the virtual node ring.

Steps:
  1. Ring with 12 virtual nodes already set up (4 per physical node)
  2. Key "product_42" appears, hashes to a position between slot 4 and slot 5
  3. Yellow dot appears on the ring at that position
  4. Clockwise sweep finds the nearest virtual node (slot 5 = orange = cache_node_2)
  5. Mapping shown: virtual node → cache_node_2
  6. Note: "The Redis instance doesn't know about virtual nodes"
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from manim import *

RING_R = 2.4
RING_CENTER = DOWN * 0.3


def slot_to_angle(slot, total=12):
    return PI / 2 - (slot / total) * TAU


def ring_pt(angle, center=RING_CENTER, r=RING_R):
    return center + np.array([r * np.cos(angle), r * np.sin(angle), 0])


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


class VNodeLookup(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Key Lookup with Virtual Nodes", font_size=36, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=0.7)

        # ── Build the ring instantly ───────────────────────────────────────────
        ring = Circle(radius=RING_R, color=WHITE, stroke_width=2)
        ring.move_to(RING_CENTER)

        all_slots = {}
        dots_group = VGroup()
        arcs_group = VGroup()
        labels_group = VGroup()

        for pnode, slots in VNODE_SLOTS.items():
            color = COLORS[pnode]
            for i, slot in enumerate(slots):
                angle = slot_to_angle(slot)
                pt = ring_pt(angle)
                dot = Dot(pt, color=color, radius=0.12)
                lbl = Text(f"vn{i}", font_size=12, color=color)
                lbl.move_to(ring_pt(angle, r=RING_R + 0.36))
                dots_group.add(dot)
                labels_group.add(lbl)
                all_slots[slot] = (dot, color)

        # Arcs
        sorted_slots = sorted(all_slots.keys())
        for i, slot in enumerate(sorted_slots):
            prev_slot = sorted_slots[(i - 1) % 12]
            start_a = slot_to_angle(prev_slot)
            end_a = slot_to_angle(slot)
            diff = end_a - start_a
            sweep = diff if diff < 0 else diff - TAU
            _, color = all_slots[slot]
            arc = Arc(
                radius=RING_R, start_angle=start_a, angle=sweep,
                color=color, stroke_width=7,
                arc_center=RING_CENTER,
            )
            arcs_group.add(arc)

        self.add(ring, arcs_group, dots_group, labels_group)
        self.wait(0.5)

        # ── Key info panel ─────────────────────────────────────────────────────
        key_name = "product_42"
        # Key hashes to a position between slot 4 and slot 5
        key_angle = slot_to_angle(4) + (slot_to_angle(5) - slot_to_angle(4)) * 0.6

        line1 = Text(f'key = "{key_name}"', font_size=22, color=WHITE)
        line2 = Text("hash → position between slot 4 and slot 5", font_size=18, color=YELLOW)
        info = VGroup(line1, line2).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        info.to_corner(UL).shift(DOWN * 0.9 + RIGHT * 0.1)

        self.play(FadeIn(line1), run_time=0.5)
        self.play(FadeIn(line2), run_time=0.4)
        self.wait(0.3)

        # ── Key dot appears on ring ────────────────────────────────────────────
        key_pt = ring_pt(key_angle)
        key_dot = Dot(key_pt, color=YELLOW, radius=0.14)
        key_lbl = Text(key_name, font_size=15, color=YELLOW)
        key_lbl.move_to(ring_pt(key_angle, r=RING_R + 0.52))

        self.play(FadeIn(key_dot, scale=0.3), FadeIn(key_lbl), run_time=0.7)
        self.wait(0.4)

        # ── Clockwise sweep to slot 5 (orange, cache_node_2) ──────────────────
        target_slot = 5
        target_angle = slot_to_angle(target_slot)
        diff = target_angle - key_angle
        sweep = diff if diff < 0 else diff - TAU

        lookup_arc = Arc(
            radius=RING_R + 0.14,
            start_angle=key_angle,
            angle=sweep,
            color=YELLOW,
            stroke_width=3,
            arc_center=RING_CENTER,
        )
        self.play(Create(lookup_arc), run_time=1.2)

        arrow_lbl = Text("next virtual node →", font_size=18, color=YELLOW)
        arrow_lbl.move_to(RING_CENTER + np.array([0, -RING_R - 0.75, 0]))
        self.play(FadeIn(arrow_lbl), run_time=0.4)
        self.wait(0.3)

        # ── Flash the target virtual node ──────────────────────────────────────
        target_dot, _ = all_slots[target_slot]
        self.play(
            Indicate(target_dot, scale_factor=2.5, color=WHITE),
            run_time=0.7,
        )
        self.play(Flash(target_dot, color=ORANGE, line_length=0.22, num_lines=10), run_time=0.5)

        # ── Mapping result ─────────────────────────────────────────────────────
        result1 = Text("Virtual node (slot 5)  →  cache_node_2", font_size=21, color=ORANGE)
        result2 = Text("SET product_42 on cache_node_2", font_size=19, color=ORANGE)
        result = VGroup(result1, result2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        result.to_corner(DR).shift(UP * 0.5 + LEFT * 0.1)
        self.play(FadeIn(result), run_time=0.7)
        self.wait(0.4)

        # ── Footer note ────────────────────────────────────────────────────────
        note = Text(
            "Redis doesn't know about virtual nodes — it just stores the key normally.",
            font_size=17, color=GRAY_B,
        )
        note.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(note), run_time=0.5)

        self.wait(2.5)
