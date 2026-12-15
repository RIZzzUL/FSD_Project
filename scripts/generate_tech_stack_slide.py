import os
import fitz
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Output file path
OUTPUT_PATH = "PackWise_Tech_Stack_Slide_Reference.png"
DECK_PATH = "06_DECK/PackWise_Tech_Stack_Slide_Reference.png"
PANEL_PATH = "PackWise_Tech_Stack_Left_Panel.png"
PANEL_DECK_PATH = "06_DECK/PackWise_Tech_Stack_Left_Panel.png"

TEMPLATE_PATH = "/Users/aadeshkhande/.gemini/antigravity-ide/brain/f148851b-8cc6-4190-8303-71fab36a6662/.user_uploaded/media_1790682902918.png"

tmpl = Image.open(TEMPLATE_PATH).convert("RGBA")
W, H = 2048, 1154
slide = tmpl.resize((W, H), Image.Resampling.LANCZOS)
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

FONT_BOLD = "./fonts/GoogleSans-Bold.ttf"
FONT_MED = "./fonts/GoogleSans-Medium.ttf"
FONT_REG = "./fonts/GoogleSans-Regular.ttf"

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except:
        return ImageFont.load_default()

f_badge = get_font(FONT_BOLD, 17)
f_chip = get_font(FONT_BOLD, 14)
f_sub = get_font(FONT_REG, 15)
f_banner = get_font(FONT_BOLD, 22)
f_bullet_title = get_font(FONT_BOLD, 17)
f_bullet_body = get_font(FONT_REG, 15)
f_arch_title = get_font(FONT_BOLD, 21)
f_arch_sub = get_font(FONT_REG, 15)

def draw_rounded_rect(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_pill(draw, x, y, text, font, fill="#1E3A8A", text_color="#FFFFFF", pad_x=12, pad_y=5, radius=10):
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    box = [x, y, x + tw + 2*pad_x, y + th + 2*pad_y]
    draw.rounded_rectangle(box, radius=radius, fill=fill)
    draw.text((x + pad_x, y + pad_y - bbox[1]), text, font=font, fill=text_color)
    return box, tw + 2*pad_x

def paste_logo(canvas, name, x, y, max_h=36, max_w=75):
    path = f"scratch/logos/{name}.png"
    if os.path.exists(path):
        logo = Image.open(path).convert("RGBA")
        ratio = min(max_w / logo.width, max_h / logo.height)
        new_size = (int(logo.width * ratio), int(logo.height * ratio))
        logo = logo.resize(new_size, Image.Resampling.LANCZOS)
        canvas.paste(logo, (x, y + (max_h - new_size[1]) // 2), logo)
        return new_size[0]
    return 0

def wrap_text(text, font, max_w):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = cur + (" " if cur else "") + w
        bbox = font.getbbox(test)
        if (bbox[2] - bbox[0]) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

card_bg = (255, 255, 255, 248)
card_border = "#CBD5E1"
pill_bg = "#1E3A8A"

# Card 1: Data & Standards
box_c1 = [35, 120, 465, 332]
draw_rounded_rect(draw, box_c1, radius=14, fill=card_bg, outline=card_border, width=2)
draw_pill(draw, 50, 134, "Data & Standards", f_badge, fill=pill_bg)

cur_x = 50
cur_x += paste_logo(overlay, "duckdb_icon", cur_x, 175, max_h=32, max_w=40) + 10
cur_x += paste_logo(overlay, "sqlite", cur_x, 175, max_h=32, max_w=65) + 10
cur_x += paste_logo(overlay, "openfoodfacts_logo", cur_x, 175, max_h=30, max_w=105) + 10
_, bw = draw_pill(draw, cur_x, 177, "ICMR-NIN", f_chip, fill="#0284C7", pad_x=8, pad_y=4)
cur_x += bw + 8
draw_pill(draw, cur_x, 177, "ASTM/ISO", f_chip, fill="#475569", pad_x=8, pad_y=4)

draw.text((50, 222), "• 15,828 Indian Retail SKUs (DuckDB + Parquet)", font=f_sub, fill="#1E293B")
draw.text((50, 246), "• ICMR-NIN IFCT: 151 Nutrients × 528 Foods", font=f_sub, fill="#1E293B")
draw.text((50, 270), "• ASTM D3985 (OTR) & ASTM F1249 (WVTR)", font=f_sub, fill="#1E293B")
draw.text((50, 294), "• Peer-reviewed empirical respiration literature", font=f_sub, fill="#64748B")

# Card 2: Physics & Modeling Engine
box_c2 = [485, 120, 920, 332]
draw_rounded_rect(draw, box_c2, radius=14, fill=card_bg, outline=card_border, width=2)
draw_pill(draw, 500, 134, "Physics & Modeling Engine", f_badge, fill=pill_bg)

cur_x = 500
cur_x += paste_logo(overlay, "python", cur_x, 175, max_h=32, max_w=36) + 12
cur_x += paste_logo(overlay, "numpy", cur_x, 175, max_h=32, max_w=55) + 12
cur_x += paste_logo(overlay, "pydantic", cur_x, 175, max_h=32, max_w=38) + 12
draw_pill(draw, cur_x, 177, "MCDM TOPSIS", f_chip, fill="#0D9488", pad_x=8, pad_y=4)

draw.text((500, 222), "• Inverted shelf-life equations for OTR & WVTR", font=f_sub, fill="#1E293B")
draw.text((500, 246), "• Coupled non-linear MAP gas balance solver", font=f_sub, fill="#1E293B")
draw.text((500, 270), "• Arrhenius activation energy (10°C → 38°C)", font=f_sub, fill="#1E293B")
draw.text((500, 294), "• WSM, WPM, WASPAS & DoM aggregation", font=f_sub, fill="#64748B")

# Card 3: Backend & Refusal API
box_c3 = [35, 345, 465, 558]
draw_rounded_rect(draw, box_c3, radius=14, fill=card_bg, outline=card_border, width=2)
draw_pill(draw, 50, 359, "Backend & Refusal API", f_badge, fill=pill_bg)

cur_x = 50
cur_x += paste_logo(overlay, "fastapi", cur_x, 400, max_h=32, max_w=85) + 14
cur_x += paste_logo(overlay, "pytest_color", cur_x, 400, max_h=32, max_w=34) + 14
_, bw1 = draw_pill(draw, cur_x, 402, "Uvicorn ASGI", f_chip, fill="#64748B", pad_x=8, pad_y=4)
cur_x += bw1 + 10
draw_pill(draw, cur_x, 402, "R-01 — R-06", f_chip, fill="#DC2626", pad_x=8, pad_y=4)

draw.text((50, 448), "• FastAPI v0.115 asynchronous high-speed REST", font=f_sub, fill="#1E293B")
draw.text((50, 472), "• Typed Pydantic v2 data boundary validation", font=f_sub, fill="#1E293B")
draw.text((50, 496), "• Strict R-01 to R-06 refusal contract (0% hallucination)", font=f_sub, fill="#1E293B")
draw.text((50, 520), "• 9 exact arithmetic reproduction test targets", font=f_sub, fill="#64748B")

# Card 4: Frontend & Client Delivery
box_c4 = [485, 345, 920, 558]
draw_rounded_rect(draw, box_c4, radius=14, fill=card_bg, outline=card_border, width=2)
draw_pill(draw, 500, 359, "Frontend & Client Delivery", f_badge, fill=pill_bg)

cur_x = 500
cur_x += paste_logo(overlay, "nextjs", cur_x, 400, max_h=32, max_w=36) + 10
cur_x += paste_logo(overlay, "react", cur_x, 400, max_h=32, max_w=36) + 10
cur_x += paste_logo(overlay, "typescript", cur_x, 400, max_h=32, max_w=32) + 10
cur_x += paste_logo(overlay, "tailwindcss", cur_x, 400, max_h=32, max_w=38) + 10
cur_x += paste_logo(overlay, "threejs", cur_x, 400, max_h=32, max_w=32) + 10
cur_x += paste_logo(overlay, "firebase", cur_x, 400, max_h=32, max_w=32) + 10

draw.text((500, 448), "• Next.js 16 (App Router) + React 19 + TypeScript", font=f_sub, fill="#1E293B")
draw.text((500, 472), "• Tailwind CSS v4 + shadcn/ui + Motion v13 wizard", font=f_sub, fill="#1E293B")
draw.text((500, 496), "• Three.js / React Three Fiber 3D packaging geometry", font=f_sub, fill="#1E293B")
draw.text((500, 520), "• next-intl 10 Indian languages + 1-click guest login", font=f_sub, fill="#64748B")

# Lower banner & narrative
box_banner = [35, 574, 920, 616]
draw_rounded_rect(draw, box_banner, radius=10, fill="#1E3A8A")
draw.text((50, 584), "How we utilized our tech stack:", font=f_banner, fill="#FFFFFF")

box_details = [35, 624, 920, 1075]
draw_rounded_rect(draw, box_details, radius=14, fill=card_bg, outline=card_border, width=2)

bullets = [
    (
        "Data Ingestion & Metrology:",
        "Ingested 15,828 Indian retail SKUs from Open Food Facts using an in-memory DuckDB + Parquet pipeline, joined with ICMR-NIN IFCT 2017 (151 nutrient metrics across 528 Indian foods). All material barriers are grounded in audited ASTM/ISO test standards (ASTM D3985, F1249, E96) at explicit storage conditions (T, RH) to eliminate vendor-reporting discrepancies."
    ),
    (
        "Physics-Driven Modeling Engine:",
        "Engineered a pure deterministic mathematical engine in Python/NumPy rather than an ungrounded black-box model. Solves required OTR/WVTR using inverted mass balance, models non-linear MAP gas respiration equilibrium (5% O2 / 3–4% CO2), corrects for ambient temperature via Arrhenius activation, and ranks multi-layer laminates via MCDM (TOPSIS/WSM) with Degree of Membership scoring."
    ),
    (
        "Refusal Architecture & Verification:",
        "Guaranteed zero hallucination through a formal R-01 to R-06 refusal contract that programmatically rejects contradictory constraints or missing critical physiological data. Verified and benchmarked against 9 published peer-reviewed arithmetic reproduction targets (Mangaraj et al. 2014, Gichau et al. 2020, AMETEK MOCON) with zero measurement drift."
    ),
    (
        "Client Delivery & Accessibility:",
        "Built on Next.js 16 (App Router) + React 19 + FastAPI, featuring a responsive Tailwind CSS v4 + shadcn/ui design system with fluid Motion v13 step animations and interactive 3D Three.js packaging viewers. Fully localized into 10 Indian regional languages (next-intl) and equipped with Firebase Auth 1-click anonymous guest evaluator access."
    ),
]

y_pos = 642
for title, body in bullets:
    draw.text((52, y_pos), "• " + title, font=f_bullet_title, fill="#1E3A8A")
    y_pos += 24
    lines = wrap_text(body, f_bullet_body, 840)
    for line in lines:
        draw.text((68, y_pos), line, font=f_bullet_body, fill="#334155")
        y_pos += 20
    y_pos += 10

# Right Half Architecture Box
box_arch = [970, 120, 2015, 1075]
draw_rounded_rect(draw, box_arch, radius=16, fill=(255, 255, 255, 240), outline="#94A3B8", width=2)

box_arch_header = [970, 120, 2015, 168]
draw_rounded_rect(draw, box_arch_header, radius=14, fill="#0F172A")
draw.text((990, 132), "Architecture Diagram", font=f_arch_title, fill="#FFFFFF")
draw.text((1250, 137), "— End-to-End Scientific System Flow", font=f_arch_sub, fill="#94A3B8")

steps = [
    ("1. USER INPUT SPECIFICATION", "Commodity (Produce / Dry Goods) · Mass (g) · Target Shelf Life (Days) · Storage Temp (°C) & RH (%)", "#EFF6FF", "#1D4ED8", "#BFDBFE"),
    ("2. DATA & METROLOGY RETRIEVAL", "ICMR-NIN IFCT 2017 (528 Foods) · Open Food Facts India (15,828 SKUs) · ASTM/ISO Barrier Database (SQLite)", "#F0FDF4", "#15803D", "#BBF7D0"),
    ("3. DETERMINISTIC PHYSICS & SOLVER ENGINE", "Inverted Mass Balance (OTR / WVTR) · Coupled MAP Respiration Solver · Arrhenius Temperature Normalization", "#FEF3C7", "#B45309", "#FDE68A"),
    ("4. API BOUNDARY & DECISION GATEWAY", "FastAPI v0.115 · R-01 to R-06 Refusal Validator · MCDM Multi-Attribute Ranking (WSM / TOPSIS / DoM)", "#F5F3FF", "#6D28D9", "#DDD6FE"),
    ("5. PRESENTATION & CLIENT DELIVERY", "Next.js 16 + React 19 · Interactive 3D Packaging Model (Three.js) · 10 Indian Regional Languages · PDF Spec Export", "#FDF2F8", "#BE185D", "#FBCFE8"),
]

flow_y = 195
box_w = 980
for i, (head, desc, bg_col, title_col, border_col) in enumerate(steps):
    step_box = [1000, flow_y, 1000 + box_w, flow_y + 115]
    draw_rounded_rect(draw, step_box, radius=12, fill=bg_col, outline=border_col, width=2)
    draw.text((1025, flow_y + 18), head, font=f_bullet_title, fill=title_col)
    lines = wrap_text(desc, f_bullet_body, box_w - 50)
    line_y = flow_y + 50
    for l in lines:
        draw.text((1025, line_y), l, font=f_bullet_body, fill="#334155")
        line_y += 20
    flow_y += 135
    if i < len(steps) - 1:
        arrow_cx = 1000 + box_w // 2
        draw.line([(arrow_cx, flow_y - 20), (arrow_cx, flow_y - 4)], fill="#64748B", width=3)
        draw.polygon([(arrow_cx - 7, flow_y - 8), (arrow_cx + 7, flow_y - 8), (arrow_cx, flow_y)], fill="#64748B")

draw.text((1200, 1040), "Note: Place your detailed microservices / flow architecture diagram here", font=f_arch_sub, fill="#64748B")

final_image = Image.alpha_composite(slide, overlay)
final_image = final_image.convert("RGB")
final_image.save(OUTPUT_PATH, quality=95)
final_image.save(DECK_PATH, quality=95)

# Crop left panel
left_panel = final_image.crop((20, 110, 935, 1085))
left_panel.save(PANEL_PATH, quality=95)
left_panel.save(PANEL_DECK_PATH, quality=95)

print(f"Generated {OUTPUT_PATH} and {PANEL_PATH}")
