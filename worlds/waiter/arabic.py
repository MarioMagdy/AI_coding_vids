"""The Arabic words for the pictures of brain.py and finish.py, and the letters to draw them with (Baloo Bhaijaan 2, SIL Open Font License)."""
import os; from PIL import ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + "/../fonts/BalooBhaijaan2.ttf"; TABLE = str.maketrans("0123456789,", "٠١٢٣٤٥٦٧٨٩٬"); digits = lambda v: str(v).translate(TABLE)
WORDS = {"training room": "أوضة التدريب", "points, compared with the average try": "نقط، مقارنة بمتوسط المحاولات", "inside Gerald's head": "جوه دماغ جيرالد", "reinforcement learning (PPO)": "التعلم المعزز (PPO)", "what he expects to earn": "متوقع يكسب كام", "kitchen": "المطبخ", "table": "الطاولة",
         "lying on the floor": "ملقى على الأرض؟", "yes": "نعم", "what it costs me": "وكم يكلفني ذلك؟", "nothing": "لا شيء", "food near Margaret": "كفتة قرب مارجريت", "1 coin each": "جنيه للواحدة", "standing nicely": "الوقوف باحترام", "face on the table": "الوجه على الطاولة", "a second": "في الثانية"}
MIRROR = {"lying on the floor", "yes", "what it costs me", "nothing", "food near Margaret", "1 coin each", "standing nicely", "face on the table", "a second", "what he expects to earn"}; W = 1080
ask = [("هل أنا أسقط؟", [2, 6]), ("كم تبلغ سرعتي؟", [4, 7]), ("هل طبقي مستقيم؟", [18, 19]), ("أين هو الطعام؟", list(range(20, 30))), ("كم تبعد مارجريت؟", [0, 16])]; do = [("العجلة", [0]), ("الظهر", [1]), ("الذراع", [2, 3, 4])]


def install(F, B, work):
    cache = {}
    def font(z):
        if z not in cache: f = ImageFont.truetype(FONT, round(z * 1.12)); f.set_variation_by_axes([800]); cache[z] = f
        return cache[z]
    F.font = B.font = font; B.ASK, B.DO = ask, do; old, pie = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.pieslice
    def text(self, xy, s, *a, **k):
        x, y = xy
        if s in MIRROR: x = W - x; k["anchor"] = {"l": "r", "r": "l", "m": "m"}[k.get("anchor", "la")[0]] + k.get("anchor", "la")[1]
        if s.startswith("earned"): s = "كسب  " + digits(s.split()[-1])
        elif s in WORDS: s = WORDS[s]
        elif s and s[0] in "+−-" and s[1:].replace(".", "").isdigit(): s = "\u200e" + digits(s).replace(".", "٫")
        if any("\u0600" <= c <= "\u06ff" for c in s): k.setdefault("direction", "ltr" if s[0] == "\u200e" else "rtl")
        return old(self, (x, y - .04 * getattr(k.get("font"), "size", 0)), s.strip("\u200e"), *a, **k)
    def pieslice(self, b, a0, a1, *a, **k):                                          # the half coin and the whole coin change sides with their row
        return pie(self, [W - b[2], b[1], W - b[0], b[3]], a0, a1, *a, **k) if k.get("fill") == "#ffc72e" else pie(self, b, a0, a1, *a, **k)
    ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.pieslice = text, pieslice
