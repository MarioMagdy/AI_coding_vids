"""Gerald in Egyptian Arabic: the pictures of version 2, new words.      python two_eg.py <voice folder> <out folder>      writes story_two.json, like two.py

Gerald only speaks formal Arabic, like the butler of an old dubbed film. Everybody else speaks like Cairo. He works for baksheesh, and Margaret ordered kofta.
Each line: when it starts (seconds into its shot), who, what is said, what is on the screen. voices_eg.py makes one recording per line: <shot>_<number>.wav
"""
import json, os, subprocess, sys
import two, story
ME, G, M = "me", "gerald", "margaret"
SAY = dict(
    enter=[(.04, G, "مَساءُ الخَيْر، يا سَيِّد", "مساء الخير يا سيّد-")],
    roll=[(2.35, ME, "الكفتاية وصلت.", "الكفتاية|وصلت.")],
    plank=[(.15, ME, "ده جيرالد.", "ده جيرالد."), (1.05, ME, "ذكاء اصطناعي،", "ذكاء اصطناعي،"), (2.02, ME, "وجرسون جديد عندي.", "وجرسون جديد عندي.")],
    problem=[(.30, ME, "وهي دي...", "وهي دي..."), (1.12, ME, "مشكلتي.", "مشكلتي."), (2.40, ME, "مارجريت.", "مارجريت."), (3.15, ME, "الزبونة الوحيدة.", "الزبونة الوحيدة."), (4.45, ME, "طلبت كفتة يوم التلات.", "طلبت كفتة|يوم التلات."), (6.62, ME, "النهارده الخميس.", "النهارده الخميس.")],
    goal=[(.28, ME, "أنا عايز حاجة واحدة.", "أنا عايز|حاجة واحدة."), (1.42, ME, "كفتة.", "كفتة."), (2.12, ME, "في الطبق ده.", "في الطبق ده.")],
    jar=[(.10, ME, "مش هعرف أعلم روبوت يبقى جرسون.", "مش هعرف أعلم روبوت|يبقى جرسون."), (2.25, ME, "بس أعرف أديله بقشيش.", "بس أعرف|أديله بقشيش.")],
    look1=[(.10, ME, "ده اسمه التعلم المعزز.", "ده اسمه|التعلم المعزز."), (1.95, ME, "ده وقع على وشه.", "ده وقع|على وشه."), (3.28, ME, "زائد تلاتة.", "زائد تلاتة."), (4.22, ME, "وده وقع على ضهره.", "وده وقع|على ضهره."), (5.60, ME, "ناقص أربعة.", "ناقص أربعة.")],
    pay=[(.12, G, "وهل للسُّقوطِ أجر؟", "وهل للسقوط أجر؟"), (1.72, ME, "لأ يا جيرالد.", "لأ يا جيرالد."), (2.95, ME, "يعني...", "يعني..."), (3.62, ME, "لو على وشك،", "لو على وشك،"), (4.62, ME, "شوية.", "شوية."), (5.28, G, "آآآه.", "آآه.")],
    push=[(.10, ME, "جنيه على كل كفتاية تقرب من مارجريت.", "جنيه على كل كفتاية|تقرب من مارجريت."), (3.62, ME, "أيوه! برافو!", "أيوه! برافو!"), (4.76, ME, "ماشي في السكة الصح", "ماشي في السكة الصـ-")],
    arrive=[(.10, ME, "لأ.", "لأ."), (.78, ME, "لِمّهُم.", "لمّهم."), (1.75, ME, "هو بيعمل كده ليه؟!", "هو بيعمل|كده ليه؟!")],
    look2=[(.30, G, "هل أنا مُلقى على الأرض؟", "هل أنا ملقى|على الأرض؟"), (1.85, G, "نعم.", "نعم."), (2.50, G, "وهل يُكلِّفُني ذلك شيئًا؟", "وهل يكلفني ذلك|شيئا؟"), (3.95, G, "لا.", "لا."), (4.55, G, "رائع.", "رائع.")],
    close_=[(.20, G, "بالهناءِ والشِّفاء.", "بالهناء والشفاء."), (1.62, ME, "دول على الأرض!", "دول على الأرض!"), (3.05, G, "لكنّها قريبة.", "لكنها قريبة.")],
    longer=[(2.17, M, "مفيش شوكة أطول من دي؟", "مفيش شوكة|أطول من دي؟")],
    try400=[(.05, ME, "تفضل واقف،", "تفضل واقف،"), (.85, ME, "والكفتة تفضل في الطبق.", "والكفتة تفضل|في الطبق.")],
    ride=[(.55, ME, "بيعملها.", "بيعملها."), (2.05, ME, "محدش يتنفس.", "محدش يتنفس.")],
    stand=[(.25, ME, "جيرالد!", "جيرالد!"), (1.40, G, "سيِّدتي.", "سيدتي."), (2.40, M, "يا حبيبي، ده زي العسل.", "يا حبيبي،|ده زي العسل.")],
    give1=[(.12, ME, "جيرالد.", "جيرالد."), (.88, ME, "إديها الأكل.", "إديها الأكل.")],
    keep=[(.20, G, "أنتَ تدفعُ لي كي يبقى في الطبق، يا سيِّدي.", "أنت تدفع لي كي يبقى|في الطبق يا سيدي.")],
    give2=[(.55, ME, "مش الطبق ده.", "مش الطبق ده."), (2.45, ME, "طيب.", "طيب."), (2.98, ME, "يميل لقدام،", "يميل لقدام،"), (3.92, ME, "وينزلوا في طبقها.", "وينزلوا|في طبقها."), (5.12, ME, "سهلة.", "سهلة.")],
    lean=[(.30, G, "وبِكَمِ الانحناء؟", "وبكم الانحناء؟"), (1.70, ME, "مش عارف.", "مش عارف."), (2.72, ME, "جنيه في الثانية؟", "جنيه في الثانية؟")],
    over=[(.64, G, "=enter_0", "مساء الخير يا سيّد-")],
    face=[(.85, ME, "ذوق جدا.", "ذوق جدا."), (2.00, ME, "خلاص، قوم بقى.", "خلاص، قوم بقى."), (4.90, ME, "جيرالد.", "جيرالد."), (5.85, G, "سيِّدتي.", "سيدتي.")],
    lady=[(.47, M, "هو كويس يا حبيبي؟", "هو كويس يا حبيبي؟")],
    side=[(.05, ME, "ده بياخد ستين جنيه في الدقيقة يا مارجريت.", "ده بياخد ستين جنيه|في الدقيقة يا مارجريت."), (2.60, ME, "ده مش هيقوم خالص.", "ده مش هيقوم|خالص.")],
    look3=[(.20, G, "الوقوفُ باحترام.", "الوقوف باحترام."), (1.42, G, "نصفُ جنيه.", "نصف جنيه."), (2.60, G, "الوجهُ على الطاولة...", "الوجه على الطاولة..."), (4.78, G, "جنيهٌ كامل.", "جنيه كامل.")],
    night=[(.75, ME, "دي أحسن فكرة جات له في حياته.", "دي أحسن فكرة|جات له في حياته.")],
    eye=[(.25, ME, "هو ما غلطش ولا مرة.", "هو ما غلطش|ولا مرة."), (2.02, ME, "عمل بالظبط اللي دفعت فيه.", "عمل بالظبط|اللي دفعت فيه.")],
    goal2=[(.12, ME, "آخر بقشيش.", "آخر بقشيش."), (1.02, ME, "جنيه واحد.", "جنيه واحد."), (1.95, ME, "واحد!", "واحد!"), (2.62, ME, "على كفتاية في طبقها هي.", "على كفتاية|في طبقها هي.")],
    last=[(.35, ME, "يلا.", "يلا."), (1.45, ME, "يلا...", "يلا...")],
    dish=[(.62, ME, "لأ.", "لأ."), (1.42, ME, "خليكي.", "خليكي."), (2.20, ME, "خليكي.", "خليكي."), (3.05, ME, "خليكييي.", "خليكييي."), (5.00, ME, "الكفتاية...", "الكفتاية..."), (6.02, ME, "وصلت.", "وصلت.")],
    soup=[(1.45, M, "أنا كنت طالبة شوربة.", "أنا كنت طالبة|شوربة.")],
    ask=[(1.10, G, "وبِكَمِ الشُّوربة؟", "وبكم الشوربة؟")])
LABEL = {"tip": "بقشيش", "try": "المحاولة", "six hours later": "بعد ست ساعات"}; DIGITS = str.maketrans("0123456789,", "٠١٢٣٤٥٦٧٨٩٬")
SLAMS = dict(enter=1.04, over=1.71)                                          # his face hits something here, and nobody finishes a sentence after that


def room():
    """For every line, how long it may last: until the next line, or a moment past the cut when nobody is waiting."""
    L, t = [], 0.0
    for x in two.FILM:
        for k, (r, who, text, cap) in enumerate(SAY.get(x["name"], [])): L.append(dict(id=f"{x['name']}_{k}", shot=x["name"], t=round(t + r, 3), who=who, text=text, words=cap, cut=round(t + SLAMS[x["name"]] + .04, 3) if x["name"] in SLAMS else 1e9, end=round(t + x["dur"], 3)))
        t += x["dur"]
    for a, b in zip(L, L[1:] + [dict(t=1e9)]): a["room"] = round(min(b["t"] - .06, a["cut"], a["end"] + (2.0 if a["shot"] == "try400" else .35)) - a["t"], 3)
    return L


def main(voice, out):
    os.makedirs(out, exist_ok=True); two.FILM[:] = [dict(x, say=()) for x in two.FILM]; story.SAY[:] = []; K = two.build(voice, out); S = []
    for l in room():
        src = f"{voice}/{l['text'][1:] if l['text'][0] == '=' else l['id']}.wav"; src = src if os.path.exists(src) else src[:-3] + "mp3"; n = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout); speed = min(1.3, max(1.0, n / l["room"])); d = min(n / speed, l["room"]); w = f"{out}/{l['id']}.wav"
        fl = [f"atempo={speed:.4f}", "afade=t=in:d=0.01", f"atrim=0:{d:.3f}", f"afade=t=out:st={d - .03:.3f}:d=0.03"]
        if l["shot"] == "face" and l["who"] == G: fl += ["lowpass=f=1500", "volume=1.5"]                            # with his cheek on a table
        if l["shot"] in ("look2", "look3"): fl += ["aecho=0.9:0.7:35|80|130:0.32|0.22|0.14", "lowpass=f=6000"]      # inside his own head
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", ",".join(fl), "-ar", "44100", "-ac", "1", w], check=True); S.append(dict(who=l["who"], t=l["t"], end=round(l["t"] + d, 3), wav=w, words=l["words"], lips=[], id=l["id"]))
        if speed > 1.12 or n / speed > l["room"] + .02: print(f"tight: {l['id']:10s} {n:.2f} s in {l['room']:.2f} s, speed {speed:.2f}")
    K["say"] = S
    for x in K["labels"]: a, _, b = x[2].partition(" "); x[2] = LABEL.get(x[2]) or f"{LABEL[a]} {b.translate(DIGITS)}"
    json.dump(K, open(out + "/story_two.json", "w"), ensure_ascii=False); print(len(S), "lines,", round(sum(x["end"] - x["t"] for x in S), 1), "s of talk in", round(K["end"], 1), "s"); return K

if __name__ == "__main__": main(*sys.argv[1:3])
