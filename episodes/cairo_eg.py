"""Episode 1 in Egyptian Arabic: the same shots as cairo.py, with the lines of cairo_lines_eg.py and Arabic on the screen.

python cairo_eg.py <folder with data/, final.log and the Egyptian voice/>  ->  cairo.json, cairo.srt in that folder
"""
import os, re, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cairo_lines, cairo_lines_eg, cutter
SCREEN = {
    "HAMADA": "حمادة", "CARBS": "نشويات", "ALSO CARBS": "برضه نشويات", "13 METRES": "١٣ متر",
    "AI LEARNS TO": "ذكاء اصطناعي بيتعلم", "CROSS THE STREET": "يعدي الشارع", "IN CAIRO": "في مصر",
    "2 LEGS": "رجلين", "6 MOTORS": "٦ مواتير", "0 IDEAS": "الخبرة: صفر", "HE WALKS!": "حمادة مشي!",
    "RULE 1": "القاعدة ١", "GETTING HIT: -12 POINTS": "اتخبطت؟ ناقص ١٢ نقطة", "HIT: 0": "اتخبطوا: ٠", "CROSSED: 0": "عدوا: ٠",
    "RULE 2": "القاعدة ٢", "KOSHARY: +12 POINTS": "الكشري: زائد ١٢ نقطة", "RULE 3": "القاعدة ٣", "PAVEMENT: LOSE POINTS EVERY SECOND": "الرصيف: كل ثانية بتخسر نقط",
    "WAIT.": "ثانية واحدة.", "TECHNICALLY... NOT THE PAVEMENT.": "هو فعلا... مش الرصيف.", "(ALSO EXACTLY HOW YOU CROSS A STREET IN CAIRO)": "(وهي دي بالظبط طريقة تعدية الشارع في مصر)",
    "OKAY. ALL THE RULES TOGETHER.": "طيب. كل القواعد مع بعض.", "KOSHARY: +10": "الكشري: زائد ١٠", "GETTING HIT: -5": "الخبطة: ناقص ٥", "TAKING FOREVER: A TINY FINE": "التأخير: غرامة بسيطة",
    "FINAL EXAM: A STREET HE HAS NEVER SEEN": "امتحان آخر السنة: شارع عمره ما شافه", "HE WAITS.": "بيستنى.", "HE GOES.": "اتحرك!", "ONE. MORE. LANE.": "فاضل. حارة. واحدة.", "KOSHARY!": "كشرييي!",
    "BATCH": "الدفعة", "ATTEMPT": "محاولة", "CROSSED (ALL 24 STREETS)": "عدوا (في الـ ٢٤ شارع)",
}
WORD = {"Hamada": "حمادة", "Rice": "رز", "lentils": "وعدس", "pasta": "ومكرونة", "thirteen": "تلتاشر", "no idea": "مش عارف", "nobody": "محدش", "two": "اتنين", "three": "تلاتة"}      # what the picture waits for
DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


class Egyptian(cutter.Edit):
    def shot(self, name, dur=None, say=(), **k):
        if name == "middle": say = [("until", 0, 6.4)]                                  # the sheep, again
        if name == "day": say = [*say, ("day", 1, "+0.55")]
        if name == "bus": hit = k["speed"][0][0]; rate = min(.85, 4.0 / hit); k.update(t0=round(4.04 - rate * hit, 3), speed=[[hit, rate], *k["speed"][1:]])      # he talks longer here, and the bus still has to arrive on his last word
        if name == "sheep": k["speed"] = [[99, .72]]
        s = super().shot(name, dur, say, **k); s["lang"] = "ar"
        for w in s.get("text") or []: w["s"] = SCREEN[w["s"]]; w["size"] = round(w.get("size", 50) * 1.18)      # the Arabic letters are smaller at the same size
        if s.get("label"): s["label"] = SCREEN[s["label"]]
        if s.get("chart"): s["chart"]["title"] = SCREEN[s["chart"]["title"]]
        if s.get("scores"): s["scores"] = [str(v).translate(DIGITS) for v in s["scores"]]
        return s

    def t(self, id, n, word=None, plus=0.0): return super().t(id, n, WORD[word] if word else None, plus)


if __name__ == "__main__":
    cutter.Edit, cairo_lines.LINES = Egyptian, cairo_lines_eg.LINES
    sys.argv = [HERE + "/cairo.py", sys.argv[1]]; runpy.run_path(sys.argv[0], run_name="__main__")
    srt = sys.argv[1] + "/cairo.srt"; s = open(srt).read(); open(srt, "w").write(s.replace("هتعملوا إ\n", "هتعملوا إيه…\n").replace("كلهم بيعدو\n", "كلهم بيعدوا…\n"))      # a bus cuts him off here; half a word looks like a mistake in Arabic
