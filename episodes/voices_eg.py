"""The Egyptian voices, recorded on this computer: python voices_eg.py <hamada|gerald> <OmniVoice code> <model> <takes folder> <seed> [group ...]     one wav per breath: <takes>/<group>.<seed>.wav

VoiceTuT-TTS (OmniVoice trained on Egyptian Arabic; the weights are for NON-COMMERCIAL use, so these recordings are for trying out, not for a video that earns money).
The speakers are nobody: all of them were made from a description. speakers_eg/<name>.wav is what they sound like, .txt what they say there: n_calm and n_loud (the narrator, Qwen3-TTS), butler, lady (VoiceTuT).
What one person says without a break is recorded in one go, so that it flows; pick_eg.py cuts it into phrases and keeps the best take of each."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../worlds/waiter"]
LOUD = "brain_4 walks_1 yard_4 fear_1 prize_2 rule3_2 judges2_1 push_1 push_2 arrive_2 close__1 stand_0 goal2_2 dish_3".split()       # shouted
SAID = {"brain_4": "يلا، أول محاولة! ورونا هتعملوا إيه!", "rule3_2": "أيوه! بيعدوا! كلهم بيعدوا!",      # what is really said where the film cuts him off
        "city_1": "بس ماحَدِّش بَلَّغ السَوّاقين.", "brain_2": "ما قُلتِلوش إزّاي.", "judges_0": "تِسْعة.", "goal2_0": "آخِر بَقْشِيش.", "dish_4": "الكُفتايَة..."}      # and spelled out where the model stumbles
def phrases(film):
    """[(id, text, speaker), ...]"""
    if film == "gerald":
        import two_eg; return [(l["id"], SAID.get(l["id"], l["text"]), {"me": "n_loud" if l["id"] in LOUD else "n_calm", "gerald": "butler", "margaret": "lady"}[l["who"]]) for l in two_eg.room() if l["text"][0] != "="]
    from cairo_lines_eg import LINES; return [(f"{i}_{k}", SAID.get(f"{i}_{k}", p.strip()), "n_loud" if f"{i}_{k}" in LOUD else "n_calm") for i, t in LINES.items() for k, p in enumerate(t.split("|"))]
def groups(film):
    """[[phrase, ...], ...]: the same speaker in the same line or shot"""
    G = []
    for p in phrases(film):
        same = G and G[-1][0][2] == p[2] and G[-1][0][0].rsplit("_", 1)[0] == p[0].rsplit("_", 1)[0]
        G[-1].append(p) if same else G.append([p])
    return G
if __name__ == "__main__":
    film, code, model, out, seed = sys.argv[1:6]; only = sys.argv[6:]; sys.path.insert(0, code); import soundfile as sf, torch; from omnivoice import OmniVoice
    os.makedirs(out, exist_ok=True); torch.set_num_threads(int(os.environ.get("TH", 4))); m = OmniVoice.from_pretrained(model, device_map="cpu", dtype=torch.bfloat16); t0 = time.time(); G = groups(film)          # bfloat16: 8 times faster on a processor with AMX
    for n, g in enumerate(G):
        f, who = f"{out}/{g[0][0]}.{seed}.wav", f"{HERE}/speakers_eg/{g[0][2]}"
        if os.path.exists(f) or only and g[0][0] not in only: continue
        torch.manual_seed(1000 * int(seed) + n); w = m.generate(text=" ".join(p[1] for p in g), language="arz", ref_audio=who + ".wav", ref_text=open(who + ".txt").read().strip(), num_step=int(os.environ.get("STEPS", 24)))[0]; sf.write(f, w, 24000); print(f"{n + 1}/{len(G)} {g[0][0]} {len(w) / 24000:.1f} s, after {time.time() - t0:.0f} s", flush=True)
    print("ALL SAID", film, seed, flush=True)
