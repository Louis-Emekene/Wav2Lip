import cv2
import numpy as np
import subprocess
from datetime import datetime

# --- User Input ---
user_date = input("Enter the date (e.g., 2025-09-26 or 26/09/2025): ")

# parse date flexibly
formats = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"]
parsed_date = None
for fmt in formats:
    try:
        parsed_date = datetime.strptime(user_date, fmt)
        break
    except ValueError:
        continue

if not parsed_date:
    raise ValueError("Invalid date format. Please use dd-mm-yyyy or yyyy-mm-dd")

# Force into dd-mm-yyyy format
date_text = parsed_date.strftime("%d-%m-%Y")

# --- File paths ---
input_video = "/results/result_voice.mp4"
temp_video = "/results/temp_video.mp4"   # silent video
output_video = "/results/output_with_date.mp4"

# --- Load video ---
cap = cv2.VideoCapture(input_video)

# Get video properties
fps = int(cap.get(cv2.CAP_PROP_FPS))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Define the codec and output file
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(str(temp_video), fourcc, fps, (width, height))
if not out.isOpened():
    raise RuntimeError(f"Failed to open VideoWriter for {temp_video}")

# --- Auto-scaled font settings ---
font = cv2.FONT_HERSHEY_SIMPLEX
font_scale = min(width, height) / 700.0
thickness = max(1, int(font_scale * 2))
text_color = (255, 255, 255)

# Padding inside the background
pad_x = int(15 * font_scale)
pad_y = int(10 * font_scale)

# Function to draw rounded rectangle
def draw_rounded_rect(img, top_left, bottom_right, color, radius, alpha=0.5):
    overlay = img.copy()
    x1, y1 = top_left
    x2, y2 = bottom_right

    cv2.rectangle(overlay, (x1+radius, y1), (x2-radius, y2), color, -1)
    cv2.rectangle(overlay, (x1, y1+radius), (x2, y2-radius), color, -1)

    cv2.circle(overlay, (x1+radius, y1+radius), radius, color, -1)
    cv2.circle(overlay, (x2-radius, y1+radius), radius, color, -1)
    cv2.circle(overlay, (x1+radius, y2-radius), radius, color, -1)
    cv2.circle(overlay, (x2-radius, y2-radius), radius, color, -1)

    cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)

# Process frames
while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Recalculate text size
    (text_w, text_h), baseline = cv2.getTextSize(date_text, font, font_scale, thickness)

    # Box coordinates (top-right, auto size)
    box_x1 = width - text_w - 2 * pad_x - 10
    box_y1 = 10
    box_x2 = width - 10
    box_y2 = box_y1 + text_h + 2 * pad_y

    # Dynamic corner radius
    box_height = box_y2 - box_y1
    radius = int(box_height * 0.4)

    # Draw semi-transparent rounded rectangle background
    draw_rounded_rect(frame, (box_x1, box_y1), (box_x2, box_y2), (128, 128, 128), radius, alpha=0.6)

    # Put text
    text_x = box_x1 + pad_x
    text_y = box_y1 + pad_y + text_h
    cv2.putText(frame, date_text, (text_x, text_y), font, font_scale, text_color, thickness, cv2.LINE_AA)

    out.write(frame)

cap.release()
out.release()
cv2.destroyAllWindows()

print("Silent video created with date overlay:", date_text)

# Merge audio back using ffmpeg ---
cmd = [
    "ffmpeg", "-y",
    "-i", temp_video,       # processed video (silent)
    "-i", input_video,      # original video (with audio)
    "-c:v", "copy",         # copy video (don’t re-encode)
    "-c:a", "aac", "-map", "0:v:0", "-map", "1:a:0",
    output_video
]
subprocess.run(cmd)

print("Process completed with", output_video)
