"""
Scene 8 — Distribution: Before vs After Virtual Nodes
Shows: Side-by-side bar chart comparing key distribution
       without virtual nodes (uneven) vs with virtual nodes (equal).

Steps:
  1. Title and two column headers
  2. Left bars grow: 16%, 36%, 48% (no virtual nodes)
  3. Right bars grow: 33%, 33%, 34% (with 150 virtual nodes per node)
  4. Callout: "Virtual nodes fix the imbalance"
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from manim import *


BAR_WIDTH = 0.75
BAR_MAX_HEIGHT = 3.5
BAR_BOTTOM_Y = -2.0
BAR_SPACING = 1.0


def make_bar_group(x_center, data, max_height, bottom_y, spacing):
    """
    data: list of (label, pct, color)
    Returns VGroup of bars, name labels, pct labels.
    """
    n = len(data)
    total_width = (n - 1) * spacing
    x_start = x_center - total_width / 2

    bars = []
    name_lbls = []
    pct_lbls = []

    for i, (label, pct, color) in enumerate(data):
        height = pct * max_height
        x = x_start + i * spacing

        bar = Rectangle(
            width=BAR_WIDTH, height=max(height, 0.05),
            fill_color=color, fill_opacity=0.75,
        )
        bar.set_stroke(color=color, width=1)
        bar.move_to([x, bottom_y + height / 2, 0])

        name_lbl = Text(label, font_size=15, color=color)
        name_lbl.move_to([x, bottom_y - 0.3, 0])

        pct_lbl = Text(f"{int(pct * 100)}%", font_size=17, color=color, weight=BOLD)
        pct_lbl.move_to([x, bottom_y + height + 0.22, 0])

        bars.append(bar)
        name_lbls.append(name_lbl)
        pct_lbls.append(pct_lbl)

    return bars, name_lbls, pct_lbls


class Distribution(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Key Distribution: Before vs After Virtual Nodes", font_size=32, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=0.8)

        left_x = -3.2
        right_x = 3.2
        divider_x = 0.0

        # ── Column headers ─────────────────────────────────────────────────────
        left_header = Text("No virtual nodes", font_size=24, color=RED)
        left_header.move_to([left_x, 2.1, 0])

        right_header = Text("150 virtual nodes / physical node", font_size=22, color=GREEN)
        right_header.move_to([right_x, 2.1, 0])

        divider = DashedLine(
            start=[divider_x, BAR_BOTTOM_Y - 0.5, 0],
            end=[divider_x, 2.5, 0],
            color=GRAY, dash_length=0.15, stroke_width=1,
        )

        self.play(
            FadeIn(left_header), FadeIn(right_header),
            Create(divider),
            run_time=0.7,
        )

        # ── Baselines ──────────────────────────────────────────────────────────
        for cx in [left_x, right_x]:
            base = Line(
                [cx - BAR_SPACING * 1.5, BAR_BOTTOM_Y, 0],
                [cx + BAR_SPACING * 1.5, BAR_BOTTOM_Y, 0],
                color=GRAY, stroke_width=1,
            )
            self.play(Create(base), run_time=0.2)

        # ── Left bars: uneven distribution ────────────────────────────────────
        left_data = [
            ("n0", 0.16, BLUE),
            ("n1", 0.36, GREEN),
            ("n2", 0.48, ORANGE),
        ]
        left_bars, left_names, left_pcts = make_bar_group(
            left_x, left_data, BAR_MAX_HEIGHT, BAR_BOTTOM_Y, BAR_SPACING
        )

        self.play(*[GrowFromEdge(b, DOWN) for b in left_bars], run_time=1.2)
        self.play(
            *[FadeIn(l) for l in left_names],
            *[FadeIn(p) for p in left_pcts],
            run_time=0.5,
        )

        imbalance_arrow = DoubleArrow(
            start=[left_x - BAR_SPACING, BAR_BOTTOM_Y + 0.16 * BAR_MAX_HEIGHT, 0],
            end=[left_x - BAR_SPACING, BAR_BOTTOM_Y + 0.48 * BAR_MAX_HEIGHT, 0],
            color=RED, buff=0, stroke_width=2,
        )
        imbalance_lbl = Text("3× gap", font_size=16, color=RED)
        imbalance_lbl.next_to(imbalance_arrow, LEFT, buff=0.1)
        self.play(Create(imbalance_arrow), FadeIn(imbalance_lbl), run_time=0.6)

        self.wait(0.5)

        # ── Right bars: even distribution ──────────────────────────────────────
        right_data = [
            ("n0", 0.333, BLUE),
            ("n1", 0.333, GREEN),
            ("n2", 0.334, ORANGE),
        ]
        right_bars, right_names, right_pcts = make_bar_group(
            right_x, right_data, BAR_MAX_HEIGHT, BAR_BOTTOM_Y, BAR_SPACING
        )

        self.play(*[GrowFromEdge(b, DOWN) for b in right_bars], run_time=1.2)
        self.play(
            *[FadeIn(l) for l in right_names],
            *[FadeIn(p) for p in right_pcts],
            run_time=0.5,
        )

        # ── Callout ────────────────────────────────────────────────────────────
        callout = Text("Virtual nodes fix the imbalance", font_size=24, color=YELLOW)
        callout.to_edge(DOWN, buff=0.55)
        self.play(Write(callout), run_time=0.8)

        equal_note = Text("Each Redis node handles ~33% of requests", font_size=18, color=GRAY_B)
        equal_note.to_edge(DOWN, buff=0.25)
        self.play(FadeIn(equal_note), run_time=0.5)

        self.wait(2.5)
