import cv2
import easyocr
import re

frame_path = r"c:\Bgmi project\Data\frames\frame_0300.jpg"

img = cv2.imread(frame_path)
if img is None:
    print("Error loading image")
    exit()

# Crop top-left bar
# Extending width to 600 just in case to capture all top stats fully
roi = img[0:50, 0:600]

# Convert to grayscale
gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

# Scale up by 2x for better OCR recognition of small digits
scaled = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)

# Better thresholding to get digits (digits might not be pure 255 white, let's use 150)
_, thresh = cv2.threshold(scaled, 150, 255, cv2.THRESH_BINARY)
cv2.imwrite("top_left_bar_thresh_v2.jpg", thresh)

# We can also use adaptive thresholding or just send grayscale
cv2.imwrite("top_left_bar_scaled.jpg", scaled)

reader = easyocr.Reader(['en'], gpu=False)

print("--- OCR on simply scaled grayscale ---")
results = reader.readtext(scaled, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:  ')
for bbox, text, prob in results:
    print(f"[{prob:.2f}] '{text}' at {bbox[0][0]}")

print("--- OCR on thresholded ---")
results = reader.readtext(thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:  ')
for bbox, text, prob in results:
    print(f"[{prob:.2f}] '{text}' at {bbox[0][0]}")

