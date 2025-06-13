import os
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import re


# Configurations
OUTPUT_DIR = 'dataset'
NUM_PER_PAIR = 3000
IMG_SIZE = 64
SHAPES = ['circle', 'triangle', 'square']


# Shapes and Positions are inferred based on the filenames
def parse_filename(filename):
    pattern = re.compile(r'(\w+)_r(\d)c(\d)_(\w+)_r(\d)c(\d)_\d+\.png')
    match = pattern.match(filename)
    if not match:
        return None
    shape1, r1, c1, shape2, r2, c2 = match.groups()
    return shape1, (int(r1), int(c1)), shape2, (int(r2), int(c2))


GRID_SIZE = 3
pair_dirs = [d for d in os.listdir(OUTPUT_DIR) if os.path.isdir(os.path.join(OUTPUT_DIR, d))]

for pair_dir in pair_dirs:
    s1_name, s2_name = pair_dir.split('_')

    # 2d-array for counting number of occurrence of shape 1 in each grid position
    s1_counts = np.zeros((GRID_SIZE, GRID_SIZE), dtype=int)
    # 2d-array for counting number of occurrence of shape 2 in each grid position
    s2_counts = np.zeros((GRID_SIZE, GRID_SIZE), dtype=int)

    current_dir_path = os.path.join(OUTPUT_DIR, pair_dir)
    filenames = os.listdir(current_dir_path)

    for filename in filenames:
        parsed_data = parse_filename(filename)

        p_shape1, p_pos1, p_shape2, p_pos2 = parsed_data
        
        # Increment the counts for the correct shape
        if p_shape1 == s1_name:
            s1_counts[p_pos1] += 1
            s2_counts[p_pos2] += 1
        else:
            s2_counts[p_pos1] += 1
            s1_counts[p_pos2] += 1
    
    # Calculate the bias matrix
    total_counts = s1_counts + s2_counts
    bias_matrix = np.divide(s1_counts, total_counts, 
                            out=np.full_like(s1_counts, 0.5, dtype=float), 
                            where=(total_counts != 0))

    # Generate the heatmap
    plt.figure(figsize=(8, 7))
    ax = sns.heatmap(
        bias_matrix,
        annot=True,
        fmt=".3f",
        cmap='coolwarm',
        vmin=0.0,
        vmax=1.0,
        linewidths=.5,
        cbar_kws={'label': f'Balance (1.0 = all {s1_name}, 0.0 = all {s2_name})'}
    )
    ax.set_title(f'Shape Assignment Bias for "{s1_name}" vs "{s2_name}"\n(0.5 = Perfect Balance)', fontsize=14, pad=20)
    ax.set_xlabel('Column Index')
    ax.set_ylabel('Row Index')
    
    output_filename = f'heatmap_{pair_dir}.png'
    plt.savefig(output_filename)
    print(f"  -> Saved heatmap to '{output_filename}'")
    plt.close()