import cv2
import numpy as np
import sys
import time
import math
import os

ASCII_CHARS = " .:-=+*#%@"

def animate_frame(base_img, t):
    frame = base_img.copy()
    h, w, _ = frame.shape

    # 1. Subtle breathing/zoom pulse effect
    scale = 1.0 + 0.03 * math.sin(t * 2.0)
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, 0, scale)
    frame = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)

    # 2. Periodic realistic blinking every 3.5 seconds across the eye line
    blink_cycle = t % 3.5
    if blink_cycle > 3.25:
        close_ratio = 1.0 - abs(blink_cycle - 3.375) / 0.125
        # Targets the upper-middle eye region (adjust 0.42 if eyes are higher/lower in your pic)
        eye_y = int(h * 0.42)
        band = int((h * 0.12) * close_ratio)
        
        # Sample natural skin/shadow tone near the eye line for realistic eyelids
        eyelid_color = frame[max(0, eye_y - int(h * 0.1)), w // 2].tolist()
        cv2.rectangle(frame, (0, eye_y - band), (w, eye_y + band), eyelid_color, -1)

    # 3. Subtle neon contrast & glow pulse
    glow = 1.0 + 0.15 * math.sin(t * 3.0)
    frame = np.clip(frame.astype(np.float32) * glow, 0, 255).astype(np.uint8)
    
    return frame

def frame_to_ascii(frame, new_width=130):
    height, width, _ = frame.shape
    new_height = int((height / float(width)) * new_width * 0.5)
    
    resized = cv2.resize(frame, (new_width, new_height))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    
    lines = []
    for y in range(new_height):
        line = ""
        for x in range(new_width):
            b, g, r = resized[y, x]
            brightness = gray[y, x]
            char = ASCII_CHARS[int(brightness / 256 * len(ASCII_CHARS))]
            line += f"\033[38;2;{r};{g};{b}m{char}\033[0m"
        lines.append(line)
    return "\n".join(lines)

def main():
    img_path = "your_photo.jpg"
    base_img = cv2.imread(img_path)
    
    if base_img is None:
        print(f"Error: Could not find '{img_path}'.")
        return

    os.system('clear')
    sys.stdout.write("\033[?25l")
    start_time = time.time()

    try:
        while True:
            t = time.time() - start_time
            anim_frame = animate_frame(base_img, t)
            ascii_art = frame_to_ascii(anim_frame, new_width=130)
            sys.stdout.write("\033[H" + ascii_art)
            sys.stdout.flush()
            time.sleep(0.03)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[0m\n")

if __name__ == "__main__":
    main()
