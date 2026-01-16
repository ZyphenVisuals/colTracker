import cv2
import numpy as np
import os

def find_blob_center(image_path, color, demo=False, tolerance=30):
    # Load the image
    img = cv2.imread(image_path)
    if img is None: return

    # Convert to float to avoid overflow/underflow during subtraction
    # OpenCV uses BGR: img[:,:,0]=B, img[:,:,1]=G, img[:,:,2]=R
    b, g, r = cv2.split(img.astype(np.float32))

    # 2. Find the "intensity" score, depending on the target color
    intensity_map = None
    if color == 'red':
        intensity_map = r - g - b
    elif color == 'green':
        intensity_map = g - r - b
    elif color == 'blue':
        intensity_map = b - r - g
    else:
        raise ValueError("Color must be 'red', 'green', or 'blue'.")

    # Locate the most intense point
    _, max_val, _, max_loc = cv2.minMaxLoc(intensity_map)

    # Create a mask within tolerance
    # Mask = 255 where score is between (max - tolerance) and max
    intensity_mask = cv2.inRange(intensity_map, max_val - tolerance, max_val)

    # Find the center of the biggest "glob"
    # connectivity=8 looks for neighbors in all directions
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(intensity_mask, connectivity=8)

    if num_labels > 1:
        # stats[label, cv2.CC_STAT_AREA] gives the pixel count
        # We skip label 0 because it's the black background
        biggest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])

        # Get the center of that specific blob
        center_x, center_y = centroids[biggest_label]

        # Visual feedback if in demo mode
        if demo:
            res = img.copy()
            intensity_heatmap = cv2.normalize(intensity_map, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
            cv2.circle(res, (int(center_x), int(center_y)), 10, (0, 255, 255), -1)
            # cv2.imshow("Map", intensity_heatmap)
            # cv2.imshow("Mask", intensity_mask)
            cv2.imshow("Result", res)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        return (int(center_x), int(center_y))

    return None

def getColor(prompt):
    color = input(prompt)
    color = color.lower()
    if color not in ["red", "green", "blue"]:
        print("Unsupported color. Please choose 'red', 'green', or 'blue'.")
        return getColor(prompt)
    return color

if __name__ == "__main__":
    # Loop through each video
    for video in os.listdir("2-EXTRACTED"):
        video_path = os.path.join("2-EXTRACTED", video)
        if os.path.isdir(video_path):

            print("Processing video '" + video + "'.")
            left_color = getColor("Left hand marker color (red, green, blue): ")
            right_color = getColor("Right hand marker color (red, green, blue): ")

            # Get all sections
            sections = [s for s in os.listdir(video_path) if os.path.isdir(os.path.join(video_path, s))]
            if not sections:
                continue

            # Run a demo on the first image of the first section
            first_section_path = os.path.join(video_path, sections[0])
            first_image_name = sorted(os.listdir(first_section_path))[0]
            first_image_path = os.path.join(first_section_path, first_image_name)
            find_blob_center(first_image_path, left_color, demo=True)
            confirm = input("Does the left marker detection look correct? (Y/n): ")
            if confirm.lower() == "n":
                print("Exiting for user to adjust parameters.")
                exit(0)
            find_blob_center(first_image_path, right_color, demo=True)
            confirm = input("Does the right marker detection look correct? (Y/n): ")
            if confirm.lower() == "n":
                print("Exiting for user to adjust parameters.")
                exit(0)

            # Create output folder
            output_folder = os.path.join("3-DATA", video)
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)

            # Loop through each section
            for section in os.listdir(video_path):
                section_path = os.path.join(video_path, section)
                if os.path.isdir(section_path):
                    print("Processing section '" + section + "' of video '" + video + "'.")

                    # Prepare output file
                    output_file_path = os.path.join(output_folder, section + ".csv")
                    with open(output_file_path, "w") as output_file:
                        output_file.write("frame,left_x,left_y,right_x,right_y\n")

                        # Loop through each image in the section
                        for image_name in sorted(os.listdir(section_path)):
                            image_path = os.path.join(section_path, image_name)

                            # Find centers of left and right markers
                            left_center = find_blob_center(image_path, left_color)
                            right_center = find_blob_center(image_path, right_color)

                            frame_number = int(image_name.split(".")[0])
                            left_x, left_y = left_center if left_center else (-1, -1)
                            right_x, right_y = right_center if right_center else (-1, -1)

                            # Write to output file
                            output_file.write(f"{frame_number},{left_x},{left_y},{right_x},{right_y}\n")

                    print("Data saved to '" + output_file_path + "'.")
