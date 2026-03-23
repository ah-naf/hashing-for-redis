#!/bin/bash
# Render all 4 consistent-hashing scenes as GIF (Medium-compatible).
#
# Usage:
#   bash render.sh        # low quality, 480p (fast iteration)
#   bash render.sh -qh    # high quality, 1080p
#
# Output: animations/media/videos/sceneN_*/<quality>/<ClassName>.gif

set -e
cd "$(dirname "$0")"

QUALITY="${1:--ql}"   # default: -ql (480p15)

echo "=== Rendering with quality flag: $QUALITY ==="

echo ""
echo "--- Scene 1: Ring Layout ---"
manim $QUALITY --format gif scenes/scene1_ring_layout.py RingLayout

echo ""
echo "--- Scene 2: Key Lookup ---"
manim $QUALITY --format gif scenes/scene2_key_lookup.py KeyLookup

echo ""
echo "--- Scene 3: Adding a Node ---"
manim $QUALITY --format gif scenes/scene3_add_node.py AddNode

echo ""
echo "--- Scene 4: Modulo vs Consistent ---"
manim $QUALITY --format gif scenes/scene4_comparison.py Comparison

echo ""
echo "=== Done. GIFs are in animations/media/videos/ ==="
