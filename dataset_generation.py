import os
import random
import math
import itertools
from PIL import Image, ImageDraw


# Configurations
OUTPUT_DIR = 'dataset'
NUM_PER_PAIR = 3000
IMG_SIZE = 64
SHAPES = ['circle', 'triangle', 'square']

# A function for drawing circle
def draw_circle(draw, cell_bbox):
    left, top, right, bottom = cell_bbox
    margin = 0.1
    x0 = left + (right - left) * margin
    y0 = top + (bottom - top) * margin
    x1 = right - (right - left) * margin
    y1 = bottom - (bottom - top) * margin
    draw.ellipse([x0, y0, x1, y1], fill=0)

# A function for drawing triangle
def draw_triangle(draw, cell_bbox):
    left, top, right, bottom = cell_bbox
    margin = 0.1
    x0 = left + (right - left) * margin
    y0 = top + (bottom - top) * margin
    x1 = right - (right - left) * margin
    y1 = bottom - (bottom - top) * margin
    side = min(x1 - x0, y1 - y0)
    height = side * math.sqrt(3) / 2
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    half_side = side / 2
    p1 = (cx - half_side, cy + height / 2)
    p2 = (cx + half_side, cy + height / 2)
    p3 = (cx, cy - height / 2)
    draw.polygon([p1, p2, p3], fill=0)

# A function for drawing square
def draw_square(draw, cell_bbox):
    left, top, right, bottom = cell_bbox
    margin = 0.1
    x0 = left + (right - left) * margin
    y0 = top + (bottom - top) * margin
    x1 = right - (right - left) * margin
    y1 = bottom - (bottom - top) * margin
    side = min(x1 - x0, y1 - y0)
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    half = side / 2
    draw.rectangle([cx - half, cy - half, cx + half, cy + half], fill=0)


# Recording grid boundaries for a 3x3 grid
boundaries = [int(i * IMG_SIZE / 3) for i in range(4)]
# Recording all possible grid positions
positions = [(r, c) for r in range(3) for c in range(3)]

# Allowed grid cell pairs (omitting redundant pairs)
allowed_pairs = []
for p1 in positions:
    for p2 in positions:
        condition1 = positions.index(p1) < positions.index(p2) # Replace the right-hand-side with True for unbiased dataset
        if ((p1[0] != p2[0]) and (p1[1] != p2[1]) and condition1):
            allowed_pairs.append((p1, p2))

# Looping over different shape pair combinations
for s1, s2 in itertools.combinations(SHAPES, 2):
    pair_dir = os.path.join(OUTPUT_DIR, f"{s1}_{s2}")
    os.makedirs(pair_dir, exist_ok=True)
    for i in range(NUM_PER_PAIR):
        (r1, c1), (r2, c2) = random.choice(allowed_pairs)
        if random.random() < 0.5:
            shapeA, posA = s1, (r1, c1)
            shapeB, posB = s2, (r2, c2)
        else:
            shapeA, posA = s2, (r2, c2)
            shapeB, posB = s1, (r1, c1)

        img = Image.new('L', (IMG_SIZE, IMG_SIZE), color=255)
        draw = ImageDraw.Draw(img)

        def cell_bbox(pos):
            r, c = pos
            return (
                boundaries[c], boundaries[r],
                boundaries[c + 1], boundaries[r + 1]
            )

        bboxA = cell_bbox(posA)
        bboxB = cell_bbox(posB)

        # Drawing 2 shaes
        eval(f"draw_{shapeA}(draw, bboxA)")
        eval(f"draw_{shapeB}(draw, bboxB)")

        fname = f"{shapeA}_r{posA[0]}c{posA[1]}_{shapeB}_r{posB[0]}c{posB[1]}_{i:04d}.png"
        img.save(os.path.join(pair_dir, fname))
