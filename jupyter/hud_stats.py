import cv2
import easyocr
import re

def extract_hud_stats(frame_path, reader=None):
    """
    Extracts purely the 'Remaining' players and 'Team' count from the top-left HUD.
    """
    img = cv2.imread(frame_path)
    if img is None:
        print(f"Error loading {frame_path}")
        return None

    # The HUD stats "Remaining | Team | Time" is roughly at x: 0-600, y: 0-50
    roi = img[0:50, 0:600]
    
    # Preprocessing to improve OCR accuracy on small digits
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    scaled = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
    
    # Initialize EasyOCR (using English, allowing numbers and key characters)
    if reader is None:
        reader = easyocr.Reader(['en'], gpu=False)
        
    results = reader.readtext(scaled, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789: ')
    
    # Data extraction logic based on the text bounding boxes parsing left-to-right
    parsed_stats = {
        "remaining": None,
        "team": None,
        "time": None
    }
    
    # The output from EasyOCR is usually sorted top-to-bottom, then left-to-right
    # Let's flatten the recognized text into a list
    text_items = [text.strip() for bbox, text, prob in results if prob > 0.4]
    
    for i, text in enumerate(text_items):
        clean_text = text.lower()
        if "remain" in clean_text and i + 1 < len(text_items):
            # The next element should be the number
            num_str = re.sub(r'[^0-9]', '', text_items[i+1])
            if num_str:
                parsed_stats["remaining"] = int(num_str)
                
        elif "team" in clean_text and i + 1 < len(text_items):
            # The next element should be the team count
            num_str = re.sub(r'[^0-9]', '', text_items[i+1])
            if num_str:
                parsed_stats["team"] = int(num_str)

        elif "time" in clean_text and i + 1 < len(text_items):
             time_str = text_items[i+1] # e.g. '29: 19'
             parsed_stats["time"] = time_str
             
    return parsed_stats

if __name__ == "__main__":
    test_frame = r"c:\Bgmi project\Data\frames\frame_0300.jpg"
    print(f"Testing OCR on: {test_frame}")
    stats = extract_hud_stats(test_frame)
    print("Extracted Data:", stats)
