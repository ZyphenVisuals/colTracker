import ffmpeg
import os
import re
import time

SUPPORTED_FORMATS = ["mp4", "mov", "mkv"]

jpeg_args = {'q:v': 2}
png_args = {'compression_level': 100, 'pred': 'mixed'}

def getString(prompt):
    name = input(prompt)
    if name == "":
        cancel = input("Value cannot be empty. Cancel this section? (Y/n)")
        if cancel.lower() == "n":
            return getString(prompt)
        else:
            return None
    return name

def getTime(prompt):
    time = input(prompt)
    if re.match("^[0-9]{2}:[0-9]{2}$", time):
        return time
    else:
        print("Invalid time format. Please use mm:ss.")
        return getTime(prompt)

def getExtension():
    extension = input("Output extension (jpg,png): ")
    extension = extension.lower()
    if extension not in ["jpg", "png"]:
        print("Unsupported extension. Please choose 'jpg' or 'png'.")
        return getExtension()
    return extension

if __name__ == "__main__":
    output_ext = getExtension()

    # loop through all files
    for file in os.listdir("0-INPUT"):
        ext = file.split(".")[-1].lower()
        file_name = ".".join(file.split(".")[:-1])
        if ext in SUPPORTED_FORMATS:
            # Open file
            print("Trimming file '" + file + "'.")
            input_path = os.path.join("0-INPUT", file)

            # Get sections from user
            sections = []
            while True:
                name = getString("Section name: ")
                if name is None:
                    break
                start = getTime("Start time (mm:ss): ")
                end = getTime("End time (mm:ss): ")
                sections.append((name, start, end))
                should_continue = input("Add another section? (y/N): ")
                if should_continue.lower() != "y":
                    break

            # Trim and save each section
            for section in sections:
                print("Trimming section '" + section[0] + "' from " + section[1] + " to " + section[2] + ".")
                output_folder = os.path.join("1-TRIMMED", file_name, section[0])
                output_path = os.path.join(output_folder, "%05d." + output_ext)
                if os.path.exists(output_folder):
                    print("Folder '" + output_folder + "' already exists. Skipping section.")
                    continue
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                output_args = jpeg_args if output_ext == "jpg" else png_args
                start_time = time.time()
                (
                    ffmpeg
                    .input(input_path, ss=section[1], to=section[2], hwaccel="auto")
                    .output(output_path, **output_args)
                    .run(capture_stderr=True)
                )
                end_time = time.time()
                print("Finished trimming section '" + section[0] + "' in " + str(round(end_time - start_time, 2)) + " seconds.")
        else:
            print("Skipping '" + file + "' (unsupported format)")
            continue
