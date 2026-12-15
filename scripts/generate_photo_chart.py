import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from PIL import Image, ImageOps, ImageDraw
import numpy as np
from matplotlib import font_manager
import shutil
import os

OUTPUT = 'PackWise_Photo_Chart.png'

# 1. COLOR PALETTE (Matching slide blush theme, with high-contrast text)
BG = '#FFF8F6'
BORDER = '#E2CDC8'
GRID = '#E2CCC6'
BASELINE = '#D6C4BF'
COMPETITOR = '#CD8F88'
PACKWISE = '#A8443D'
GREEN = '#145A32'          # Deeper green for bold slide contrast
DARK = '#0D1B2A'           # Ultra-dark navy/black matching slide table text
TEXT_DARK = '#142236'      # Deep high-contrast charcoal for citations
PALE_GREEN = '#D8EEDC'
DARK_RED = '#78231C'

# 2. TYPOGRAPHY: OFFICIAL GOOGLE SANS
font_path_bold = 'fonts/GoogleSans-Bold.ttf'
font_path_med = 'fonts/GoogleSans-Medium.ttf'
font_path_reg = 'fonts/GoogleSans-Regular.ttf'

font_bold = font_manager.FontProperties(fname=font_path_bold)
font_med = font_manager.FontProperties(fname=font_path_med)
font_reg = font_manager.FontProperties(fname=font_path_reg)

# Helper function to create bold text with extra stroke weight (twice as bold)
def bold_stroke(w=0.8, color=DARK):
    return [pe.withStroke(linewidth=w, foreground=color)]

plt.rcParams.update({
    'font.family': font_bold.get_name(),
    'text.color': DARK,
    'axes.labelcolor': DARK,
    'xtick.color': DARK,
    'ytick.color': DARK,
    'figure.facecolor': BG,
    'axes.facecolor': BG,
    'savefig.facecolor': BG,
})

# 3. COMMODITY IMAGE PROCESSING (Large circular badge with white separation ring & brand border)
def make_circle_badge(img_path, size=340):
    img = Image.open(img_path).convert('RGBA')
    img = ImageOps.fit(img, (size, size), Image.Resampling.LANCZOS)
    
    # Sharp circular mask
    mask = Image.new('L', (size, size), 0)
    draw_m = ImageDraw.Draw(mask)
    draw_m.ellipse((0, 0, size, size), fill=255)
    img.putalpha(mask)
    
    # Double ring: crisp white inner gap + bold terracotta border
    border = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw_b = ImageDraw.Draw(border)
    # White inner separator ring (4px)
    draw_b.ellipse((3, 3, size - 4, size - 4), outline=(255, 255, 255, 255), width=5)
    # Terracotta brand outer ring (8px)
    draw_b.ellipse((7, 7, size - 8, size - 8), outline=(168, 68, 61, 255), width=8)
    
    return Image.alpha_composite(img, border)

img_guava = make_circle_badge('07_LANDING/web/public/images/commodities/guava.jpg', 340)
img_biscuit = make_circle_badge('07_LANDING/web/public/images/commodities/biscuit.jpg', 340)
img_chips = make_circle_badge('07_LANDING/web/public/images/commodities/chips.jpg', 340)

# 4. FIGURE SETUP (15 x 11.8 inches for generous spacing and readability)
fig = plt.figure(figsize=(15, 11.8), dpi=300)

# Background container card
card = patches.FancyBboxPatch(
    (0.015, 0.015), 0.970, 0.970,
    boxstyle='round,pad=0.008,rounding_size=0.014',
    transform=fig.transFigure,
    facecolor=BG, edgecolor=BORDER, linewidth=1.8, zorder=-10,
)
fig.patches.append(card)

# 5. HEADER (Heavy Google Sans typography matching slide headers)
fig.text(
    0.075, 0.942, 'Realized Shelf Life',
    fontproperties=font_bold, fontsize=34, color=DARK, ha='left',
    path_effects=bold_stroke(1.2, DARK),
)
fig.text(
    0.075, 0.906, 'PackWise vs. Competitors vs. No Packaging',
    fontproperties=font_bold, fontsize=14.5, color=DARK, ha='left',
    path_effects=bold_stroke(0.6, DARK),
)

fig.text(
    0.925, 0.942, '25–38°C',
    fontproperties=font_bold, fontsize=17, color=GREEN, ha='right',
    path_effects=bold_stroke(0.9, GREEN),
)
fig.text(
    0.925, 0.910, 'AMBIENT INDIAN STORAGE CONDITIONS',
    fontproperties=font_bold, fontsize=9.5, color=DARK, ha='right',
    path_effects=bold_stroke(0.5, DARK),
)

# Header divider
fig.lines.append(plt.Line2D([0.075, 0.925], [0.880, 0.880], transform=fig.transFigure, color=BORDER, linewidth=1.3))

# 6. DATA DEFINITION
categories = [
    ('Fresh Horticulture', 'Guava (cv. Baruipur)', img_guava),
    ('Moisture-Sensitive', 'Biscuits & Cookies', img_biscuit),
    ('Oxidation-Sensitive', 'Potato Chips & Snacks', img_chips),
]

baseline = [2.5, 7, 10]
competitors = [4, 24, 45]
packwise = [8.5, 180, 120]
targets = [9, 180, 120]
competitor_limitations = [
    'Competitor Flaw: Condensation & rot',
    'Competitor Flaw: High moisture transfer',
    'Competitor Flaw: Photo-oxidation & rancidity',
]

# 7. CHART AREA (Upper deck: y=0.595 to y=0.865)
ax = fig.add_axes([0.105, 0.595, 0.790, 0.270])
ax.set_yscale('log')
ax.set_ylim(1, 450)
ax.set_xlim(-0.48, 2.48)
ax.set_yticks([1, 10, 100])
ax.set_yticklabels(['1', '10', '100'], fontproperties=font_bold, fontsize=13)
for tick in ax.yaxis.get_major_ticks():
    tick.label1.set_path_effects(bold_stroke(0.7, DARK))
ax.minorticks_off()

y_label = ax.set_ylabel(
    'SHELF LIFE (DAYS)  ·  LOG SCALE',
    fontproperties=font_bold, fontsize=11.5, labelpad=15, color=DARK,
)
y_label.set_path_effects(bold_stroke(0.8, DARK))

ax.set_xticks([0, 1, 2])
ax.set_xticklabels([])
ax.tick_params(axis='x', length=0)
ax.tick_params(axis='y', length=0, pad=10)

ax.grid(axis='y', which='major', color=GRID, linestyle=(0, (4, 4)), linewidth=1.1)
ax.set_axisbelow(True)

for side in ['top', 'right', 'left']:
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color(BORDER)
ax.spines['bottom'].set_linewidth(1.4)

# 8. GROUPED BARS
x = np.arange(3)
width = 0.17
offsets = [-0.19, 0, 0.19]
series = [
    (baseline, BASELINE, offsets[0]),
    (competitors, COMPETITOR, offsets[1]),
    (packwise, PACKWISE, offsets[2]),
]

for values, color, offset in series:
    bars = ax.bar(x + offset, np.array(values) - 1, bottom=1, width=width, color=color, edgecolor='none', zorder=3)
    for bar, value in zip(bars, values):
        ann = ax.annotate(
            f'{value:g}',
            xy=(bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 6),
            textcoords='offset points',
            ha='center',
            va='bottom',
            fontproperties=font_bold,
            fontsize=13.5,
            color=DARK,
            zorder=5,
        )
        ann.set_path_effects(bold_stroke(0.9, DARK))

# Target line & marker per category
for i, target in enumerate(targets):
    ax.hlines(target, i - 0.38, i + 0.38, color=GREEN, linewidth=1.6, linestyle=(0, (4, 3)), zorder=2)
    ax.scatter(i + 0.38, target, s=46, color=GREEN, edgecolor=BG, linewidth=1.0, zorder=6)
    ann_tgt = ax.annotate(
        f'Target {target}d',
        xy=(i + 0.38, target),
        xytext=(7, 0),
        textcoords='offset points',
        ha='left',
        va='center',
        fontproperties=font_bold,
        fontsize=10.5,
        color=GREEN,
        annotation_clip=False,
    )
    ann_tgt.set_path_effects(bold_stroke(0.7, GREEN))

# Status badges over PackWise bars
for i, value in enumerate(packwise):
    label = 'NEAR TARGET' if i == 0 else 'TARGET MET'
    col = GREEN if i == 0 else PACKWISE
    ann_stat = ax.annotate(
        label,
        xy=(i + offsets[2], value),
        xytext=(0, 24),
        textcoords='offset points',
        ha='center',
        va='bottom',
        fontproperties=font_bold,
        fontsize=9.8,
        color=col,
        annotation_clip=False,
    )
    ann_stat.set_path_effects(bold_stroke(0.6, col))

# 9. BIGGER CIRCULAR COMMODITY PHOTOS (Positioned at y=0.474 with generous clear margins)
pill_positions = [0.245, 0.500, 0.755]
image_y = 0.474

for xpos, (title, sub, img) in zip(pill_positions, categories):
    imagebox = OffsetImage(img, zoom=0.52)
    ab = AnnotationBbox(
        imagebox, (xpos, image_y),
        frameon=False,
        box_alignment=(0.5, 0.5),
        xycoords='figure fraction',
    )
    fig.add_artist(ab)

# 10. CATEGORY TEXT LABELS (Extra Bold Google Sans, ZERO OVERLAP)
for xpos, (title, sub, _) in zip(pill_positions, categories):
    t1 = fig.text(
        xpos, 0.344, title,
        ha='center', va='center',
        fontproperties=font_bold, fontsize=15.0, color=DARK,
    )
    t1.set_path_effects(bold_stroke(1.0, DARK))
    
    t2 = fig.text(
        xpos, 0.318, sub,
        ha='center', va='center',
        fontproperties=font_bold, fontsize=12.0, color=DARK,
    )
    t2.set_path_effects(bold_stroke(0.6, DARK))

# 11. TARGET BADGES (y=0.278)
for xpos, target in zip(pill_positions, targets):
    t_badge = fig.text(
        xpos, 0.278,
        f'TARGET  ·  {target} DAYS',
        ha='center',
        va='center',
        fontproperties=font_bold,
        fontsize=10.5,
        color=GREEN,
        bbox=dict(boxstyle='round,pad=0.55', facecolor=PALE_GREEN, edgecolor='none'),
    )
    t_badge.set_path_effects(bold_stroke(0.7, GREEN))

# 12. COMPETITOR LIMITATION ROW (Deep red, bold, perfectly centered)
for xpos, limitation in zip(pill_positions, competitor_limitations):
    t_lim = fig.text(
        xpos, 0.238, limitation,
        ha='center', va='center',
        fontproperties=font_bold, fontsize=10.5, color=DARK_RED,
    )
    t_lim.set_path_effects(bold_stroke(0.7, DARK_RED))

# 13. LEGEND ROW (y=0.194)
legend_y = 0.194
legend_items = [
    (0.110, BASELINE, 'No Packaging'),
    (0.325, COMPETITOR, 'Competitors (Rule-of-Thumb)'),
    (0.585, PACKWISE, 'PackWise (Engineered Spec)'),
]
for xpos, color, label in legend_items:
    swatch = patches.FancyBboxPatch(
        (xpos, legend_y - 0.007),
        0.018, 0.014,
        boxstyle='round,pad=0.002',
        transform=fig.transFigure,
        facecolor=color,
        edgecolor='none',
    )
    fig.patches.append(swatch)
    t_leg = fig.text(
        xpos + 0.026, legend_y, label,
        ha='left', va='center',
        fontproperties=font_bold, fontsize=11.2, color=DARK,
    )
    t_leg.set_path_effects(bold_stroke(0.7, DARK))

fig.lines.append(plt.Line2D([0.805, 0.835], [legend_y, legend_y], transform=fig.transFigure, color=GREEN, linewidth=1.6, linestyle=(0, (4, 3))))
t_tgt = fig.text(
    0.842, legend_y, 'Commercial Target',
    ha='left', va='center',
    fontproperties=font_bold, fontsize=10.8, color=GREEN,
)
t_tgt.set_path_effects(bold_stroke(0.7, GREEN))

# 14. SOURCES DIVIDER (y=0.160)
fig.lines.append(plt.Line2D([0.075, 0.925], [0.160, 0.160], transform=fig.transFigure, color=BORDER, linewidth=1.2))

# 15. PEER-REVIEWED SOURCES SECTION WITH '*' AT BOTTOM-LEFT CORNER (Google Sans Bold, High-Contrast & Readable)
t_star = fig.text(
    0.075, 0.134, '*',
    fontproperties=font_bold, fontsize=28, color=PACKWISE, ha='left', va='center',
)
t_star.set_path_effects(bold_stroke(1.2, PACKWISE))

t_src_head = fig.text(
    0.090, 0.132, 'Sources & Empirical Validation (Peer-Reviewed Evidence):',
    fontproperties=font_bold, fontsize=12.0, color=DARK, ha='left', va='center',
)
t_src_head.set_path_effects(bold_stroke(0.8, DARK))

source_lines = [
    (
        '* Produce MAP (Guava):',
        'Mangaraj et al. (2014) J. Food Sci. Technol. 51(11):2925–2946. Table 4: 5% O2 / 3% CO2 micro-perforated equilibrium at 25°C.',
    ),
    (
        '* Moisture Barrier (Biscuits):',
        'Gichau et al. (2020) & ASTM E96. LDPE WVTR = 11.67 vs. required 0.51 g/m²/day ceiling (23× barrier deficit).',
    ),
    (
        '* Oxidation Limits (Chips):',
        'AMETEK MOCON TN-PPS-5010 ([O2]max ≤ 10 ppm) & Labuza (2007) critical water activity threshold (aw,c = 0.40).',
    ),
]

y_src = 0.100
for tag, citation in source_lines:
    t_tag = fig.text(
        0.090, y_src, tag,
        fontproperties=font_bold, fontsize=10.5, color=DARK, ha='left', va='center',
    )
    t_tag.set_path_effects(bold_stroke(0.7, DARK))
    
    t_cit = fig.text(
        0.285, y_src, citation,
        fontproperties=font_bold, fontsize=10.2, color=TEXT_DARK, ha='left', va='center',
    )
    t_cit.set_path_effects(bold_stroke(0.5, TEXT_DARK))
    y_src -= 0.030

# 16. EXPORT
fig.savefig(OUTPUT, dpi=300, facecolor=BG)
shutil.copy(OUTPUT, '06_DECK/' + OUTPUT)
print(f'Successfully generated {OUTPUT} with Google Sans Bold & double stroke weight!')
