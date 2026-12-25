import cv2
import numpy as np
import sys
import time
import math
import os

ASCII_CHARS = " .:-=+*#%@"

def draw_eyes_frame(t):
    # Create a black canvas (height=200, width=400)
    canvas = np.zeros((200, 400, 3), dtype=np.uint8)
    
    # Calculate eye look direction (smooth side-to-side movement)
    look_x = int(math.sin(t * 1.5) * 18)
    look_y = int(math.cos(t * 0.8) * 6)
    
    # Calculate blinking (closes every ~3.5 seconds)
    blink_cycle = t % 3.5
    if blink_cycle > 3.2:
        lid_open = abs(blink_cycle - 3.35) / 0.15
    else:
        lid_open = 1.0

    # Eye positions (Left and Right)
    centers = [(120, 100), (280, 100)]
    
    for cx, cy in centers:
        # 1. Draw glowing outer sclera (white/blueish tint)
        cv2.ellipse(canvas, (cx, cy), (55, int(35 * lid_open)), 0, 0, 360, (220, 230, 255), -1)
        
        if lid_open > 0.2:
            # 2. Draw colored iris (cyan/blue neon look)
            iris_x = cx + look_x
            iris_y = cy + look_y
            cv2.circle(canvas, (iris_x, iris_y), 22, (255, 180, 0), -1)
            cv2.circle(canvas, (iris_x, iris_y), 16, (255, 100, 0), -1)
            
            # 3. Draw dark pupil
            cv2.circle(canvas, (iris_x, iris_y), 9, (10, 10, 10), -1)
            
            # 4. Draw white eye reflection (glint)
            cv2.circle(canvas, (iris_x - 6, iris_y - 6), 4, (255, 255, 255), -1)

        # 5. Mask top and bottom eyelids cleanly
        cv2.rectangle(canvas, (cx - 65, 0), (cx + 65, int(cy - 35 * lid_open)), (0, 0, 0), -1)
        cv2.rectangle(canvas, (cx - 65, int(cy + 35 * lid_open)), (cx + 65, 200), (0, 0, 0), -1)

    return canvas

def frame_to_ascii(frame, new_width=120):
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
            if brightness < 15:
                line += " "
            else:
                char = ASCII_CHARS[int(brightness / 256 * len(ASCII_CHARS))]
                line += f"\033[38;2;{r};{g};{b}m{char}\033[0m"
        lines.append(line)
    return "\n".join(lines)

def main():
    os.system('clear')
    # Hide cursor for clean visual
    sys.stdout.write("\033[?25l")
    start_time = time.time()
    
    try:
        while True:
            t = time.time() - start_time
            frame = draw_eyes_frame(t)
            ascii_art = frame_to_ascii(frame, new_width=120)
            sys.stdout.write("\033[H" + ascii_art)
            sys.stdout.flush()
            time.sleep(0.03)
    except KeyboardInterrupt:
        pass
    finally:
        # Show cursor again and clear formatting
        sys.stdout.write("\033[?25h\033[0m\n")

if __name__ == "__main__":
    main()

