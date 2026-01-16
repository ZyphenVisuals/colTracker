import cv2
import numpy as np
import pandas as pd
import os

def generateHeatmap(csv_path, width=1260, height=891, sigma=10):
    # Load data
    df = pd.read_csv(csv_path)

    # Create blank matrices
    heatmap = np.zeros((height, width), dtype=np.float32)
    heatmap_left = np.zeros_like(heatmap)
    heatmap_right = np.zeros_like(heatmap)

    # Populate the matrices
    for _, row in df.iterrows():
        x, y = int(row['left_x']), int(row['left_y'])
        # Ensure points are within image bounds
        if 0 <= x < width and 0 <= y < height:
            heatmap[y, x] += 1
            heatmap_left[y, x] = 1.0

        x, y = int(row['right_x']), int(row['right_y'])
        if 0 <= x < width and 0 <= y < height:
            heatmap[y, x] += 1
            heatmap_right[y, x] = 1.0

    # Blur the heatmaps
    heatmap = cv2.GaussianBlur(heatmap, (0, 0), sigma)
    heatmap_left = cv2.GaussianBlur(heatmap_left, (0, 0), sigma)
    heatmap_right = cv2.GaussianBlur(heatmap_right, (0, 0), sigma)

    # Normalize to 0-255 for visualization
    cv2.normalize(heatmap, heatmap, 0, 255, cv2.NORM_MINMAX)
    heatmap = heatmap.astype(np.uint8)
    cv2.normalize(heatmap_left, heatmap_left, 0, 255, cv2.NORM_MINMAX)
    heatmap_left = heatmap_left.astype(np.uint8)
    cv2.normalize(heatmap_right, heatmap_right, 0, 255, cv2.NORM_MINMAX)
    heatmap_right = heatmap_right.astype(np.uint8)

    # Apply a ColorMap
    heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_INFERNO)
    heatmap_left_color = cv2.applyColorMap(heatmap_left, cv2.COLORMAP_INFERNO)
    heatmap_right_color = cv2.applyColorMap(heatmap_right, cv2.COLORMAP_INFERNO)

    return heatmap_color, heatmap_left_color, heatmap_right_color

if __name__ == "__main__":
    # Loop through each video
    for video in os.listdir("3-DATA"):
        video_path = os.path.join("3-DATA", video)
        if os.path.isdir(video_path):
            print("Generating heatmaps for video '" + video + "'.")

            # Create output folder
            output_folder = os.path.join("4-HEATMAPS", video)
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)

            # Loop through the .csv files in the video folder
            for csv_file in os.listdir(video_path):
                if csv_file.endswith(".csv"):
                    section_name = os.path.splitext(csv_file)[0]
                    csv_path = os.path.join(video_path, csv_file)
                    print("Processing section '" + section_name + "'.")

                    heatmap, heatmap_left, heatmap_right = generateHeatmap(csv_path)

                    # Save the heatmaps
                    cv2.imwrite(os.path.join(output_folder, f"{section_name}_combined_heatmap.png"), heatmap)
                    cv2.imwrite(os.path.join(output_folder, f"{section_name}_left_heatmap.png"), heatmap_left)
                    cv2.imwrite(os.path.join(output_folder, f"{section_name}_right_heatmap.png"), heatmap_right)