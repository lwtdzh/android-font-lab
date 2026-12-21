import sys, os
from fontTools.ttLib import TTFont, TTCollection
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.misc.transform import Transform
from fontTools.fontBuilder import FontBuilder

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/MacSystemFont.ttf"
UPEM = 1000
WEIGHT = int(os.environ.get("FONT_WEIGHT", "500"))
STYLE = {400: "Regular", 500: "Medium", 600: "Semibold"}.get(WEIGHT, str(WEIGHT))
PF = os.environ.get("PINGFANG_TTC", "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc")
SF = os.environ.get("SF_PRO_TTF", "/System/Library/Fonts/SFNS.ttf")
if not os.path.isfile(PF) or not os.path.isfile(SF):
    raise FileNotFoundError("Use PINGFANG_TTC and SF_PRO_TTF to select fonts on your own Mac")

def log(*a): print(*a, flush=True)

def is_cjk(cp):
    return (0x2E80 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF or
            0xFE30 <= cp <= 0xFE4F or 0xFF00 <= cp <= 0xFFEF or
            0x3000 <= cp <= 0x30FF or 0x31F0 <= cp <= 0x31FF or
            0x3200 <= cp <= 0x32FF or 0x3400 <= cp <= 0x4DBF or
            0x20000 <= cp <= 0x2FA1F or 0xAC00 <= cp <= 0xD7AF or
            0x2010 <= cp <= 0x2027 or 0x2030 <= cp <= 0x205E)

# ---------- sources ----------
log("loading PingFang SC", STYLE, "...")
pf_collection = TTCollection(PF, lazy=False)
pf = next(f for f in pf_collection.fonts
          if f["name"].getDebugName(1) == "PingFang SC"
          and f["OS/2"].usWeightClass == WEIGHT)
pf_glyphset = pf.getGlyphSet()
pf_cmap     = dict(pf.getBestCmap())
pf_metrics  = pf["hmtx"].metrics
pf_order    = list(pf.getGlyphOrder())
log("  glyphs:", len(pf_order), "cmap:", len(pf_cmap))

log("loading SF Pro ...")
sf = TTFont(SF, lazy=False)
sf = instantiateVariableFont(sf, {"wght": WEIGHT, "opsz": 28, "wdth": 100, "GRAD": 400},
                             inplace=True, updateFontNames=False)
sf_glyphset = sf.getGlyphSet()
sf_cmap     = dict(sf.getBestCmap())
sf_metrics  = sf["hmtx"].metrics
log("  glyphs:", len(sf.getGlyphOrder()), "cmap:", len(sf_cmap))

# ---------- outline conversion ----------
S = UPEM / 2048.0
order, glyphs, metrics, cmap = [], {}, {}, {}

def add(name, g, adv, lsb):
    if name in metrics: return
    order.append(name); glyphs[name] = g; metrics[name] = (int(adv), int(lsb))

log("converting PingFang ...")
for i, gname in enumerate(pf_order):
    pen = TTGlyphPen(None)
    try:
        rec = DecomposingRecordingPen(pf_glyphset)
        pf_glyphset[gname].draw(rec)
        rec.replay(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
        g = pen.glyph()
    except Exception:
        g = pen.glyph()
    adv, lsb = pf_metrics.get(gname, (0, 0))
    add(gname, g, adv, lsb)
    if i and i % 15000 == 0: log("   ", i)

log("converting SF Pro ...")
for cp, gname in sorted(sf_cmap.items()):
    if is_cjk(cp) or cp < 0x20 or gname not in sf_glyphset:
        continue
    pen = TTGlyphPen(None)
    try:
        rec = DecomposingRecordingPen(sf_glyphset)
        sf_glyphset[gname].draw(rec)
        rec.replay(Cu2QuPen(TransformPen(pen, Transform().scale(S)),
                            max_err=1.0, reverse_direction=True))
        g = pen.glyph()
    except Exception:
        continue
    nm = "sf." + gname
    if nm in metrics: nm = "sf.%04X" % cp
    adv, lsb = sf_metrics.get(gname, (0, 0))
    add(nm, g, round(adv * S), round(lsb * S))
    cmap[cp] = nm

log("merging cmap ...")
for cp, gname in pf_cmap.items():
    if cp in cmap or gname not in metrics: continue
    cmap[cp] = gname
log("  glyphs:", len(order), "cmap:", len(cmap))

# ---------- build with FontBuilder (correct loca/maxp/post/name) ----------
log("assembling ...")
fb = FontBuilder(UPEM, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=880, descent=-120)
fb.setupNameTable({
    "familyName": "MacSystemFont",
    "styleName": STYLE,
    "uniqueFontIdentifier": f"MacSystemFont-{STYLE}-1.0",
    "fullName": f"MacSystemFont {STYLE}",
    "psName": f"MacSystemFont-{STYLE}",
    "version": "Version 1.0",
})
fb.setupOS2(sTypoAscender=880, sTypoDescender=-120, sTypoLineGap=0,
            usWinAscent=880, usWinDescent=120, sxHeight=523, sCapHeight=705,
            achVendID="APPL", fsType=0, usWeightClass=WEIGHT, usWidthClass=5)
fb.setupPost(italicAngle=0.0, underlinePosition=-100, underlineThickness=50)
fb.setupMaxp()

log("saving", OUT)
fb.save(OUT)
log("done ->", OUT, os.path.getsize(OUT), "bytes")
