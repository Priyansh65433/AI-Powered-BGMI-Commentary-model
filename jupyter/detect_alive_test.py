import cv2
import easyocr
import json

frame_path = r"c:\Bgmi project\Data\frames\frame_0800.jpg"

img = cv2.imread(frame_path)
if img is None:
    print("Error loading image")
    exit()

reader = easyocr.Reader(['en'], gpu=False)

# Let's crop only the top third of the screen to save time (Alive/Kills are somewhere in the top half)
height, width = img.shape[:2]
top_half = img[0:int(height*0.3), 0:width]

print("Running OCR on the top 30% of the screen...")
results = reader.readtext(top_half)

detected_text = []
for (bbox, text, prob) in results:
    # Bbox format: [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
    # We want to format neatly
    coords = f"x:{int(bbox[0][0])}-{int(bbox[1][0])}, y:{int(bbox[0][1])}-{int(bbox[2][1])}"
    detected_text.append(f"[{prob:.2f}] '{text}' at {coords}")

for d in detected_text:
    print(d)
    

