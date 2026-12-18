"""World's Worst Alarm Clock: Wake the Cat.

Procedural cartoon painting with Pillow, drawn at 2x and downscaled to
a smooth 1024x1024 PNG at /output/entry.png. No text anywhere in the
image: a desperate anthropomorphic twin-bell alarm clock rings, shouts
through a megaphone and hammers its own bell, while a fat orange cat
sleeps on its back, utterly unbothered.
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2
W = 1024 * S
rng = random.Random(20261219)

INK = (43, 32, 54)
WALL_T = (38, 42, 92)
WALL_B = (74, 62, 128)
FLOOR = (92, 58, 66)
FLOOR_D = (72, 44, 52)
RED = (224, 62, 62)
RED_D = (168, 36, 44)
RED_L = (248, 108, 96)
CREAM = (255, 244, 214)
GOLD = (250, 196, 64)
GOLD_D = (214, 146, 32)
TEAL = (44, 150, 152)
TEAL_D = (30, 110, 118)
TEAL_L = (92, 188, 186)
ORANGE = (244, 146, 52)
ORANGE_L = (252, 178, 92)
ORANGE_D = (204, 102, 28)
BELLY = (255, 230, 190)
PINK = (248, 150, 160)
WHITE = (255, 252, 246)


def sc(box):
    return [v * S for v in box]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Painter:
    def __init__(self):
        self.img = Image.new("RGB", (W, W), WALL_T)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, box, r, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), r * S, fill=fill,
                                 outline=outline, width=width * S)

    def el(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)

    def poly(self, seq, fill, outline=None, width=1):
        self.d.polygon(pts(seq), fill=fill, outline=outline, width=width * S)

    def line(self, seq, fill, width=3, joint="curve"):
        self.d.line(pts(seq), fill=fill, width=width * S, joint=joint)

    def arc(self, box, a0, a1, fill, width=3):
        self.d.arc(sc(box), a0, a1, fill=fill, width=width * S)

    def curve(self, p0, p1, p2, fill, width=3, steps=40):
        seq = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            seq.append((x, y))
        self.line(seq, fill, width)

    def blob(self, cx, cy, rx, ry, angle, fill, outline=None, width=1):
        """Rotated ellipse via a small overlay layer."""
        pad = int(max(rx, ry)) + 8
        layer = Image.new("RGBA", (pad * 2 * S, pad * 2 * S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([(pad - rx) * S, (pad - ry) * S,
                    (pad + rx) * S, (pad + ry) * S],
                   fill=fill, outline=outline, width=width * S)
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
        self.img.paste(layer, (int((cx - pad) * S), int((cy - pad) * S)),
                       layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def star(self, cx, cy, r, fill):
        seq = []
        for i in range(8):
            a = math.pi / 4 * i - math.pi / 2
            rad = r if i % 2 == 0 else r * 0.38
            seq.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
        self.poly(seq, fill)

    def sweat(self, cx, cy, r, angle=0):
        # teardrop: circle + triangle tip, rotated by hand via points
        a = math.radians(angle)
        tip = (cx + math.sin(a) * r * 1.9, cy - math.cos(a) * r * 1.9)
        perp = (math.cos(a), math.sin(a))
        self.poly([tip,
                   (cx - perp[0] * r * 0.72, cy - perp[1] * r * 0.72),
                   (cx + perp[0] * r * 0.72, cy + perp[1] * r * 0.72)],
                  (140, 214, 248))
        self.el([cx - r, cy - r, cx + r, cy + r], (140, 214, 248))
        self.el([cx - r * 0.45, cy - r * 0.5, cx - r * 0.05, cy - r * 0.05],
                (220, 244, 255))

    def sound_arc(self, cx, cy, r, a0, a1, fill=GOLD, width=9):
        self.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill, width)


def paint():
    p = Painter()
    d = p.d

    # ---------- night room ----------
    for i in range(80):
        t = i / 79
        col = tuple(int(WALL_T[j] + (WALL_B[j] - WALL_T[j]) * t)
                    for j in range(3))
        d.rectangle([0, i * 10 * S, W, (i + 1) * 10 * S], fill=col)
    p.rr([-10, 788, 1034, 1034], 4, FLOOR)
    for x in range(-60, 1120, 150):
        p.line([(x, 794), (x - 70, 1024)], FLOOR_D, 4)
    p.line([(0, 788), (1024, 788)], (56, 36, 52), 6)
    # scattered wall stars + dots
    for _ in range(46):
        x, y = rng.uniform(24, 1000), rng.uniform(24, 560)
        if 660 < x < 990 and y < 360:
            continue
        r = rng.uniform(3, 8)
        p.star(x, y, r, (255, 232, 160, rng.randint(90, 200)))
    # window with crescent moon, top right
    p.rr([688, 52, 972, 344], 26, (24, 28, 70), (120, 92, 70), 12)
    p.line([(830, 58), (830, 338)], (120, 92, 70), 10)
    p.line([(694, 198), (966, 198)], (120, 92, 70), 10)
    for _ in range(26):
        x, y = rng.uniform(706, 954), rng.uniform(70, 326)
        p.star(x, y, rng.uniform(3, 7), (255, 240, 190, 220))
    p.el([872, 84, 950, 162], (252, 222, 128))          # moon
    p.el([896, 74, 962, 152], (24, 28, 70))             # crescent bite
    p.rr([672, 336, 988, 362], 10, (140, 108, 80))      # sill

    # ---------- bed ----------
    p.el([60, 836, 990, 916], (0, 0, 0, 70))            # shadow
    p.rr([862, 372, 976, 812], 34, (122, 78, 58))       # headboard
    p.rr([884, 396, 954, 788], 24, (142, 94, 68))
    p.rr([52, 560, 128, 812], 30, (122, 78, 58))        # footboard
    p.rr([70, 584, 112, 788], 20, (142, 94, 68))
    p.rr([96, 668, 940, 812], 36, (246, 238, 222))      # mattress
    p.rr([96, 668, 940, 716], 36, WHITE)
    # rumpled teal blanket across the lower bed
    p.poly([(96, 742), (300, 712), (520, 748), (760, 714), (940, 744),
            (940, 812), (96, 812)], TEAL)
    p.poly([(96, 742), (300, 712), (520, 748), (760, 714), (940, 744),
            (940, 772), (760, 744), (520, 776), (300, 742), (96, 770)],
           TEAL_L)
    for x in range(170, 920, 96):                       # blanket stripes
        p.curve((x, 756), (x + 26, 786), (x + 8, 812), TEAL_D, 6)
    # pillow under the cat's head
    p.blob(788, 596, 158, 74, -6, WHITE, (214, 204, 188), 4)
    p.blob(788, 584, 140, 60, -6, (255, 255, 252))

    # ---------- the cat: dead asleep on its back ----------
    # tail draped over the front edge of the bed, limp
    p.curve((560, 760), (520, 880), (596, 946), ORANGE_D, 52)
    p.curve((560, 760), (520, 880), (596, 946), ORANGE, 40)
    for tx, ty in [(532, 836), (540, 884), (566, 922)]:
        p.line([(tx - 20, ty - 8), (tx + 20, ty + 10)], ORANGE_D, 10)
    p.el([566, 916, 634, 972], ORANGE_L)                # tail tip
    # sprawled body, big round belly up
    p.blob(612, 642, 238, 150, 8, ORANGE)
    p.blob(612, 628, 226, 138, 8, ORANGE_L)
    p.blob(600, 646, 158, 104, 8, BELLY)                # belly
    for i, (sx, sy) in enumerate([(560, 528), (650, 524),
                                  (724, 556)]):         # back stripes
        p.curve((sx, sy), (sx + 10, sy + 34), (sx - 4, sy + 62),
                ORANGE_D, 13)
    # hind paws flopped open at the bottom of the belly
    for px, ang in [(452, 34), (726, -30)]:
        p.blob(px, 742, 66, 40, ang, ORANGE)
        p.blob(px, 748, 44, 27, ang, PINK)              # paw pad
        for dx in (-30, 0, 30):
            p.el([px + dx - 11, 716, px + dx + 11, 738], PINK)
    # front paws curled limp on top of the belly, dead-to-the-world style
    p.curve((496, 556), (532, 606), (576, 620), ORANGE_D, 56)
    p.curve((496, 556), (532, 606), (576, 620), ORANGE, 44)
    p.el([532, 576, 630, 662], ORANGE, ORANGE_D, 4)
    p.el([556, 604, 606, 646], PINK)                    # paw pad
    for dx in (-26, 0, 26):
        p.el([581 + dx - 10, 584, 581 + dx + 10, 606], PINK)
    p.curve((728, 552), (694, 604), (652, 618), ORANGE_D, 56)
    p.curve((728, 552), (694, 604), (652, 618), ORANGE, 44)
    p.el([604, 574, 702, 660], ORANGE, ORANGE_D, 4)
    p.el([628, 602, 678, 644], PINK)
    for dx in (-26, 0, 26):
        p.el([653 + dx - 10, 582, 653 + dx + 10, 604], PINK)

    # head sunk into the pillow, serene
    p.poly([(676, 452), (664, 352), (748, 404)], ORANGE)   # left ear
    p.poly([(690, 438), (686, 382), (730, 412)], PINK)
    p.poly([(866, 446), (900, 348), (806, 398)], ORANGE)   # right ear
    p.poly([(858, 432), (876, 380), (826, 408)], PINK)
    p.el([652, 392, 902, 634], ORANGE)
    p.el([668, 404, 886, 618], ORANGE_L)
    p.arc([660, 452, 894, 640], 24, 156, ORANGE_D, 7)   # chin shadow line
    for sx, sy in [(676, 520), (868, 520)]:             # cheek stripes
        p.curve((sx, sy), (sx + (26 if sx < 777 else -26), sy + 8),
                (sx + (44 if sx < 777 else -44), sy + 4), ORANGE_D, 9)
    for sx in (726, 778, 830):                          # forehead stripes
        p.curve((sx, 410), (sx + 4, 440), (sx - 2, 464), ORANGE_D, 11)
    p.el([700, 520, 854, 622], BELLY)                   # muzzle
    # closed, blissful eyes
    p.arc([688, 478, 754, 528], 15, 165, INK, 8)
    p.arc([800, 478, 866, 528], 15, 165, INK, 8)
    # pink earplug in the visible ear: the final insult
    p.el([838, 396, 878, 436], (250, 96, 140), INK, 4)
    p.el([849, 407, 866, 424], (255, 170, 196))
    # nose, open snoring mouth, drool bubble
    p.poly([(760, 528), (796, 528), (778, 552)], (236, 96, 120))
    p.el([744, 556, 812, 616], (122, 44, 56))           # open mouth
    p.el([758, 584, 798, 616], PINK)                    # tongue
    p.el([800, 540, 872, 612], (196, 232, 252, 150),
         (140, 200, 240, 220), 4)                       # snore bubble
    p.el([820, 556, 848, 580], (255, 255, 255, 190))
    p.curve((812, 606), (826, 648), (818, 684),
            (140, 200, 240), 7)                         # drool strand
    p.el([806, 680, 832, 714], (140, 200, 240))
    # whiskers, perfectly relaxed
    for wy, dy in [(540, -16), (560, 0), (580, 16)]:
        p.curve((706, wy), (656, wy + dy), (622, wy + dy * 2),
                (255, 255, 255), 5)
        p.curve((850, wy), (904, wy + dy), (946, wy + dy * 2),
                (255, 255, 255), 5)
    # sleep bubbles drifting up (no letters, just bubbles)
    for bx, by, br in [(922, 412, 16), (942, 348, 24), (950, 272, 32)]:
        p.el([bx - br, by - br, bx + br, by + br], (196, 232, 252, 110),
             (160, 214, 248, 200), 4)
        p.el([bx - br * 0.5, by - br * 0.55, bx - br * 0.1, by - br * 0.15],
             (255, 255, 255, 200))

    # ---------- the alarm clock: giving it everything ----------
    cx, cy, cr = 292, 470, 168
    p.el([cx - 150, 726, cx + 170, 778], (0, 0, 0, 60))  # mattress shadow
    # braced legs, feet sliding on the mattress
    p.curve((cx - 70, cy + 140), (cx - 110, 668), (cx - 136, 714), INK, 30)
    p.curve((cx + 74, cy + 140), (cx + 96, 666), (cx + 104, 720), INK, 30)
    p.blob(cx - 142, 724, 52, 22, 8, RED_D)             # shoes
    p.blob(cx + 108, 732, 52, 22, -8, RED_D)
    for i in range(3):                                  # skid marks
        p.line([(cx - 232 + i * 8, 750 + i * 12),
                (cx - 182 + i * 8, 750 + i * 12)], (190, 170, 150), 5)
    # left arm raised high, malleting its own bell
    p.curve((cx - 140, cy + 30), (cx - 232, cy - 64), (cx - 214, cy - 208),
            INK, 30)
    # big wooden mallet in the raised fist, about to bonk the bell
    p.line([(cx - 218, cy - 196), (cx - 148, cy - 318)], (150, 96, 52), 24)
    p.blob(cx - 128, cy - 342, 58, 46, 40, (196, 138, 82), INK, 5)
    p.blob(cx - 128, cy - 342, 58, 20, 40, (168, 108, 60))
    p.blob(cx - 150, cy - 362, 30, 16, 40, (228, 178, 120))
    p.el([cx - 236, cy - 246, cx - 172, cy - 182], WHITE, INK, 5)  # glove
    for dx in (-16, 4):
        p.arc([cx - 220 + dx, cy - 240, cx - 188 + dx, cy - 208],
              200, 340, INK, 4)
    # right arm thrusting the megaphone at the cat
    p.curve((cx + 142, cy + 46), (cx + 216, cy + 26), (cx + 252, cy - 34),
            INK, 30)
    # bells, shaking violently
    for bx, tilt in [(cx - 118, -24), (cx + 118, 24)]:
        p.line([(cx + (bx - cx) * 0.55, cy - cr + 26), (bx, cy - cr - 34)],
               GOLD_D, 16)
        p.blob(bx, cy - cr - 52, 68, 60, tilt, GOLD, GOLD_D, 5)
        p.blob(bx, cy - cr - 30, 62, 34, tilt, GOLD_D)  # bell underside
        p.blob(bx, cy - cr - 58, 64, 52, tilt, GOLD)
        p.blob(bx - 20, cy - cr - 82, 34, 22, tilt, (255, 232, 150))
        p.arc([bx - 58, cy - cr - 88, bx + 58, cy - cr - 8],
              24, 156, GOLD_D, 6)                       # bell rim
        for r in (92, 122):                             # shake arcs
            side = -1 if bx < cx else 1
            a0 = 140 if side < 0 else -40
            p.arc([bx - r, cy - cr - 52 - r, bx + r, cy - cr - 52 + r],
                  a0, a0 + 80, GOLD, 8)
    # the little hammer between the bells, mid-swing blur
    p.line([(cx, cy - cr + 8), (cx - 44, cy - cr - 78)], GOLD_D, 14)
    p.el([cx - 66, cy - cr - 104, cx - 22, cy - cr - 60], GOLD, GOLD_D, 4)
    p.line([(cx, cy - cr + 8), (cx + 40, cy - cr - 72)], (250, 196, 64, 120), 12)
    p.el([cx + 20, cy - cr - 96, cx + 60, cy - cr - 58],
         (250, 196, 64, 120))
    # body: red rim, cream face, tick dots only (never numerals)
    p.el([cx - cr, cy - cr, cx + cr, cy + cr], RED_D)
    p.el([cx - cr + 10, cy - cr + 10, cx + cr - 10, cy + cr - 10], RED)
    p.el([cx - cr + 34, cy - cr + 34, cx + cr - 34, cy + cr - 34], CREAM)
    for i in range(12):
        a = math.tau * i / 12
        r1 = cr - 62 if i % 3 == 0 else cr - 54
        x0, y0 = cx + math.cos(a) * r1, cy + math.sin(a) * r1
        x1, y1 = cx + math.cos(a) * (cr - 44), cy + math.sin(a) * (cr - 44)
        p.line([(x0, y0), (x1, y1)], INK, 9 if i % 3 == 0 else 5)
    # hands: both pointing up, shaking with effort
    p.line([(cx, cy), (cx - 4, cy - 78)], INK, 14)
    p.line([(cx, cy), (cx + 58, cy - 50)], INK, 11)
    p.line([(cx, cy), (cx - 30, cy + 78)], RED, 6)     # second hand
    # strained face over the dial: squeezed eyes, puffed cheeks
    p.curve((cx - 96, cy - 66), (cx - 66, cy - 44), (cx - 36, cy - 66),
            INK, 10)                                    # squeezed shut
    p.curve((cx + 36, cy - 66), (cx + 66, cy - 44), (cx + 96, cy - 66),
            INK, 10)
    p.curve((cx - 100, cy - 96), (cx - 64, cy - 84), (cx - 34, cy - 98),
            RED_D, 11)                                  # furious brows
    p.curve((cx + 34, cy - 98), (cx + 64, cy - 84), (cx + 100, cy - 96),
            RED_D, 11)
    p.el([cx - 128, cy + 6, cx - 66, cy + 58], (248, 150, 130, 170))
    p.el([cx + 66, cy + 6, cx + 128, cy + 58], (248, 150, 130, 170))
    # wide-open shouting mouth
    p.el([cx - 46, cy + 34, cx + 46, cy + 118], (122, 44, 56), INK, 5)
    p.el([cx - 30, cy + 80, cx + 30, cy + 116], PINK)
    p.rr([cx - 40, cy + 38, cx + 40, cy + 58], 8, WHITE)  # teeth
    p.el([cx - 12, cy - 12, cx + 12, cy + 12], GOLD, GOLD_D, 4)  # nose pin
    # popped vein + flying sweat
    p.curve((cx - 128, cy - 118), (cx - 104, cy - 132), (cx - 112, cy - 104),
            (90, 120, 220), 7)
    p.curve((cx - 112, cy - 104), (cx - 92, cy - 116), (cx - 96, cy - 92),
            (90, 120, 220), 7)
    for sx, sy, sr, ang in [(96, 300, 20, -38), (140, 212, 16, -20),
                            (470, 238, 18, 30), (512, 330, 14, 48),
                            (74, 452, 15, -55), (428, 150, 13, 14)]:
        p.sweat(sx, sy, sr, ang)
    # a loose screw and spring flying off from the effort
    spring = []
    for i in range(25):
        t = i / 24
        spring.append((cx + 196 + math.sin(t * math.tau * 3) * 13,
                       cy - cr - 96 - t * 58))
    p.line(spring, (190, 198, 218), 6)
    p.el([cx + 178, cy - cr - 176, cx + 214, cy - cr - 140],
         (168, 178, 198), INK, 4)
    p.line([(cx + 186, cy - cr - 158), (cx + 206, cy - cr - 158)], INK, 5)
    # megaphone in the right fist, aimed at the cat's ear
    mx, my = cx + 258, cy - 40
    p.poly([(mx - 26, my - 26), (mx + 128, my - 104), (mx + 128, my + 84),
            (mx - 26, my + 26)], (250, 150, 48), INK, 5)   # cone
    p.poly([(mx - 26, my - 26), (mx + 128, my - 104), (mx + 128, my - 58),
            (mx - 26, my - 2)], (252, 190, 92))
    p.blob(mx + 132, my - 10, 26, 96, 0, (224, 96, 40), INK, 5)  # rim
    p.blob(mx + 132, my - 10, 15, 76, 0, (150, 52, 30))
    p.rr([mx - 58, my - 24, mx - 18, my + 24], 12, RED, INK, 5)
    p.el([mx - 84, my - 34, mx - 22, my + 28], WHITE, INK, 5)   # fist
    # sound blasts from megaphone and bells toward the cat
    for r in (52, 92, 132):
        p.sound_arc(mx + 150, my - 10, r, -52, 52, GOLD, 11)
    for r in (60, 104):
        p.sound_arc(cx + 190, cy - cr - 40, r, -58, 30, (252, 170, 80), 9)
    # impact starbursts where the noise hits... and does nothing
    for sx, sy, sr in [(636, 356, 30), (664, 470, 24), (612, 268, 22)]:
        p.star(sx, sy, sr, GOLD)
        p.star(sx, sy, sr * 0.55, (255, 240, 180))

    return p.img.resize((1024, 1024), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img = paint()
    path = os.path.join(out, "entry.png")
    img.save(path, optimize=True)
    if os.path.getsize(path) > 1_048_576:
        img.quantize(colors=256, method=Image.MEDIANCUT).save(
            path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
