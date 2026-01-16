import cv2
import numpy as np
import os

# Global variables for configuration
WINDOW_NAME = "Select corners"
OUTPUT_RESOLUTION = (1260, 891) # Based on A3 landscape aspect ratio

# Global variables to track state
SELECTED_CORNERS = []
IMAGE_DISPLAY = None

def warpPerspective(img):
    width, height = OUTPUT_RESOLUTION
    src_points = np.float32(SELECTED_CORNERS).reshape(-1, 1, 2)
    dst_points = np.float32([[0, 0], [width, 0], [width, height], [0, height]])
    matrix = cv2.getPerspectiveTransform(src_points, dst_points)
    warped_img = cv2.warpPerspective(img, matrix, (width, height))
    return warped_img

def selectCorners(event, x, y, flags, param):
    global SELECTED_CORNERS, IMAGE_DISPLAY

    if event == cv2.EVENT_LBUTTONDOWN and len(SELECTED_CORNERS) < 4:
        # Save the new point
        SELECTED_CORNERS.append([x, y])

        # Visual feedback: Draw a circle at the click point
        cv2.circle(IMAGE_DISPLAY, (x, y), 7, (0, 255, 0), -1)

        # Draw line to previous point
        if len(SELECTED_CORNERS) > 1:
            cv2.line(IMAGE_DISPLAY, tuple(SELECTED_CORNERS[-2]), (x, y), (0, 255, 0), 2)

        # Close the loop on the 4th point
        if len(SELECTED_CORNERS) == 4:
            cv2.line(IMAGE_DISPLAY, tuple(SELECTED_CORNERS[3]), tuple(SELECTED_CORNERS[0]), (0, 255, 0), 2)

        cv2.imshow(WINDOW_NAME, IMAGE_DISPLAY)


def getCornersFromSample(image_path):
    global SELECTED_CORNERS, IMAGE_DISPLAY

    img = cv2.imread(image_path)

    # Reset state
    IMAGE_DISPLAY = img.copy()
    SELECTED_CORNERS = []

    # Set up the window
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 1280, 720)
    cv2.setMouseCallback(WINDOW_NAME, selectCorners)

    # Wait until 4 points are picked
    print("Click 4 corners in order: Top-Left, Top-Right, Bottom-Right, Bottom-Left.")
    print("Press Esc to cancel, or 'r' to reset selection.")
    while len(SELECTED_CORNERS) < 4:
        cv2.imshow(WINDOW_NAME, IMAGE_DISPLAY)
        # Allow reset with 'r' key
        key = cv2.waitKey(1) & 0xFF
        if key == ord('r'):
            IMAGE_DISPLAY = img.copy()
            SELECTED_CORNERS = []
            cv2.imshow(WINDOW_NAME, IMAGE_DISPLAY)
        # Press Esc to cancel
        if cv2.waitKey(1) & 0xFF == 27:
            cv2.destroyAllWindows()
            return

    # Once 4 corners are selected, perform the perspective transform
    warped_img = warpPerspective(img)

    # Display the result
    cv2.imshow("Warped Result", warped_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Loop through the folders of the trimmed folder
    for video in os.listdir("1-TRIMMED"):
        video_path = os.path.join("1-TRIMMED", video)
        if os.path.isdir(video_path):

            # Get all sections
            sections = [s for s in os.listdir(video_path) if os.path.isdir(os.path.join(video_path, s))]
            if not sections:
                continue

            # Get corners from the first section
            first_section_path = os.path.join(video_path, sections[0])
            sample_image_name = sorted(os.listdir(first_section_path))[0]
            sample_image_path = os.path.join(first_section_path, sample_image_name)
            getCornersFromSample(sample_image_path)

            # Loop through each section
            for section in sections:
                section_path = os.path.join(video_path, section)
                if os.path.isdir(section_path):
                    # Skip if already processed
                    output_folder = os.path.join("2-EXTRACTED", video, section)
                    if os.path.exists(output_folder):
                        print(f"Section '{section}' of video '{video}' already processed. Skipping.")
                        continue

                    print(f"Processing section '{section}' of video '{video}'.")

                    if len(SELECTED_CORNERS) != 4:
                        print("Corner selection was cancelled. Skipping this section.")
                        continue

                    # Create output folder
                    os.makedirs(output_folder, exist_ok=True)

                    # Process all images in the section
                    for image_file in os.listdir(section_path):
                        image_path = os.path.join(section_path, image_file)
                        img = cv2.imread(image_path)
                        warped_img = warpPerspective(img)

                        output_image_path = os.path.join(output_folder, image_file)
                        cv2.imwrite(output_image_path, warped_img)

                    print(f"Finished processing section '{section}' of video '{video}'.")