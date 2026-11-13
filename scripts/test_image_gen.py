import bpy
import numpy as np

# Test generating a 512x512 normal map and albedo texture
width = 512
height = 512

img_albedo = bpy.data.images.new("Test_PBR_Albedo", width, height)
pixels = np.zeros((height, width, 4), dtype=np.float32)
pixels[:, :, 0] = 0.15 # R
pixels[:, :, 1] = 0.45 # G
pixels[:, :, 2] = 0.12 # B
pixels[:, :, 3] = 1.0  # A
img_albedo.pixels.foreach_set(pixels.ravel())
img_albedo.pack()

print("Image created and packed successfully!")
