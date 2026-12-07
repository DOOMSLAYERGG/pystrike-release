"""Свои стилизованные модельки оружия из простых фигур (вид сбоку, холст 140x48)."""

BLACK, DARK, STEEL, LIGHT = (62, 65, 72), (92, 96, 105), (150, 156, 166), (205, 208, 215)
WOOD, TAN, OLIVE, YELLOW = (150, 92, 45), (170, 145, 105), (100, 112, 70), (225, 190, 50)
W, H = 140, 48


def rect(c, x, y, w, h):
    return ("poly", c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def poly(c, *pts):
    return ("poly", c, list(pts))


def circle(c, x, y, r):
    return ("circle", c, (x, y), r)


BG = (28, 31, 40)
LENS = (90, 170, 230)


def slits(x, y, n, step=4, w=2, h=7, c=BLACK):
    """Насечки и вентиляционные прорези."""
    return [rect(c, x + i * step, y, w, h) for i in range(n)]


def guard(x, y):
    """Спусковая скоба и крючок."""
    return [rect(BLACK, x + 10, y, 2, 7), rect(BLACK, x, y + 6, 12, 2), rect(LIGHT, x + 4, y, 2, 4)]


def grip(c, x, y=26, lean=5, w=10, h=15):
    return [poly(c, (x, y), (x + w, y), (x + w - lean, y + h), (x - lean, y + h))]


def curved(c, x, y=27, w=11, bend=14, h=18):
    return [poly(c, (x, y), (x + w, y), (x + w + 4, y + h * .5), (x + w + bend, y + h),
                 (x + bend - 1, y + h + 3), (x + 4, y + h * .55))]


def scope(x, y, length):
    return [rect(BLACK, x + 8, y + 5, 3, 5), rect(BLACK, x + length - 11, y + 5, 3, 5),
            rect(BLACK, x, y, length, 6), rect(DARK, x - 4, y - 1, 7, 8),
            rect(DARK, x + length - 3, y - 2, 9, 10), rect(LENS, x + length + 6, y - 1, 2, 8)]


def handgun(frame, slide, x=46, length=44, tall=9, gc=None, mag=0):
    top = 22 - tall
    s = grip(gc or frame, x + 5, 22, 6, 13, 20) + guard(x + 18, 25)
    s += [rect(frame, x + 3, 21, length - 5, 5), rect(slide, x, top, length, tall),
          rect(BLACK, x + length - 4, top - 3, 3, 3), rect(BLACK, x + 2, top - 3, 5, 3),
          rect(BLACK, x + 22, top + 2, 10, 3)]
    s += slits(x + 3, top + 1, 4, 3, 1, tall - 2)
    s += [poly(BLACK, (x + 3, 29), (x + 12, 29), (x + 8, 39), (x + 1, 39))]
    s += [rect(BLACK, x - 1, 40 + mag, 15, 3)]
    if mag:
        s.append(rect(BLACK, x, 40, 12, mag))
    return s


def shift(shapes, dx, dy):
    return [("poly", c, [(x + dx, y + dy) for x, y in p]) if kind == "poly"
            else ("circle", c, (p[0] + dx, p[1] + dy), r[0])
            for kind, c, p, *r in shapes]


SPECS = {}

SPECS["Glock-18"] = handgun(BLACK, DARK, x=48, length=42)
SPECS["USP-S"] = handgun(DARK, BLACK, x=30, length=44) + [rect(DARK, 74, 13, 36, 9), rect(BLACK, 74, 13, 3, 9),
                                                          rect(BLACK, 106, 13, 2, 9)]
SPECS["P2000"] = handgun(BLACK, STEEL, x=48, length=40, tall=8) + [rect(DARK, 76, 26, 10, 3)]
SPECS["Dual Berettas"] = (shift(handgun(BLACK, STEEL, x=40, length=40, tall=7), -22, -5)
                          + shift(handgun(DARK, LIGHT, x=40, length=40, tall=7), 36, 2))
SPECS["P250"] = handgun(TAN, DARK, x=50, length=36, tall=9)
SPECS["Five-SeveN"] = handgun(OLIVE, DARK, x=45, length=50, tall=8) + [rect(OLIVE, 68, 19, 25, 3)]
SPECS["Tec-9"] = ([rect(BLACK, 34, 13, 40, 14), rect(STEEL, 74, 15, 28, 8), rect(BLACK, 102, 17, 9, 4),
                   rect(BLACK, 40, 9, 4, 4), rect(BLACK, 96, 11, 3, 4)]
                  + slits(77, 17, 6, 4, 2, 4) + grip(DARK, 40, 27, 4, 12, 17) + guard(52, 27)
                  + [rect(BLACK, 65, 27, 9, 19)])
SPECS["R8 Revolver"] = ([poly(WOOD, (42, 18), (54, 18), (52, 30), (46, 44), (33, 42), (40, 28)),
                         rect(STEEL, 50, 14, 26, 14), rect(STEEL, 76, 14, 32, 6), rect(DARK, 76, 20, 28, 3),
                         rect(BLACK, 104, 11, 3, 3), poly(BLACK, (46, 14), (50, 14), (50, 20), (42, 11))]
                        + guard(56, 28) + [rect(LIGHT, 55, 15, 17, 12)] + slits(58, 17, 3, 5, 2, 8, DARK))
SPECS["Desert Eagle"] = (handgun(DARK, LIGHT, x=38, length=62, tall=11, gc=BLACK)
                         + [poly(LIGHT, (62, 11), (100, 11), (100, 20), (70, 20)), rect(STEEL, 66, 12, 30, 2),
                            rect(BLACK, 98, 15, 2, 5)])

SPECS["MAC-10"] = ([rect(DARK, 54, 12, 42, 15), rect(BLACK, 96, 17, 12, 5), rect(BLACK, 62, 8, 6, 4),
                    rect(BLACK, 90, 9, 3, 3), rect(STEEL, 34, 14, 20, 2), rect(STEEL, 34, 14, 3, 18)]
                   + grip(BLACK, 66, 27, 2, 12, 10) + [rect(BLACK, 65, 36, 10, 11)] + guard(77, 27))
SPECS["MP9"] = ([rect(BLACK, 46, 14, 50, 11), rect(TAN, 50, 24, 40, 4), rect(STEEL, 96, 17, 13, 4),
                 rect(BLACK, 24, 16, 22, 3), rect(BLACK, 22, 16, 5, 18), poly(BLACK, (26, 30), (46, 22), (46, 25), (26, 34)),
                 rect(BLACK, 56, 10, 28, 3)]
                + grip(TAN, 54) + guard(64, 28) + grip(TAN, 85, 28, -2, 7, 11) + [rect(BLACK, 54, 40, 7, 8)])
SPECS["PP-Bizon"] = ([rect(DARK, 40, 14, 52, 12), rect(BLACK, 92, 15, 14, 8), rect(STEEL, 106, 17, 20, 4),
                      rect(BLACK, 122, 11, 3, 6), rect(BLACK, 46, 10, 5, 4),
                      rect(BLACK, 16, 16, 24, 3), rect(BLACK, 14, 16, 4, 18), poly(BLACK, (16, 31), (40, 23), (40, 26), (18, 34)),
                      rect(OLIVE, 69, 26, 46, 10), rect(BLACK, 113, 26, 4, 10)]
                     + slits(75, 27, 6, 6, 2, 8, DARK) + grip(BLACK, 47) + guard(57, 27))
SPECS["MP7"] = ([poly(OLIVE, (46, 13), (98, 13), (102, 18), (102, 26), (46, 27)), rect(STEEL, 102, 18, 10, 4),
                 rect(BLACK, 48, 9, 50, 4), rect(STEEL, 28, 17, 18, 2), rect(STEEL, 28, 22, 18, 2),
                 rect(BLACK, 24, 13, 6, 19)]
                + slits(52, 9, 8, 6, 2, 2, BG) + grip(BLACK, 60, 27, 3, 12, 14) + [rect(BLACK, 59, 40, 8, 8)]
                + guard(70, 27) + grip(OLIVE, 90, 26, -1, 7, 12))
SPECS["MP5-SD"] = ([poly(DARK, (12, 17), (38, 16), (38, 25), (12, 34)), rect(BLACK, 10, 17, 4, 17),
                    rect(BLACK, 38, 15, 44, 11), rect(DARK, 82, 13, 44, 12), rect(BLACK, 82, 13, 3, 12),
                    rect(BLACK, 126, 16, 4, 6), rect(BLACK, 44, 10, 7, 5), rect(BLACK, 74, 9, 6, 6),
                    circle(BLACK, 77, 10, 4), circle(BG, 77, 10, 2), rect(BLACK, 52, 12, 30, 3)]
                   + slits(90, 15, 7, 5, 1, 8) + grip(BLACK, 46) + guard(55, 26) + curved(BLACK, 67, 26, 9, 11, 16))
SPECS["UMP-45"] = ([rect(DARK, 40, 13, 58, 14), rect(BLACK, 98, 15, 8, 9), rect(STEEL, 106, 17, 8, 5),
                    rect(BLACK, 46, 9, 50, 4), rect(BLACK, 16, 14, 24, 4), rect(BLACK, 14, 14, 5, 22),
                    poly(BLACK, (16, 33), (40, 23), (40, 27), (20, 36))]
                   + slits(52, 9, 7, 6, 2, 2, BG) + grip(BLACK, 48, 27) + guard(58, 27)
                   + [poly(BLACK, (72, 27), (84, 27), (86, 47), (74, 47))] + slits(88, 24, 2, 5, 3, 3))
SPECS["P90"] = ([poly(DARK, (26, 16), (102, 16), (112, 21), (108, 28), (90, 28), (84, 41), (74, 41),
                      (70, 30), (60, 41), (44, 36), (26, 38)),
                 poly(BG, (66, 27), (78, 27), (76, 35), (70, 28)), poly(BG, (50, 28), (62, 27), (56, 35), (48, 32)),
                 rect((140, 120, 90), 38, 11, 58, 6), rect(BLACK, 72, 7, 12, 4), rect(BLACK, 84, 3, 10, 8),
                 rect(LENS, 92, 4, 2, 6), rect(STEEL, 112, 20, 9, 4), rect(BLACK, 24, 16, 4, 22),
                 rect(LIGHT, 71, 29, 2, 6)] + slits(42, 12, 9, 5, 1, 4))

SPECS["Nova"] = ([poly(DARK, (4, 21), (36, 16), (46, 16), (46, 26), (36, 28), (4, 37)), rect(BLACK, 2, 20, 4, 18),
                  rect(DARK, 46, 15, 36, 12), rect(STEEL, 82, 17, 54, 4), rect(BLACK, 82, 23, 46, 4),
                  rect(BLACK, 132, 14, 2, 3), rect(BLACK, 88, 21, 26, 9)]
                 + slits(91, 22, 5, 5, 2, 7, STEEL) + grip(DARK, 42, 24, 7, 9, 13) + guard(50, 27))
SPECS["XM1014"] = ([rect(BLACK, 10, 17, 30, 4), rect(BLACK, 8, 17, 5, 19), poly(BLACK, (12, 32), (40, 24), (40, 28), (14, 36)),
                    rect(BLACK, 40, 14, 42, 13), rect(DARK, 82, 18, 28, 9), rect(STEEL, 82, 15, 48, 4),
                    rect(STEEL, 110, 22, 18, 4), rect(BLACK, 124, 11, 3, 4), rect(BLACK, 46, 10, 6, 4),
                    rect(LIGHT, 62, 18, 12, 4)] + slits(86, 20, 4, 6, 3, 5) + grip(BLACK, 47, 27) + guard(56, 27))
SPECS["MAG-7"] = ([rect(DARK, 38, 13, 52, 14), rect(BLACK, 90, 15, 20, 11), rect(STEEL, 110, 17, 12, 6),
                   rect(BLACK, 28, 17, 10, 8), rect(BLACK, 40, 9, 4, 4), rect(BLACK, 104, 11, 4, 4)]
                  + slits(93, 17, 4, 4, 2, 7, STEEL) + grip(BLACK, 58, 27, 3, 14, 18) + [rect(DARK, 59, 40, 8, 6)]
                  + guard(70, 27))
SPECS["Sawed-Off"] = ([poly(WOOD, (32, 29), (50, 17), (62, 17), (60, 28), (50, 31), (38, 42), (30, 38)),
                       rect(STEEL, 58, 16, 24, 11), rect(LIGHT, 82, 17, 30, 4), rect(BLACK, 82, 22, 26, 4),
                       rect(WOOD, 86, 21, 18, 8), rect(BLACK, 109, 14, 2, 3)]
                      + slits(89, 22, 4, 4, 1, 6) + guard(60, 27) + slits(62, 19, 2, 8, 4, 4, DARK))
SPECS["M249"] = ([poly(BLACK, (8, 17), (38, 16), (38, 27), (22, 28), (8, 35)), rect(DARK, 6, 16, 4, 20),
                  rect(OLIVE, 38, 14, 48, 13), rect(BLACK, 86, 15, 18, 11), rect(STEEL, 104, 17, 32, 4),
                  rect(BLACK, 134, 15, 5, 8), rect(BLACK, 48, 5, 28, 3), rect(BLACK, 48, 5, 3, 9), rect(BLACK, 73, 5, 3, 9),
                  rect(OLIVE, 62, 28, 24, 18), rect(YELLOW, 66, 28, 3, 7), rect(YELLOW, 71, 28, 3, 5),
                  rect(DARK, 62, 31, 24, 2), poly(STEEL, (112, 21), (115, 21), (106, 45), (103, 45)),
                  poly(STEEL, (116, 21), (119, 21), (128, 45), (125, 45))]
                 + slits(89, 17, 4, 4, 2, 7, STEEL) + grip(BLACK, 44, 27) + guard(53, 27))
SPECS["Negev"] = ([rect(BLACK, 12, 16, 28, 4), rect(BLACK, 10, 15, 5, 21), poly(BLACK, (14, 32), (40, 23), (40, 27), (16, 36)),
                   rect(BLACK, 40, 14, 46, 13), rect(DARK, 86, 14, 22, 12), rect(STEEL, 108, 17, 24, 5),
                   rect(BLACK, 132, 15, 5, 9), rect(BLACK, 54, 7, 24, 3), rect(BLACK, 54, 7, 3, 8), rect(BLACK, 75, 7, 3, 8),
                   circle(OLIVE, 73, 36, 11), circle(DARK, 73, 36, 5), rect(STEEL, 108, 23, 18, 2)]
                  + slits(89, 16, 5, 4, 2, 8) + grip(DARK, 46, 27) + guard(55, 27))

SPECS["Galil AR"] = ([rect(BLACK, 8, 16, 32, 3), rect(BLACK, 6, 16, 4, 19), poly(BLACK, (8, 32), (40, 22), (40, 25), (10, 35)),
                      rect(DARK, 40, 15, 44, 12), rect(BLACK, 84, 17, 24, 10), rect(STEEL, 108, 19, 26, 3),
                      rect(BLACK, 102, 11, 3, 8), rect(BLACK, 132, 18, 6, 5), rect(BLACK, 46, 11, 8, 4)]
                     + slits(87, 20, 4, 5, 2, 5, DARK) + grip(BLACK, 47) + guard(56, 27) + curved(BLACK, 68, 27, 10, 12, 18))
SPECS["FAMAS"] = ([poly(OLIVE, (14, 17), (96, 17), (102, 27), (62, 28), (56, 33), (42, 33), (34, 39), (14, 37)),
                   rect(BLACK, 12, 17, 4, 20), rect(BLACK, 38, 5, 62, 4), rect(BLACK, 42, 5, 4, 12),
                   rect(BLACK, 94, 5, 5, 13), rect(STEEL, 102, 19, 26, 3), rect(BLACK, 126, 18, 7, 5),
                   rect(DARK, 40, 21, 18, 3)]
                  + slits(78, 20, 4, 5, 2, 5) + grip(BLACK, 62, 28, 5, 9, 14) + guard(71, 28)
                  + [poly(BLACK, (34, 32), (46, 32), (48, 46), (37, 46))])
SPECS["AK-47"] = ([poly(WOOD, (6, 20), (40, 17), (40, 26), (8, 37)), rect(BLACK, 5, 20, 3, 17),
                   rect(DARK, 40, 16, 42, 11), rect(WOOD, 82, 20, 24, 7), rect(WOOD, 82, 14, 20, 5),
                   rect(STEEL, 102, 15, 8, 3), rect(STEEL, 106, 20, 28, 3), rect(BLACK, 122, 12, 4, 9),
                   rect(BLACK, 133, 19, 5, 5), rect(BLACK, 68, 12, 10, 4), rect(STEEL, 48, 15, 30, 2)]
                  + grip(WOOD, 46, 27, 6, 9, 14) + guard(55, 27) + curved(BLACK, 66, 27, 11, 15, 17))
SPECS["M4A4"] = ([poly(BLACK, (10, 15), (28, 16), (28, 24), (10, 32)), rect(STEEL, 28, 17, 14, 5),
                  rect(BLACK, 42, 15, 40, 12), rect(DARK, 82, 15, 30, 11), rect(STEEL, 112, 18, 22, 3),
                  rect(BLACK, 133, 17, 5, 5), poly(BLACK, (110, 18), (114, 10), (117, 18)),
                  rect(BLACK, 46, 7, 28, 3), rect(BLACK, 46, 7, 4, 9), rect(BLACK, 70, 7, 4, 9)]
                 + slits(86, 17, 6, 4, 2, 7) + grip(BLACK, 47) + guard(56, 27)
                 + [poly(DARK, (66, 27), (77, 27), (80, 45), (69, 45))])
SPECS["M4A1-S"] = ([poly(DARK, (8, 15), (26, 16), (26, 24), (8, 32)), rect(STEEL, 26, 17, 12, 5),
                    rect(DARK, 38, 15, 38, 12), rect(BLACK, 76, 15, 24, 11), rect(DARK, 100, 14, 38, 10),
                    rect(BLACK, 100, 14, 3, 10), rect(BLACK, 134, 14, 2, 10), rect(BLACK, 40, 11, 58, 4),
                    rect(BLACK, 46, 7, 5, 4), rect(BLACK, 90, 7, 4, 4)]
                   + slits(43, 11, 9, 6, 2, 2, BG) + slits(80, 18, 4, 5, 2, 5, DARK) + grip(BLACK, 43) + guard(52, 27)
                   + [poly(BLACK, (61, 27), (72, 27), (74, 42), (63, 42))])
SPECS["SG 553"] = ([rect(BLACK, 12, 17, 28, 4), rect(BLACK, 10, 16, 5, 20), poly(BLACK, (14, 31), (40, 23), (40, 27), (16, 35)),
                    rect(TAN, 40, 16, 44, 11), rect(BLACK, 84, 16, 24, 11), rect(STEEL, 108, 18, 18, 4),
                    rect(BLACK, 124, 17, 8, 6)]
                   + scope(52, 6, 26) + slits(88, 18, 4, 5, 2, 7, DARK) + grip(TAN, 47) + guard(56, 27)
                   + curved(DARK, 67, 27, 10, 11, 17))
SPECS["AUG"] = ([poly(OLIVE, (12, 18), (60, 15), (96, 17), (98, 27), (58, 28), (50, 34), (40, 34), (30, 40), (12, 40)),
                 rect(BLACK, 10, 18, 4, 22), poly(BG, (50, 28), (57, 28), (52, 33)), rect(DARK, 58, 12, 6, 5),
                 rect(DARK, 74, 12, 6, 5), rect(STEEL, 96, 19, 34, 3), rect(BLACK, 128, 18, 7, 5)]
                + scope(52, 5, 28) + grip(OLIVE, 62, 28, 4, 9, 14) + guard(71, 28)
                + grip(BLACK, 86, 27, -1, 6, 15) + [poly(DARK, (30, 34), (41, 33), (45, 47), (34, 47))])

SPECS["G3SG1"] = ([poly(OLIVE, (4, 19), (30, 18), (42, 17), (42, 27), (26, 29), (4, 38)), rect(BLACK, 2, 19, 4, 20),
                   rect(DARK, 42, 16, 46, 11), rect(OLIVE, 88, 18, 26, 10), rect(STEEL, 114, 20, 20, 3),
                   rect(BLACK, 132, 18, 6, 7)]
                  + scope(48, 7, 34) + slits(92, 20, 4, 5, 2, 6, DARK) + grip(OLIVE, 47) + guard(56, 27)
                  + [rect(BLACK, 69, 27, 12, 14), poly(STEEL, (100, 27), (103, 27), (96, 45), (93, 45)),
                     poly(STEEL, (105, 27), (108, 27), (116, 45), (113, 45))])
SPECS["SCAR-20"] = ([poly(TAN, (6, 15), (34, 15), (42, 17), (42, 25), (30, 27), (22, 37), (6, 37)), rect(BLACK, 4, 15, 4, 22),
                     poly(BG, (20, 22), (32, 21), (26, 29), (20, 31)), rect(TAN, 42, 14, 64, 13),
                     rect(BLACK, 106, 17, 8, 8), rect(STEEL, 114, 19, 18, 4), rect(BLACK, 130, 17, 8, 8),
                     rect(BLACK, 82, 11, 22, 3)]
                    + scope(48, 5, 30) + slits(84, 18, 4, 5, 2, 6, DARK) + grip(BLACK, 47) + guard(56, 27)
                    + [rect(DARK, 67, 27, 13, 15)])

SPECS["Нож"] = ([poly(LIGHT, (66, 19), (102, 19), (118, 22), (106, 28), (66, 30)),
                 poly(STEEL, (66, 25), (108, 25), (106, 28), (66, 30)), rect(STEEL, 62, 15, 5, 19),
                 rect(BLACK, 32, 20, 30, 10), circle(DARK, 33, 25, 5)] + slits(38, 20, 5, 5, 2, 10, DARK))
SPECS["Zeus x27"] = ([rect(YELLOW, 52, 15, 40, 14), rect(BLACK, 52, 15, 40, 3), rect(BLACK, 92, 17, 7, 11),
                      rect(LENS, 99, 19, 5, 2), rect(LENS, 99, 24, 5, 2), rect(BLACK, 60, 21, 18, 3)]
                     + grip(BLACK, 57, 29, 5, 13, 15) + guard(70, 29))


SPECS["AWP"] = [
    poly(OLIVE, (3, 19), (30, 18), (40, 21), (92, 21), (92, 30), (62, 31), (50, 31),
         (46, 40), (37, 40), (36, 33), (24, 32), (3, 39)),
    poly((28, 31, 40), (24, 24), (38, 24), (36, 29), (24, 28)),
    rect(BLACK, 1, 19, 4, 20), rect(OLIVE, 12, 15, 20, 4),
    rect(DARK, 46, 16, 32, 6),
    rect(STEEL, 92, 22, 37, 4), rect(BLACK, 128, 20, 10, 8),
    rect(STEEL, 131, 21, 2, 6),
    rect(BLACK, 63, 31, 11, 7), rect(BLACK, 50, 31, 12, 2),
    poly(LIGHT, (50, 19), (54, 19), (50, 28), (46, 28)), circle(BLACK, 48, 29, 3),
    rect(BLACK, 52, 12, 4, 5), rect(BLACK, 72, 12, 4, 5),
    rect(BLACK, 46, 7, 34, 6), rect(BLACK, 61, 4, 6, 3),
    poly(BLACK, (37, 5), (46, 7), (46, 13), (37, 15)),
    poly(BLACK, (80, 7), (93, 3), (93, 16), (80, 13)), rect((90, 170, 230), 93, 5, 2, 10),
]
SPECS["SSG 08"] = [
    rect(BLACK, 8, 18, 4, 19), rect(TAN, 12, 18, 30, 4), poly(TAN, (12, 32), (38, 26), (40, 29), (12, 36)),
    rect(TAN, 20, 15, 14, 3),
    rect(DARK, 40, 18, 36, 8),
    poly(TAN, (42, 26), (52, 26), (48, 41), (40, 41)),
    rect(TAN, 76, 20, 26, 5), rect(BLACK, 81, 21, 5, 2), rect(BLACK, 91, 21, 5, 2),
    rect(STEEL, 102, 21, 33, 2), rect(BLACK, 134, 20, 4, 4),
    rect(BLACK, 62, 26, 9, 10), rect(BLACK, 52, 29, 10, 2),
    poly(LIGHT, (47, 20), (50, 20), (47, 29), (44, 29)), circle(BLACK, 45, 30, 2),
    rect(BLACK, 51, 14, 3, 5), rect(BLACK, 68, 14, 3, 5),
    rect(BLACK, 44, 11, 34, 4),
    rect(BLACK, 39, 10, 7, 6), rect(BLACK, 76, 9, 10, 8), rect((90, 170, 230), 86, 10, 2, 6),
]


SHORT = {"Нож": 12, "Zeus x27": 12}


def sprite(name, scale=1.0):
    """pygame-поверхность с моделькой или None."""
    import pygame
    if name not in SPECS:
        return None
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    for shape in SPECS[name]:
        if shape[0] == "poly":
            pygame.draw.polygon(s, shape[1], shape[2])
        else:
            pygame.draw.circle(s, shape[1], shape[2], shape[3])
    return pygame.transform.scale(s, (int(W * scale), int(H * scale))) if scale != 1 else s


def draw_in_hand(screen, name, x, y, angle, category):
    """Вид сверху: длина и толщина зависят от класса оружия."""
    import math
    import pygame
    if name not in SPECS:
        return
    xs = [p[0] for s in SPECS[name] if s[0] == "poly" for p in s[2]]
    length = SHORT.get(name) or (14 if category == "Пистолеты" else (max(xs) - min(xs)) * .3)
    color = max((s for s in SPECS[name] if s[0] == "poly"), key=lambda s: len(s[2]) and _area(s[2]))[1]
    width = {"Тяжёлое": 7, "Пистолеты": 4}.get(category, 5)
    dx, dy = math.cos(angle), math.sin(angle)
    sides = (-6, 6) if name == "Dual Berettas" else (0,)
    for off in sides:
        a = (x + dx * 8 - dy * off, y + dy * 8 + dx * off)
        b = (a[0] + dx * length, a[1] + dy * length)
        pygame.draw.line(screen, BLACK, a, b, width + 2)
        pygame.draw.line(screen, color, a, b, max(2, width - 1))


def _area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
