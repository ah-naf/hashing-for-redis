"""
Scene 4 — Modulo vs Consistent Hashing Comparison
Shows: Side-by-side bar chart of how many keys moved when scaling 3 → 4 nodes.

Steps:
  1. Title: "Scaling from 3 → 4 Nodes"
  2. Two columns appear: "Modulo Hashing" | "Consistent Hashing"
  3. Modulo bar grows to 75% (red), label "750 / 1000 keys moved"
  4. Consistent bar grows to 10.7% (green), label "107 / 1000 keys moved"
  5. Summary text at the bottom
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from manim import *


BAR_WIDTH = 1.6
BAR_MAX_HEIGHT = 4.0   # height representing 100%
BAR_BOTTOM = DOWN * 2.2


class Comparison(Scene):
    def construct(self):
        # ── Title ──────────────────────────────────────────────────────────────
        title = Text("Scaling 3 → 4 Nodes: Keys Remapped", font_size=36, color=WHITE)
        title.to_edge(UP, buff=0.35)
        subtitle = Text(
            "What percentage of cached keys have to move to a different node?",
            font_size=20, color=GRAY_B,
        )
        subtitle.next_to(title, DOWN, buff=0.15)
        self.play(Write(title), run_time=0.7)
        self.play(FadeIn(subtitle), run_time=0.5)
        self.wait(0.3)

        # ── Column headers ─────────────────────────────────────────────────────
        left_x = -2.8
        right_x = 2.8

        left_header = Text("Modulo Hashing", font_size=26, color=RED)
        left_header.move_to([left_x, 2.2, 0])

        right_header = Text("Consistent Hashing", font_size=26, color=GREEN)
        right_header.move_to([right_x, 2.2, 0])

        self.play(FadeIn(left_header), FadeIn(right_header), run_time=0.6)

        # ── Base lines ─────────────────────────────────────────────────────────
        bar_base_y = BAR_BOTTOM[1]

        left_base = Line(
            [left_x - BAR_WIDTH / 2 - 0.1, bar_base_y, 0],
            [left_x + BAR_WIDTH / 2 + 0.1, bar_base_y, 0],
            color=GRAY,
        )
        right_base = Line(
            [right_x - BAR_WIDTH / 2 - 0.1, bar_base_y, 0],
            [right_x + BAR_WIDTH / 2 + 0.1, bar_base_y, 0],
            color=GRAY,
        )

        # 100% reference lines
        ref_y = bar_base_y + BAR_MAX_HEIGHT
        left_ref = DashedLine(
            [left_x - BAR_WIDTH / 2 - 0.2, ref_y, 0],
            [left_x + BAR_WIDTH / 2 + 0.2, ref_y, 0],
            color=GRAY, dash_length=0.1,
        )
        right_ref = DashedLine(
            [right_x - BAR_WIDTH / 2 - 0.2, ref_y, 0],
            [right_x + BAR_WIDTH / 2 + 0.2, ref_y, 0],
            color=GRAY, dash_length=0.1,
        )
        ref_lbl_l = Text("100%", font_size=16, color=GRAY).move_to([left_x - BAR_WIDTH / 2 - 0.55, ref_y, 0])
        ref_lbl_r = Text("100%", font_size=16, color=GRAY).move_to([right_x - BAR_WIDTH / 2 - 0.55, ref_y, 0])

        self.play(
            Create(left_base), Create(right_base),
            Create(left_ref), Create(right_ref),
            FadeIn(ref_lbl_l), FadeIn(ref_lbl_r),
            run_time=0.6,
        )

        # ── Modulo bar (75%) ───────────────────────────────────────────────────
        modulo_pct = 0.75
        modulo_height = BAR_MAX_HEIGHT * modulo_pct

        modulo_bar = Rectangle(
            width=BAR_WIDTH, height=modulo_height,
            fill_color=RED, fill_opacity=0.75,
            stroke_color=RED, stroke_width=1,
        )
        modulo_bar.move_to([left_x, bar_base_y + modulo_height / 2, 0])

        modulo_pct_lbl = Text("75%", font_size=32, color=RED, weight=BOLD)
        modulo_pct_lbl.move_to([left_x, bar_base_y + modulo_height + 0.35, 0])

        modulo_count = Text("750 / 1000 keys moved", font_size=19, color=RED)
        modulo_count.move_to([left_x, bar_base_y - 0.45, 0])

        self.play(GrowFromEdge(modulo_bar, DOWN), run_time=1.2)
        self.play(FadeIn(modulo_pct_lbl), FadeIn(modulo_count), run_time=0.5)
        self.wait(0.4)

        # ── Consistent bar (10.7%) ─────────────────────────────────────────────
        consistent_pct = 0.107
        consistent_height = BAR_MAX_HEIGHT * consistent_pct

        consistent_bar = Rectangle(
            width=BAR_WIDTH, height=consistent_height,
            fill_color=GREEN, fill_opacity=0.75,
            stroke_color=GREEN, stroke_width=1,
        )
        consistent_bar.move_to([right_x, bar_base_y + consistent_height / 2, 0])

        consistent_pct_lbl = Text("10.7%", font_size=32, color=GREEN, weight=BOLD)
        consistent_pct_lbl.move_to([right_x, bar_base_y + consistent_height + 0.35, 0])

        consistent_count = Text("107 / 1000 keys moved", font_size=19, color=GREEN)
        consistent_count.move_to([right_x, bar_base_y - 0.45, 0])

        self.play(GrowFromEdge(consistent_bar, DOWN), run_time=1.2)
        self.play(FadeIn(consistent_pct_lbl), FadeIn(consistent_count), run_time=0.5)
        self.wait(0.4)

        # ── Improvement callout ────────────────────────────────────────────────
        improvement = Text("7× fewer keys remapped", font_size=24, color=YELLOW)
        improvement.move_to([0, bar_base_y + BAR_MAX_HEIGHT * 0.5, 0])

        arrow_l = Arrow(
            start=[left_x + BAR_WIDTH / 2 + 0.15, bar_base_y + modulo_height / 2, 0],
            end=[-0.6, bar_base_y + BAR_MAX_HEIGHT * 0.5, 0],
            color=YELLOW, buff=0.1, stroke_width=2, max_tip_length_to_length_ratio=0.15,
        )
        arrow_r = Arrow(
            start=[right_x - BAR_WIDTH / 2 - 0.15, bar_base_y + consistent_height / 2, 0],
            end=[0.6, bar_base_y + BAR_MAX_HEIGHT * 0.5, 0],
            color=YELLOW, buff=0.1, stroke_width=2, max_tip_length_to_length_ratio=0.15,
        )

        self.play(Create(arrow_l), Create(arrow_r), FadeIn(improvement), run_time=0.8)

        # ── Summary ────────────────────────────────────────────────────────────
        summary = Text(
            "Consistent hashing moves only the keys in the new node's arc.",
            font_size=19, color=GRAY_B,
        )
        summary.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(summary), run_time=0.6)

        self.wait(2.5)
