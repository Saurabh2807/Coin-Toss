import math
from PIL import Image, ImageDraw, ImageFilter

def create_gold_gradient_pixel(x, y, cx, cy, radius):
    # Calculate distance and angle from center
    dx = x - cx
    dy = y - cy
    dist = math.sqrt(dx*dx + dy*dy)
    if dist > radius:
        return (0, 0, 0, 0) # Transparent outside circular bounds
    
    # Normalized distance (0 to 1)
    n_dist = dist / radius
    
    # Angle in radians (-pi to pi)
    angle = math.atan2(dy, dx)
    # Normalized angle to 0..1
    angle_norm = (angle + math.pi) / (2 * math.pi)
    
    # Dynamic metallic reflection overlay based on angle and distance
    # Creates two bright sheen lines running diagonally
    sheen = math.sin(angle * 2.0 - n_dist * 1.5) * 0.5 + 0.5
    sheen = math.pow(sheen, 4.0) # Sharpen the reflection
    
    # Base metallic gold color
    r_base = 244 - n_dist * 40
    g_base = 197 - n_dist * 50
    b_base = 66 - n_dist * 30
    
    # Add sheen highlight
    r = int(r_base + sheen * 40)
    g = int(g_base + sheen * 40)
    b = int(b_base + sheen * 20)
    
    # Clamping
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    
    # Subtly darken edges for 3D look
    edge_darkening = 1.0
    if n_dist > 0.85:
        # Rim highlight / shadow transition
        edge_darkening = 1.0 - (n_dist - 0.85) * 3.5
        edge_darkening = max(0.5, edge_darkening)
        
    return (int(r * edge_darkening), int(g * edge_darkening), int(b * edge_darkening), 255)

def generate_icon(size):
    # Create image with alpha channel
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    cx, cy = size // 2, size // 2
    # Margin of 8% to make it maskable and fit well
    radius = int(size * 0.42)
    
    # Generate metallic gold background pixel by pixel for high fidelity gradients
    for y in range(size):
        for x in range(size):
            color = create_gold_gradient_pixel(x, y, cx, cy, radius)
            if color[3] > 0:
                image.putpixel((x, y), color)
                
    # Add premium 3D rim rings
    draw.arc([cx - radius, cy - radius, cx + radius, cy + radius], 0, 360, fill=(255, 235, 150, 255), width=int(size * 0.015))
    draw.arc([cx - radius + int(size * 0.02), cy - radius + int(size * 0.02), cx + radius - int(size * 0.02), cy + radius - int(size * 0.02)], 0, 360, fill=(180, 130, 20, 255), width=int(size * 0.01))
    
    # Draw Inner silver disc (Bimetallic look, similar to ₹10 / ₹20)
    inner_radius = int(radius * 0.65)
    for y in range(cy - inner_radius, cy + inner_radius + 1):
        for x in range(cx - inner_radius, cx + inner_radius + 1):
            dx = x - cx
            dy = y - cy
            dist = math.sqrt(dx*dx + dy*dy)
            if dist <= inner_radius:
                n_dist = dist / inner_radius
                angle = math.atan2(dy, dx)
                sheen = math.sin(angle * 2.0 - n_dist * 2.0 + 1.0) * 0.5 + 0.5
                sheen = math.pow(sheen, 6.0)
                
                # Silver colors
                base_val = 200 - int(n_dist * 30)
                r = int(base_val + sheen * 55)
                g = int(base_val + sheen * 55)
                b = int(base_val + sheen * 55)
                
                # Edge shading for inner ring
                edge_shadow = 1.0
                if dist > inner_radius * 0.9:
                    edge_shadow = 1.0 - (dist / inner_radius - 0.9) * 4.0
                    edge_shadow = max(0.6, edge_shadow)
                elif dist < inner_radius * 0.15:
                    edge_shadow = 0.85
                    
                color = (int(r * edge_shadow), int(g * edge_shadow), int(b * edge_shadow), 255)
                image.putpixel((x, y), color)
                
    # Inner silver disc ring border
    draw.arc([cx - inner_radius, cy - inner_radius, cx + inner_radius, cy + inner_radius], 0, 360, fill=(150, 150, 150, 255), width=int(size * 0.008))
    
    # Draw Rupee Symbol (₹) in the center with 3D embossed look
    # We draw the symbol manually using lines to be font-independent
    scale = size / 512.0
    
    def draw_rupee(offset_x, offset_y, color):
        # Coordinates relative to center
        # Vertical stem
        stem_x = cx + int(-40 * scale) + offset_x
        stem_y_start = cy + int(-100 * scale) + offset_y
        stem_y_end = cy + int(100 * scale) + offset_y
        draw.line([stem_x, stem_y_start, stem_x, stem_y_end], fill=color, width=int(25 * scale))
        
        # Horizontal top bar
        bar1_x_start = cx + int(-60 * scale) + offset_x
        bar1_x_end = cx + int(60 * scale) + offset_x
        bar1_y = cy + int(-100 * scale) + offset_y
        draw.line([bar1_x_start, bar1_y, bar1_x_end, bar1_y], fill=color, width=int(20 * scale))
        
        # Horizontal middle bar
        bar2_x_start = cx + int(-60 * scale) + offset_x
        bar2_x_end = cx + int(50 * scale) + offset_x
        bar2_y = cy + int(-60 * scale) + offset_y
        draw.line([bar2_x_start, bar2_y, bar2_x_end, bar2_y], fill=color, width=int(20 * scale))
        
        # Curve of the loop (R-like upper loop)
        # Using arcs or poly-line approximation
        loop_center_x = cx + int(-40 * scale) + offset_x
        loop_center_y = cy + int(-20 * scale) + offset_y
        loop_r = int(40 * scale)
        
        # Draw a semi-circle/arc for the loop
        draw.arc([loop_center_x - loop_r, loop_center_y - loop_r, loop_center_x + loop_r, loop_center_y + loop_r], 270, 90, fill=color, width=int(20 * scale))
        
        # Diagonal leg
        leg_start_x = cx + int(-25 * scale) + offset_x
        leg_start_y = cy + int(15 * scale) + offset_y
        leg_end_x = cx + int(50 * scale) + offset_x
        leg_end_y = cy + int(90 * scale) + offset_y
        draw.line([leg_start_x, leg_start_y, leg_end_x, leg_end_y], fill=color, width=int(22 * scale))

    # Shadow/3D offset layer
    draw_rupee(int(2 * scale), int(3 * scale), (20, 20, 20, 200))
    # Main gold/bronze color for the text emboss
    draw_rupee(0, 0, (230, 180, 50, 255))
    # Soft highlight on top
    draw_rupee(int(-1 * scale), int(-1 * scale), (255, 240, 180, 255))

    # Apply subtle anti-aliasing filter
    image = image.filter(ImageFilter.SMOOTH)
    return image

if __name__ == "__main__":
    print("Generating 192x192 icon...")
    icon_192 = generate_icon(192)
    icon_192.save("icon-192.png", "PNG")
    print("icon-192.png saved successfully.")
    
    print("Generating 512x512 icon...")
    icon_512 = generate_icon(512)
    icon_512.save("icon-512.png", "PNG")
    print("icon-512.png saved successfully.")
