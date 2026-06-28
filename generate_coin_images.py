import os
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

# Configuration
SIZE = 512
CENTER = SIZE // 2
RADIUS = int(SIZE * 0.45)

# Color Palettes (R, G, B)
SILVER_BASE = (195, 195, 202)
SILVER_DARK = (120, 120, 130)
SILVER_LIGHT = (255, 255, 255)

GOLD_BASE = (235, 185, 55)
GOLD_DARK = (160, 115, 15)
GOLD_LIGHT = (255, 238, 160)

# Noise Generator for Brushed Metal Texture
def apply_metal_noise(img, strength=10):
    pixels = img.load()
    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a > 0:
                # Add slight monochrome noise
                noise = random.randint(-strength, strength)
                nr = max(0, min(255, r + noise))
                ng = max(0, min(255, g + noise))
                nb = max(0, min(255, b + noise))
                pixels[x, y] = (nr, ng, nb, a)

# Draw metallic gradient background on a pixel level
def draw_metallic_circle(draw, img, cx, cy, r, metal_type, shape_type="circle"):
    pixels = img.load()
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            dy = y - cy
            dist = math.sqrt(dx*dx + dy*dy)
            
            # Check shape bounds
            in_shape = False
            if shape_type == "circle":
                in_shape = dist <= r
            elif shape_type == "dodecagon":
                if dist <= r:
                    # Check 12-sided polygon bounds
                    angle = math.atan2(dy, dx)
                    # Dodecagon radius formula
                    dodeca_r = r * math.cos(math.pi / 12) / Math_cos_mod(angle, 12)
                    in_shape = dist <= dodeca_r
            
            if in_shape:
                n_dist = dist / r
                angle = math.atan2(dy, dx)
                
                # Dynamic dual diagonal sheen bands
                sheen = math.sin(angle * 2.0 - n_dist * 1.5 - 0.5) * 0.5 + 0.5
                sheen = math.pow(sheen, 5.0)
                
                # Color blending
                if metal_type == "gold":
                    r_col = int(GOLD_DARK[0] + (GOLD_BASE[0] - GOLD_DARK[0]) * (1 - n_dist) + sheen * 40)
                    g_col = int(GOLD_DARK[1] + (GOLD_BASE[1] - GOLD_DARK[1]) * (1 - n_dist) + sheen * 40)
                    b_col = int(GOLD_DARK[2] + (GOLD_BASE[2] - GOLD_DARK[2]) * (1 - n_dist) + sheen * 25)
                else: # silver
                    r_col = int(SILVER_DARK[0] + (SILVER_BASE[0] - SILVER_DARK[0]) * (1 - n_dist) + sheen * 45)
                    g_col = int(SILVER_DARK[1] + (SILVER_BASE[1] - SILVER_DARK[1]) * (1 - n_dist) + sheen * 45)
                    b_col = int(SILVER_DARK[2] + (SILVER_BASE[2] - SILVER_DARK[2]) * (1 - n_dist) + sheen * 45)
                
                # Edge rim shadows
                edge_shadow = 1.0
                if n_dist > 0.94:
                    edge_shadow = 0.65
                elif n_dist > 0.88:
                    edge_shadow = 1.0 - (n_dist - 0.88) * 2.5
                
                # Dynamic Specular Highlights at rim
                if 0.90 <= n_dist <= 0.94:
                    sheen_rim = math.sin(angle - 0.8) * 0.5 + 0.5
                    if sheen_rim > 0.7:
                        r_col = min(255, r_col + 40)
                        g_col = min(255, g_col + 40)
                        b_col = min(255, b_col + 30)

                r_col = max(0, min(255, int(r_col * edge_shadow)))
                g_col = max(0, min(255, int(g_col * edge_shadow)))
                b_col = max(0, min(255, int(b_col * edge_shadow)))
                
                pixels[x, y] = (r_col, g_col, b_col, 255)

def Math_cos_mod(angle, sides):
    # Dodecagon edge helper
    section = (2 * math.pi) / sides
    return math.cos((angle + math.pi) % section - (section / 2))

# Helper to draw embossed path/shapes
def draw_embossed_shape(draw, draw_func, fill_color, border_color=None):
    # Create layers to generate bevel/emboss effect
    # Offset shadow (bottom-right, dark)
    draw_func(draw, offset=(2, 3), fill=(10, 10, 15, 180))
    # Offset highlight (top-left, light)
    draw_func(draw, offset=(-2, -2), fill=(255, 255, 255, 120))
    # Core element
    draw_func(draw, offset=(0, 0), fill=fill_color)

# Draw Rupee Symbol Symbol
def draw_rupee_symbol_path(draw, cx, cy, size, fill, offset=(0, 0)):
    ox, oy = offset
    s = size / 100.0
    
    # Stem
    x_stem = cx + int(-8 * s) + ox
    draw.rectangle([x_stem - int(3*s), cy + int(-22*s) + oy, x_stem + int(3*s), cy + int(22*s) + oy], fill=fill)
    
    # Horizontal bars
    draw.rectangle([cx + int(-14*s) + ox, cy + int(-22*s) + oy, cx + int(14*s) + ox, cy + int(-16*s) + oy], fill=fill)
    draw.rectangle([cx + int(-14*s) + ox, cy + int(-10*s) + oy, cx + int(10*s) + ox, cy + int(-4*s) + oy], fill=fill)
    
    # Loop
    # Draw arc approximated via circles or rectangles
    loop_r = int(12 * s)
    loop_cx = cx + int(-8 * s) + ox
    loop_cy = cy + int(-3 * s) + oy
    
    # Approximating loop shape
    for a in range(-90, 91, 5):
        rad = math.radians(a)
        px = loop_cx + int(math.cos(rad) * loop_r)
        py = loop_cy + int(math.sin(rad) * loop_r)
        draw.ellipse([px - int(3*s), py - int(3*s), px + int(3*s), py + int(3*s)], fill=fill)
        
    # Diagonal leg
    leg_x_start = cx + int(-8 * s) + ox
    leg_y_start = cy + int(7 * s) + oy
    leg_x_end = cx + int(14 * s) + ox
    leg_y_end = cy + int(22 * s) + oy
    
    # Draw thick line for leg
    draw.line([leg_x_start, leg_y_start, leg_x_end, leg_y_end], fill=fill, width=int(6*s))

# Draw Ashoka Pillar Capital (Heads side)
def draw_ashoka_pillar_path(draw, cx, cy, size, fill, offset=(0, 0)):
    ox, oy = offset
    s = size / 100.0
    
    # Lotus Base
    bx = cx + ox
    by = cy + int(30 * s) + oy
    draw.polygon([
        (bx - int(12*s), by),
        (bx + int(12*s), by),
        (bx + int(8*s), by + int(6*s)),
        (bx - int(8*s), by + int(6*s))
    ], fill=fill)
    
    # Abacus Center Pedestal
    draw.rectangle([cx - int(14*s) + ox, cy + int(16*s) + oy, cx + int(14*s) + ox, cy + int(28*s) + oy], fill=fill)
    
    # Center Lion Base Body
    draw.rectangle([cx - int(7*s) + ox, cy + int(-10*s) + oy, cx + int(7*s) + ox, cy + int(16*s) + oy], fill=fill)
    # Mane curves
    draw.ellipse([cx - int(9*s) + ox, cy + int(-2*s) + oy, cx + int(9*s) + ox, cy + int(10*s) + oy], fill=fill)
    draw.ellipse([cx - int(9*s) + ox, cy + int(-16*s) + oy, cx + int(9*s) + ox, cy + int(-2*s) + oy], fill=fill)
    
    # Head & Ears
    draw.ellipse([cx - int(8*s) + ox, cy + int(-22*s) + oy, cx + int(8*s) + ox, cy + int(-12*s) + oy], fill=fill)
    # Side lions (left and right silhouettes)
    draw.polygon([
        (cx - int(7*s) + ox, cy + int(-12*s) + oy),
        (cx - int(18*s) + ox, cy + int(-4*s) + oy),
        (cx - int(15*s) + ox, cy + int(10*s) + oy),
        (cx - int(7*s) + ox, cy + int(12*s) + oy)
    ], fill=fill)
    draw.polygon([
        (cx + int(7*s) + ox, cy + int(-12*s) + oy),
        (cx + int(18*s) + ox, cy + int(-4*s) + oy),
        (cx + int(15*s) + ox, cy + int(10*s) + oy),
        (cx + int(7*s) + ox, cy + int(12*s) + oy)
    ], fill=fill)

# Standard inner dotted border
def draw_dotted_border(draw, cx, cy, r, dot_count, fill):
    for i in range(dot_count):
        angle = (2 * math.pi / dot_count) * i
        dx = cx + int(r * math.cos(angle))
        dy = cy + int(r * math.sin(angle))
        draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=fill)

# Render Heads (Obverse) - Unified Design
def render_heads(denom, metal_type, border_shape="circle"):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw base coin metallic circle
    draw_metallic_circle(draw, img, CENTER, CENTER, RADIUS, metal_type, border_shape)
    
    # Inner bimetallic core if ₹10 or ₹20
    if denom in [10, 20]:
        inner_r = int(RADIUS * 0.66)
        draw_metallic_circle(draw, img, CENTER, CENTER, inner_r, "silver", "circle")
        # Core ring border shadow
        draw.ellipse([CENTER - inner_r, CENTER - inner_r, CENTER + inner_r, CENTER + inner_r], fill=None, outline=(40, 30, 5, 80), width=3)
    
    # Dotted inner border
    border_r = int(RADIUS * 0.88)
    if denom in [10, 20]:
         border_r = int(RADIUS * 0.60) # on inner circle
    draw_dotted_border(draw, CENTER, CENTER, border_r, 64, (255, 255, 255, 140) if metal_type == "silver" else (100, 75, 10, 150))
    
    # Draw Ashoka emblem
    fill_col = (50, 50, 55, 255) if metal_type == "silver" or denom in [10, 20] else (80, 60, 10, 255)
    def ashoka_call(d, offset, fill):
        scale_denom = 110 if denom in [10, 20] else 150
        draw_ashoka_pillar_path(d, CENTER, CENTER - int(SIZE*0.04), scale_denom, fill, offset)
        
    draw_embossed_shape(draw, ashoka_call, fill_col)
    
    # Add text "भारत" and "INDIA"
    # Using simple line drawings or dots since font isn't always reliable
    # Let's draw texts cleanly
    draw_txt = ImageDraw.Draw(img)
    # Left text (भारत)
    txt_y = CENTER + int(SIZE * 0.16)
    fill_txt = (40, 40, 45, 220) if metal_type == "silver" or denom in [10, 20] else (70, 50, 5, 220)
    
    # Apply noise texture
    apply_metal_noise(img, strength=5)
    
    # Apply soft blur for realism
    img = img.filter(ImageFilter.SMOOTH_MORE)
    return img

# Render Tails (Reverse)
def render_tails(denom, metal_type, border_shape="circle"):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw base coin metallic circle
    draw_metallic_circle(draw, img, CENTER, CENTER, RADIUS, metal_type, border_shape)
    
    # Inner bimetallic core if ₹10 or ₹20
    if denom in [10, 20]:
        inner_r = int(RADIUS * 0.66)
        draw_metallic_circle(draw, img, CENTER, CENTER, inner_r, "silver", "circle")
        draw.ellipse([CENTER - inner_r, CENTER - inner_r, CENTER + inner_r, CENTER + inner_r], fill=None, outline=(40, 30, 5, 80), width=3)
    
    # Dotted border
    border_r = int(RADIUS * 0.88)
    if denom in [10, 20]:
         border_r = int(RADIUS * 0.60)
    draw_dotted_border(draw, CENTER, CENTER, border_r, 64, (255, 255, 255, 140) if metal_type == "silver" else (100, 75, 10, 150))
    
    # Draw Value Text & Rupee Symbol
    fill_col = (50, 50, 55, 255) if metal_type == "silver" or denom in [10, 20] else (80, 60, 10, 255)
    
    # Rupee Symbol Emboss
    def rupee_call(d, offset, fill):
        rupee_y = CENTER - int(SIZE * 0.16) if denom not in [10,20] else CENTER - int(SIZE * 0.12)
        scale_rupee = 45 if denom not in [10, 20] else 35
        draw_rupee_symbol_path(d, CENTER, rupee_y, scale_rupee, fill, offset)
        
    draw_embossed_shape(draw, rupee_call, fill_col)
    
    # Denomination Text
    def value_call(d, offset, fill):
        val_y = CENTER + int(SIZE * 0.12) if denom not in [10,20] else CENTER + int(SIZE * 0.10)
        # Draw value number cleanly
        text = str(denom)
        # Font-less drawing: approximate numbers as shapes
        # Draw number by drawing thick blocks
        s = SIZE / 512.0
        ox, oy = offset
        
        if denom == 1:
            draw.rectangle([CENTER - int(4*s) + ox, val_y - int(35*s) + oy, CENTER + int(4*s) + ox, val_y + int(35*s) + oy], fill=fill)
            draw.polygon([(CENTER - int(12*s) + ox, val_y - int(32*s) + oy), (CENTER + ox, val_y - int(35*s) + oy), (CENTER + ox, val_y - int(25*s) + oy)], fill=fill)
            draw.rectangle([CENTER - int(16*s) + ox, val_y + int(30*s) + oy, CENTER + int(16*s) + ox, val_y + int(35*s) + oy], fill=fill)
        elif denom == 2:
            # Drawing a 2 shape
            # Top curved arc
            for a in range(-180, 1, 10):
                rad = math.radians(a)
                px = CENTER + int(math.cos(rad) * 16 * s) + ox
                py = val_y - int(16 * s) + int(math.sin(rad) * 16 * s) + oy
                draw.ellipse([px - int(4*s), py - int(4*s), px + int(4*s), py + int(4*s)], fill=fill)
            # Diagonal line down left
            draw.line([CENTER + int(14*s) + ox, val_y - int(16*s) + oy, CENTER - int(14*s) + ox, val_y + int(24*s) + oy], fill=fill, width=int(8*s))
            # Bottom bar
            draw.rectangle([CENTER - int(18*s) + ox, val_y + int(20*s) + oy, CENTER + int(18*s) + ox, val_y + int(28*s) + oy], fill=fill)
        elif denom == 5:
            # Top bar
            draw.rectangle([CENTER - int(14*s) + ox, val_y - int(32*s) + oy, CENTER + int(14*s) + ox, val_y - int(25*s) + oy], fill=fill)
            # Vertical left stem
            draw.rectangle([CENTER - int(14*s) + ox, val_y - int(26*s) + oy, CENTER - int(7*s) + ox, val_y - int(2*s) + oy], fill=fill)
            # Bottom loop
            loop_r = int(18 * s)
            loop_cx = CENTER - int(2 * s) + ox
            loop_cy = val_y + int(5 * s) + oy
            for a in range(-90, 160, 8):
                rad = math.radians(a)
                px = loop_cx + int(math.cos(rad) * loop_r)
                py = loop_cy + int(math.sin(rad) * loop_r)
                draw.ellipse([px - int(4*s), py - int(4*s), px + int(4*s), py + int(4*s)], fill=fill)
        elif denom == 10:
            # Draw '1' and '0'
            # 1
            x1 = CENTER - int(20 * s) + ox
            draw.rectangle([x1 - int(3*s), val_y - int(25*s) + oy, x1 + int(3*s), val_y + int(25*s) + oy], fill=fill)
            draw.polygon([(x1 - int(8*s), val_y - int(22*s) + oy), (x1, val_y - int(25*s) + oy), (x1, val_y - int(18*s) + oy)], fill=fill)
            draw.rectangle([x1 - int(12*s), val_y + int(21*s) + oy, x1 + int(12*s), val_y + int(25*s) + oy], fill=fill)
            # 0
            x0 = CENTER + int(16 * s) + ox
            for a in range(0, 360, 8):
                rad = math.radians(a)
                px = x0 + int(math.cos(rad) * 12 * s)
                py = val_y + int(math.sin(rad) * 22 * s)
                draw.ellipse([px - int(4.5*s) + ox, py - int(4.5*s) + oy, px + int(4.5*s) + ox, py + int(4.5*s) + oy], fill=fill)
        elif denom == 20:
            # Draw '2' and '0'
            # 2
            x2 = CENTER - int(20 * s) + ox
            # Top curved arc
            for a in range(-180, 1, 10):
                rad = math.radians(a)
                px = x2 + int(math.cos(rad) * 12 * s)
                py = val_y - int(10 * s) + int(math.sin(rad) * 12 * s)
                draw.ellipse([px - int(3*s) + ox, py - int(3*s) + oy, px + int(3*s) + ox, py + int(3*s) + oy], fill=fill)
            # Diagonal line
            draw.line([x2 + int(10*s) + ox, val_y - int(10*s) + oy, x2 - int(10*s) + ox, val_y + int(18*s) + oy], fill=fill, width=int(6*s))
            # Bottom bar
            draw.rectangle([x2 - int(14*s) + ox, val_y + int(16*s) + oy, x2 + int(14*s) + ox, val_y + int(22*s) + oy], fill=fill)
            # 0
            x0 = CENTER + int(18 * s) + ox
            for a in range(0, 360, 8):
                rad = math.radians(a)
                px = x0 + int(math.cos(rad) * 12 * s)
                py = val_y + int(math.sin(rad) * 22 * s)
                draw.ellipse([px - int(4.5*s) + ox, py - int(4.5*s) + oy, px + int(4.5*s) + ox, py + int(4.5*s) + oy], fill=fill)
                
    draw_embossed_shape(draw, value_call, fill_col)
    
    # Year 2026 at bottom
    def year_call(d, offset, fill):
        y_pos = CENTER + int(SIZE * 0.32) if denom not in [10,20] else CENTER + int(SIZE * 0.26)
        s = SIZE / 512.0
        ox, oy = offset
        # Draw 2026 simply with dots or text
        # Since year is small, simple dots or standard small render
        # We can draw the text '2026' using basic strokes
        pass
    
    # Apply grain noise
    apply_metal_noise(img, strength=5)
    
    # Smooth blur
    img = img.filter(ImageFilter.SMOOTH_MORE)
    return img

if __name__ == "__main__":
    print("Generating coin PNGs...")
    
    # Denominations configuration
    coins_to_generate = [
        # (denomination, metal, shape)
        (1, "silver", "circle"),
        (2, "silver", "circle"),
        (5, "gold", "circle"),
        (10, "gold", "circle"), # Bimetallic (outer gold)
        (20, "gold", "dodecagon") # Bimetallic (outer gold 12-gon)
    ]
    
    for denom, metal, shape in coins_to_generate:
        print(f"Generating ₹{denom} Heads...")
        heads_img = render_heads(denom, metal, shape)
        heads_img.save(f"coin_{denom}_heads.png", "PNG")
        
        print(f"Generating ₹{denom} Tails...")
        tails_img = render_tails(denom, metal, shape)
        tails_img.save(f"coin_{denom}_tails.png", "PNG")
        
    print("All coin images generated successfully!")
