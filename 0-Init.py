import os

folders = ["0-INPUT","1-TRIMMED", "2-EXTRACTED", "3-DATA", "4-HEATMAPS"]

if __name__ == "__main__":
    for path in folders:
        if not os.path.isdir(path):
            print("Creating '" + path + "'")
            os.mkdir(path)
