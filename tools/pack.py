"""Work folder (v24, ab, sb, v24skirt .pkl) -> data/model.json + data/model.bin.gz

usage: python pack.py <work folder> <data folder>

Every part gets a rule that says how it follows the frame. Model axes: x = depth (355 = front), y = height, z = width (left = +).
rule = {"x"|"y"|"z": one share, [share at the low end, share at the high end, low, high] or [[place, share], ...], "b": 1 | 2}
A share multiplies the growth of the frame in that axis: -0.5 / 0.5 sit at the two sides, 0 stays in the middle, for y 0 = floor, 1 = top.
Two different shares stretch the part between low and high. b: follows the lower edge of a 2040 base (1 whole part, 2 its low end).
"""
import collections, gzip, json, os, pickle, re, sys
import fast_simplification as fs
import numpy as np

WORK, OUT = sys.argv[1:3]
load = lambda n: pickle.load(open(os.path.join(WORK, n), "rb"))
A = lambda rows: np.array(rows, float)
V24 = A([[0, -1, 0, 317], [0, 0, 1, 38.1], [-1, 0, 0, 357], [0, 0, 0, 1]])
# toolheads: screw pattern of the X carriage and the nozzle of the Stealthburner in the 2.4 assembly
AB = A([[1, 0, 0, 186.1], [0, 0, 1, 36.11], [0, -1, 0, 230], [0, 0, 0, 1]])
SB = A([[0, -1, 0, 186.1], [0, 0, 1, 65.11], [-1, 0, 0, 230], [0, 0, 0, 1]])
PAINT = ("primary", "accent", "black")
W2 = [-0.5, 0.5]
# options that exist twice in the assembly, and parts that are drawn from other sources
SKIP = re.compile(r"X Carriage/(Stealthburner|CW2|SB TOOLHEAD|ADXL|Omron)|2 Hole$|Hall Effect Endstop|Idler Gates|Tensioner 6mm|Skirt [AB]( \(1\))?/\d|Rear/Center|Front_Skirt_Logo|IEC-GS"
                  r"|Controllers \(1\)/(?!Octopus)|Guide Tube|Foam Tape|Heat ?[Ss]et|Threaded|[Tt]-?[Nn]ut|Square Washer|VHB")
BELT = re.compile(r"^Gantry/[AB] Belt$|Belt Loop|Z Belts/")
CHAIN = re.compile(r"Chain X|Y Cable Chain|IGUS Z Chain")

TR = {
    "LCD Case Front": "Ekran kutusu, ön",
    "Mini12864 Screen": "Ekran",
    "Jog": "Ekran düğmesi",
    "Spool Holder": "Makara tutucu",
    "NEMA17 Short": "Ekstrüder motoru",
    "NEMA17 Midsize": "Ekstrüder motoru",
    "Extruder Body": "Ekstrüder gövdesi",
    "Extruder Motor Plate": "Ekstrüder motor plakası",
    "Hotend Fan Mount": "Hotend fan yuvası",
    "Blower Housing Rear": "Üfleyici gövdesi, arka",
    "Blower Housing Front": "Üfleyici gövdesi, ön",
    "E3D V6 Body Front": "V6 gövdesi, ön",
    "E3D V6 Body Rear": "V6 gövdesi, arka",
    "Connector Cover": "Konnektör kapağı",
    "Latch": "Mandal",
    "Latch Shuttle": "Mandal sürgüsü",
    "Shuttle": "Mandal sürgüsü",
    "Guidler": "Baskı kolu",
    "Guilder A": "Baskı kolu A",
    "Guilder B": "Baskı kolu B",
    "Stealthburner Body": "Stealthburner gövdesi",
    "PCB Spacer": "Kart ara parçası",
    "4010 Axial Fan": "40 mm fan",
    "turbine": "Üfleyici çarkı",
    "bottom": "Üfleyici fan",
    "Cable Cover": "Kablo kapağı",
    "LDO-36STH20": "Ekstrüder motoru",
    "LED Diffuser Mask": "LED maskesi",
    "rgbw led pcb": "LED kartı",
    "MR825 Ballbearing 5x8x2": "Rulman",
    "Toolhead Revo Voron Front": "Revo gövdesi, ön",
    "Toolhead Revo Voron Rear": "Revo gövdesi, arka",
    "V7 wo fanV7 Fitment CAD wo fan 1.3": "Hotend soğutucu",
    "M3 Thumb Screw": "Baskı vidası",
    "40x40x10 DC Fan": "40 mm fan",
    "4020 Blower Fan": "Üfleyici fan",
    "8008:5430": "Elektrik anahtarı",
    "c-3-1609115-3-a": "Elektrik girişi",
    "A Belt": "A kayışı",
    "B Belt": "B kayışı",
    "BTT Knob Light Shield": "Ekran düğmesi ışık halkası",
    "Chain Anchor 3 Hole V2 Trident": "Zincir bağlantısı",
    "X Chain Anchor - 3hole": "Zincir bağlantısı",
    "Deck Panel": "Ara taban paneli",
    "Door Handle A": "Kapı kolu A",
    "Door Handle B": "Kapı kolu B",
    "Exhaust Grill": "Egzoz ızgarası",
    "Kill Button": "Ekran durdurma düğmesi",
    "LCD Case Hinge": "Ekran menteşesi",
    "LCD Case Rear": "Ekran kutusu, arka",
    "mini12864 case front insert": "Ekran çerçevesi",
    "Mini12864 Assembly": "Ekran",
    "LRS PSU Bracket": "Güç kaynağı braketi",
    "RS-25 PSU Bracket": "5 V güç kaynağı braketi",
    "PSU Stabilizer": "Güç kaynağı desteği",
    "MGN9H - Carriage end": "Ray arabası ucu",
    "Magnet Sheet": "Mıknatıs",
    "Octopus Bracket": "Anakart braketi",
    "Panel": "Alt panel",
    "Rear Panel": "Arka panel",
    "Raspberry Bracket": "Raspberry Pi braketi",
    "bottom panel clip": "Alt panel klipsi",
    "bottom panel hinge": "Alt panel menteşesi",
    "SOLID": "Konnektör",
    "0": "Kablo zinciri",
    "6020 Housing": "60 mm fan",
    "6020 Impeller": "60 mm fan pervanesi",
    "60mm exhaust fan grill": "Egzoz fan ızgarası",
    "8008:5938": "Elektrik anahtarı düğmesi",
    "A Drive Frame Lower": "A motor yuvası, alt",
    "A Drive Frame Upper": "A motor yuvası, üst",
    "B Drive Frame Lower": "B motor yuvası, alt",
    "B Drive Frame Upper": "B motor yuvası, üst",
    "BSP Bowden Connector": "Boru konnektörü",
    "Base Plate": "Z sürücü taban plakası",
    "Belt Guard": "Kayış koruyucu",
    "Belt Tensioner": "Z kayış gergisi",
    "Bowden Tube Holder": "Boru tutucu",
    "Chain Retainer Bracket": "Zincir tutucu",
    "chain retainer bracket": "Zincir tutucu",
    "D2F Endstop Pod": "XY anahtar yuvası",
    "D2F L": "Mikro anahtar",
    "DIN Clips": "DIN ray klipsi",
    "Door Latch": "Kapı mandalı",
    "Exhaust Housing": "Egzoz gövdesi",
    "Exhaust Mount": "Egzoz bağlantısı",
    "Filter Element": "Egzoz filtresi",
    "Filtered Inlet Skirt": "Etek arka, elektrik girişi",
    "Front Idler A Bottom": "Ön avara A, alt",
    "Front Idler A Top": "Ön avara A, üst",
    "Front Idler B Bottom": "Ön avara B, alt",
    "Front Idler B Top": "Ön avara B, üst",
    "GT2 188mm Belt Loop": "Z sürücü kayışı",
    "KW10 Microswitch": "Mikro anahtar",
    "Keystone Blank": "Keystone kapağı",
    "Keystone Skirt": "Etek arka, keystone",
    "MGN9H": "Ray arabası ucu",
    "MGN9H - Carriage": "Ray arabası ucu",
    "Mech Z Endstop Assembly": "Z anahtarı yuvası",
    "Middle Fan Support": "Fan taşıyıcı",
    "NEMA17 Black": "AB motoru",
    "NEMA17 Stepper": "Z motoru",
    "Omron D2F F": "Mikro anahtar",
    "PCB DIN Clip": "DIN ray klipsi",
    "Panasonic GX-H15A": "Prob",
    "Part38": "Prob braketi",
    "Rear Cover": "Egzoz kapağı",
    "Rubber Foot": "Lastik ayak",
    "Tensioner A": "A kayış gergisi",
    "Tensioner B": "B kayış gergisi",
    "WAGO 221-415 mount-3x5": "Klemens yuvası",
    "XY Cable Chain Bridge - 3 Hole": "Kablo köprüsü",
    "XY Joint - Left": "XY bağlantısı, sol",
    "XY Joint - Right": "XY bağlantısı, sağ",
    "Z Bearing Block Bottom": "Z bağlantısı, alt",
    "Z Bearing Block Top": "Z bağlantısı, üst",
    "Z Bearing Block Top HallEffect": "Z bağlantısı, üst",
    "Z Belt": "Z kayışı",
    "Z Belt Clamp Lower": "Z kayış kıskacı, alt",
    "Z Belt Clamp Upper": "Z kayış kıskacı, üst",
    "Z Belt Cover A": "Z kayış kapağı A",
    "Z Belt Cover B": "Z kayış kapağı B",
    "Z Belt Drive A": "Z sürücü gövdesi A",
    "Z Belt Drive B": "Z sürücü gövdesi B",
    "Z Chain Guide": "Z zinciri bağlantısı",
    "Z Chain Lower Mount": "Z zinciri yuvası",
    "Z Idler A": "Z avara yuvası A",
    "Z Idler B": "Z avara yuvası B",
    "Z Motor Mount": "Z motor yuvası",
    "Z Tensioner 9mm": "Z avara gergisi",
    "bottom panel clip x4": "Alt panel klipsi",
    "bottom panel hinge x2": "Alt panel menteşesi",
    "corner clip 4mm": "Panel köşe klipsi",
    "corner clip 6mm": "Panel köşe klipsi",
    "corner panel clip 4mm": "Panel köşe klipsi",
    "door hinge": "Kapı menteşesi",
    "door hinge x6": "Kapı menteşesi",
    "midspan clip 4mm": "Panel ara klipsi",
    "midspan clip 6mm": "Panel ara klipsi",
    "midspan panel clip 4mm": "Panel ara klipsi",
    "x carriage frame left": "X arabası, sol",
    "x carriage frame right": "X arabası, sağ",
}

TR_SRC = {"sb": {"Motor Plate": "Ekstrüder motor plakası", "Main Body": "Ekstrüder gövdesi"}}


def group(src, p):
    """mesh group of a part, None = left out"""
    if src == "v24":
        if SKIP.search(p): return None
        if "Mini12864" in p: return "lcd"
        if c := re.search(r"Bottom_panel_clip \(([23])\)", p): return "clipl" if c[1] == "3" else "clipr"  # the display can take their place
        if p.startswith("Skirt") or "Bottom Panel" in p: return "skirt"
        return "enc" if re.search(r"Rear Panel|Transparent Panels|Door Latch", p) else "base"
    if src == "ab":
        if p.startswith("Bowden"): return None
        if p.startswith("Chain Anchors"): return "abch" if re.search(r"V2\.4.*3hole", p) else None
        return "abcw" if re.search(r"^(Clockwork|Connector)", p) else "ab"
    if src == "sb": return "sbcw" if p.startswith("CW2") else "revo" if re.search(r"P6 Assembly|M3x8|PTFE", p) else "sb"


def material(src, p, c):
    r = tuple(round(x * 255) for x in c) if c else (160,) * 3
    if re.search(r"Threaded Insert|Heatset|Needle_Bear|Needlebear", p): return None
    if src == "v24":
        if p.endswith("/SOLID") and re.search(r"(Side Panel|Top Panel|Front Door)[^/]*/SOLID", p): return "glass"
        if re.search(r"SHCS|BHCS|FHCS|[Ss]crew", p): return "screw"
        if re.search(r"HFSB[^/]*/SOLID", p): return "profile"
        if "90deg" in p: return "alu"
        if BELT.search(p) or re.search(r"6020|3-1609115|D2F_[FL]|KW10|CONN|GX-H15A|Filter Element|BSP|Rubber|NEMA.*Black", p): return "black"
        if "Raspberry Pi" in p or r in ((15, 102, 15), (68, 150, 72)): return "pcb"
        if "Flex Sheet" in p: return "pei"
        if "MGN" in p: return "red" if r[0] == 220 else "black" if r == (50, 150, 90) or max(r) < 100 else "steel"
        if "[a]" in p.split("/")[-1] or r[0] > 190 and r[1] < 60 and r[2] < 45 and "Switch" not in p: return "accent"
        if max(r) < 100: return "black" if r[0] < 45 and not re.search("LCD Case|Door Handle", p) or CHAIN.search(p) else "primary"
    if src == "ab":
        if re.search(r"^Toolheads/(E3D Revo|Mosquito|Dragon|Rapido)|Connector Covers/V1.8", p): return None
        if re.search(r"SOLID|Body (Front|Rear)|Bowden Adapter (Front \(1\)$|Rear)|TL Collet|Blower Housing|Latch|Connector Covers/V2|Fan Mount", p) and not re.search(r"SHCS|DC Fan", p):
            return "accent" if r[0] > 190 else "primary"
    if src == "sb":
        if re.search(r"^(ADXL|X_Carriage)|Anchor_2|Switchwire|Cable_Cover_For_PCB", p): return None
        if re.search(r"_Printed/|Toolhead Revo Voron", p): return "accent" if r[0] > 190 else "primary"
        if "LED" in p: return "white" if r[0] > 200 else "black"
        if "Heatsink" in p: return "red"
    if re.search(r"SHCS|BHCS|FHCS|4762|Self ?[Tt]apping|DIN 913|Locknut", p): return "screw"
    if re.search(r"[Ss]haft|F695|MR8|Leadscrew$", p) and r[0] > 120: return "chrome"
    if re.search(r"PTFE|PFTE|Bowden Tube|Filament/", p): return "white"
    if r[0] > 180 and r[2] < 140 and r[1] > 130: return "brass"
    if r[0] > 170 and r[1] < 100: return "red"
    if r[2] > r[0] + 40: return "blue"
    if max(r) < 100: return "black"
    return "alu" if min(r) > 200 else "steel"


def nice(p):
    c = [x for x in p.split("/") if not re.fullmatch(r"SOLID|COMPOUND|Body\d*", x)]
    x = re.sub(r"\(.*?\)|\bv\d+(\.\d+)?\b|^\[a\]|_x\d$|_250", "", c[-1] if c else p).replace("_", " ")
    if "Connector Covers" in p: x = "Connector Cover"
    return re.sub(r"\s+", " ", x).strip(" -")


def chain(p, c):
    """a link keeps its shape and moves by its place between the two ends of the chain and the bend"""
    mix = lambda v, a, b, qa, qb: round(float(np.interp(v, sorted((a, b)), (qa, qb) if a < b else (qb, qa))), 2)
    if "Chain X" in p: return {"z": mix(c[2], 112, 340, -0.5, 0.25) if c[1] < 156 else mix(c[2], 235, 340, 0, 0.25)}
    if "Y Cable" in p: return {"z": -0.5, "x": mix(c[0], 33, 205, -0.35, 0.25) if c[1] < 145 else mix(c[0], 138, 205, 0, 0.25)}
    # the Z chain runs from the middle of the frame to the A drive
    return {"x": -0.5, "z": mix(c[2], 214, 138, 0, -0.5), "y": mix(c[1], 21, 237, 0, 0.5) if c[2] > 177 else mix(c[1], 119, 237, 0, 0.5)}


def rule(p, name, lo, hi):
    """rule of a part of the assembly from its path and place. The gantry stays above the bed, as in the CAD"""
    c, s, g = (lo + hi) / 2, hi - lo, group("v24", p)
    if CHAIN.search(p): return chain(p, c)
    if re.search(r"^Gantry/[AB] Belt$", p):  # stretched between the drives, the XY joints, the carriage and the idlers
        return {"x": [[5, -0.5], [123, 0], [175, 0], [300, 0.5]], "z": [[100, -0.5], [208, 0], [252, 0], [360, 0.5]]}
    side = lambda v, mid, half: 0.5 if v - mid > half else -0.5 if v - mid < -half else 0
    if "Z Belts/" in p: return {"x": side(c[0], 150, 90), "z": side(c[2], 230, 85), "y": [[-10, 0], [90, 0], [140, 0], [360, 1]], "b": 2}
    q, long, screw = {}, 190 if name == "Bed heater" else 230, re.search(r"SHCS|BHCS|FHCS", name)
    q["x"] = W2 + [lo[0], hi[0]] if s[0] > long else side(c[0], 150, 60 if p.startswith("Bed") else 90)
    q["z"] = W2 + [lo[2], hi[2]] if s[2] > long else side(c[2], 230, 85)
    top = 1 if c[1] > 330 else 0 if c[1] < 60 else 0.5
    q["y"] = 1 if re.search(r"^(Z Assembly/Z Idlers|Spool|Exhaust)", p) else [0, 1, lo[1], hi[1]] if s[1] > long else top if p.startswith(("Frame", "Panels")) else 0
    if screw and "MGN12 rail" in p: q["z"] = round((c[2] - 230) / 300, 3)
    if screw and "MGN9 - 300mm" in p: q["x" if p.startswith("Gantry") else "y"] = round((c[0] - 150 if p.startswith("Gantry") else c[1] - 2.6) / 300, 3)
    if p.startswith("Electronics"):  # one block in the middle, only the terminals sit on the rear extrusion
        q["x"] = -0.5 if c[0] < -10 else 0
        if s[2] <= long: q["z"] = 0
    if "Bowden Tube Holder" in p: q["z"] = 0
    if "Z Endstop" in p: q["x"] = -0.5
    if m := re.search(r"([AB]) Drive/|(Left_Power)|(Right_Key)", p): q["z"] = 0.5 if m[1] == "B" or m[2] else -0.5
    if re.search(r"Front Door [LR]\w+/SOLID", p): q["z"] = [0, 0.5, lo[2], hi[2]] if c[2] > 230 else [-0.5, 0, lo[2], hi[2]]
    if re.search(r"Deck Panel|Bottom Panel/Panel", p):  # their cut-outs stay at the corners and the bed supports
        q["x"] = [[20, -0.5], [100, 0], [200, 0], [280, 0.5]]; q["z"] = [[85, -0.5], [140, 0], [320, 0], [375, 0.5]]
    if p.endswith("Rear Panel/SOLID"):  # its opening stays around the exhaust
        q["y"] = [[lo[1], 0], [350, 1]]; q["z"] = [[lo[2], -0.5], [150, 0], [310, 0], [hi[2], 0.5]]
    if s[1] > long and ("Verticals" in p and "MGN" not in p or g == "enc"): q["b"] = 2
    elif g in ("skirt", "lcd", "clipl", "clipr") or "Z Belt Drive" in p or g == "enc" and c[1] < 60: q["b"] = 1
    if g == "lcd": q["z"] = 0
    return {k: v for k, v in q.items() if isinstance(v, list) or v != 0}


out = collections.defaultdict(list)
simp = {}
chains = collections.defaultdict(list)


def add(src, d, M0, q0=None):
    for i in d["inst"]:
        M = M0 @ i["M"]; pth = "/".join(x.split("|")[1] for x in i["path"][1:])
        grp = group(src, pth)
        if not grp: continue
        for k, s in enumerate(d["protos"][i["proto"]]):
            m = material(src, pth, s["color"] or i["color"])
            if m is None: continue
            v, f = s["v"], s["f"]
            if len(f) > 11000 and not pth.endswith("Leadscrew") and m not in ("primary", "accent"):
                key = (src, i["proto"], k)
                if key not in simp:
                    u, inv = np.unique(np.round(v, 3), axis=0, return_inverse=True)
                    ff = inv.reshape(-1)[f]; ff = ff[(ff[:, 0] != ff[:, 1]) & (ff[:, 1] != ff[:, 2]) & (ff[:, 0] != ff[:, 2])]
                    v2, f2 = fs.simplify(u.astype("f4"), ff.astype("i4"), target_count=12000 if "_Belt" in pth else 6000)
                    simp[key] = (v2[f2].reshape(-1, 3), np.arange(len(f2) * 3).reshape(-1, 3))
                v, f = simp[key]
            v = v @ M[:3, :3].T + M[:3, 3]; n = nice(pth); lo, hi = v.min(0), v.max(0)
            if src != "v24":
                out[(grp, m)].append((v, f, TR_SRC.get(src, {}).get(n, n), q0, m)); continue
            q = rule(pth, n, lo, hi)
            if (link := CHAIN.search(pth)) and m == "black":
                chains[link[0]].append((v, f, n, q, m))
                if re.fullmatch(r"0|10x11 Chain Link", n):  # a second link inside the first one fills the gap when a big frame pulls them apart
                    k, d_, far = {"X": ("z", 0.75 / 14, 0.25), "n": ("x", -0.6 / 10, 0.25), "Z": ("y", 0.5 / 11, 0.5)}[{"Chain X": "X", "Y Cable Chain": "n"}.get(link[0], "Z")]
                    if q.get(k, 0) not in (0, far): chains[link[0]].append((v, f, n, {**q, k: q[k] + d_ / 2}, m))
                continue
            out[(grp, m)].append((v, f, n, q, m))
            if "Bottom Extrusions" in pth:  # second row and seam cover that turn the base into 2040
                out[("b40", m)].append((v - [0, 20, 0], f, n, q, m))
                a, b = lo.copy(), hi.copy(); a[1], b[1] = -23, -17
                out[("b40", m)].append((*box(a, b), n, q, m))


def box(a, b):
    c = np.array([[(a, b)[x >> j & 1][j] for j in range(3)] for x in range(8)])
    t = np.array([[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4], [2, 6, 3], [3, 6, 7], [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]])
    return c[t].reshape(-1, 3), np.arange(36).reshape(-1, 3)


add("v24", load("v24.pkl"), V24)
for L in chains.values():  # one part to paint: only the first piece has a name
    out[("base", "black")] += [(v, f, "" if i else n, q, m) for i, (v, f, n, q, m) in enumerate(sorted(L, key=lambda x: x[2] not in ("0", "10x11 Chain Link")))]
HEAD = {}
for src, M0 in (("ab", AB), ("sb", SB)):
    add(src, load(src + ".pkl"), M0, HEAD)
skirt = load("v24skirt.pkl")
seq = lambda v: np.arange(len(v)).reshape(-1, 3)
# strips that close the 6 mm slots, one on each side of every 20 x 20 profile, just below its surface
for g, to in (("base", "slot"), ("b40", "slot40")):
    for v, _, _, q, _ in out[(g, "profile")]:
        lo, hi = v.min(0), v.max(0); c, s = (lo + hi) / 2, hi - lo; a = int(s.argmax())
        if s[a] < 30 or max(abs(np.delete(s, a) - 20)) > 0.6: continue  # corner cubes, seam covers
        for i in range(3):
            if i == a: continue
            for d in (-1, 1):
                b = np.full(3, 2.9); b[a] = s[a] / 2 - 0.5; b[i] = 0.9
                m = c.copy(); m[i] += d * 8.9
                t = box(m - b, m + b)[0]
                out[(to, "slot")].append((t, np.arange(len(t)).reshape(-1, 3), "", q, "slot"))

P = {k: np.vstack([x[0] for x in L]) for k, L in out.items()}
segs = [s for p in skirt["panels"] for s in p["seg"]]
lo = np.min([p.min(0) for p in [*P.values(), *segs]], 0); hi = np.max([p.max(0) for p in [*P.values(), *segs]], 0)
sc = (hi - lo) / 65535
blob, meshes, rules = b"", [], []


def store(V, F):
    global blob
    o = len(blob)
    idx = np.diff(F.reshape(-1).astype("<i4"), prepend=0).astype("<i4")
    blob += idx.tobytes() + np.round((V - lo) / sc).astype("<u2").T.tobytes(); blob += b"\0" * (-len(blob) % 4)
    return dict(o=o, nv=len(V), ni=int(F.size))


for (g, m), L in sorted(out.items()):
    n = 0; F, ps = [], []
    for v, f, nm, q, role in L:
        q = {k: (np.round(np.array(y, float), 3).tolist() if isinstance(y, list) else float(y)) for k, y in q.items()}
        if q not in rules: rules.append(q)
        F.append(f + n); ps.append([n, len(f), rules.index(q)] + ([TR.get(nm, nm)] + ([role] if role != m else []) if m in PAINT and nm else [])); n += len(v)
    F, V = np.vstack(F), P[(g, m)]
    a, b, c = (V[F[:, i]] for i in range(3)); keep = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-5; F = F[keep]
    t = 0
    for p in ps: k = int(keep[t:t + p[1]].sum()); t += p[1]; p[1] = k
    meshes.append(dict(g=g, m=m, **store(V, F), p=ps))
    print(g, m, len(L), "parts", len(F), "triangles")
panels = [dict(names=[[*p_["side"], p_["end"], p_["name"]] for p_ in p["names"]], body=p["body"], length=p["length"], grow=p["grow"], seg=[store(s, seq(s)) for s in p["seg"]]) for p in skirt["panels"]]
os.makedirs(OUT, exist_ok=True)
z = gzip.compress(blob, 9, mtime=0)
open(os.path.join(OUT, "model.bin.gz"), "wb").write(z)
print("no Turkish name:", sorted({p[3] for m in meshes for p in m["p"] if len(p) > 3 and p[3] not in TR.values() and not any(p[3] in t.values() for t in TR_SRC.values()) and not re.match("Etek|Ayak|Lastik|Fan |60 mm", p[3])}))
json.dump(dict(lo=lo.tolist(), sc=sc.tolist(), rules=rules, meshes=meshes, panels=panels), open(os.path.join(OUT, "model.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(rules), "rules", round(len(z) / 1e6, 1), "MB")
