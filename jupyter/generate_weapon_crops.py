import cv2
import os

frames_path = r"C:\Bgmi project\Data\frames"
output_dir = r"C:\Bgmi project\Data\jupyter\weapon_crops"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# A few test frames that we know exist
test_frames = ["frame_0300.jpg", "frame_0500.jpg", "frame_0800.jpg", "frame_1200.jpg"]

def extract_weapon_roi(frame_name):
    full_path = os.path.join(frames_path, frame_name)
    img = cv2.imread(full_path)
    
    if img is None:
        print(f"Could not load: {full_path}")
        return
    
    h, w = img.shape[:2]
    
    # Crop the bottom center where the active weapon is typically located.
    # We are taking a generous crop from X: 35% to 65% and Y: 80% to 100%
    # This ensures the weapon icon is definitely captured inside this box.
    y1 = int(h * 0.80)
    y2 = h
    x1 = int(w * 0.35)
    x2 = int(w * 0.65)
    
    roi = img[y1:y2, x1:x2]
    
    # Save the chunk
    save_path = os.path.join(output_dir, f"roi_{frame_name}")
    cv2.imwrite(save_path, roi)
    print(f"Saved weapon ROI for {frame_name} to {save_path}")

for f in test_frames:
    extract_weapon_roi(f)

print(f"\nAwesome! Go check the '{output_dir}' folder. You'll see the bottom-center cutouts.")
print("Open those cutouts and use the Windows Snipping Tool (Win + Shift + S) to cleanly snip just the white outline/silhouette of the gun.")
print("Save those snips as 'm416.jpg', 'akm.jpg', etc., in the same jupyter folder!")
