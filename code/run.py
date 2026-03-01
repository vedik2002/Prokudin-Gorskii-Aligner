import os
import glob
from align import reconstruct_color # Import the function from the script above

data_dir = r"C:\columbia\cv2\hw1\coms4732_hw1_data"
output_dir = os.path.join("output")

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# 1. Get JPG images
jpg_files = glob.glob(os.path.join(data_dir, "*.jpg"))
# 2. Get TIF images
tif_files = glob.glob(os.path.join(data_dir, "*.tif"))

# Task: Run Single-scale (NCC and L2) on JPGs
for f in jpg_files:
    reconstruct_color(f, output_dir, use_pyramid=False, metric="ncc")
    reconstruct_color(f, output_dir, use_pyramid=False, metric="l2")

# Task: Run Pyramid (NCC) on ALL images (JPG and TIF)
all_files = jpg_files + tif_files
for f in all_files:
    reconstruct_color(f, output_dir, use_pyramid=True, metric="ncc")

print("\nAll processing complete. Check the 'output' folder.")