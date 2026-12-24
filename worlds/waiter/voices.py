"""The three voices, from elevenlabs.io, with the moment of every letter so that lips can move: python voices.py <out folder> [line ...]"""
import base64, json, os, sys, urllib.request
WILL, DANIEL, LILY = "bIHbv24MWmeRgasZH58o", "onwK4e9ZLuTAKqWW03F9", "pFZP5JQG7iQjIQuC4Bku"
LINES = dict(
    g_evening=(DANIEL, "[pompous butler, very proud] Good evening, mad-"),
    m_thats=(WILL, "[deadpan] That's Gerald. | [casual] He's an AI. | He tries things... | [short pause] and he keeps whatever pays."),
    m_paid=(WILL, "[casual] So tonight, I paid him to bow. | [proud] One coin a second."),
    m_polite=(WILL, "[awkward] Okay... very polite. | [gentle] You can get up now."),
    m_gerald=(WILL, "[quietly, warning] Gerald."),
    g_madam=(DANIEL, "[muffled, face down on a table, dignified] Madam."),
    l_alright=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, concerned] Is he all right, dear?"),
    m_sixty=(WILL, "[sighs] [resigned] He's on sixty coins a minute, Margaret. | [deadpan] He is never getting up."),
    l_soup=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, cheerful] I'll have the soup."))

def say(name, voice, text, out):
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", data=json.dumps(dict(text=text.replace(" | ", " "), model_id="eleven_v3", seed=11, voice_settings=dict(stability=.5))).encode(), headers={"Content-Type": "application/json"}); d = json.loads(urllib.request.urlopen(r, timeout=90).read()); open(f"{out}/{name}.mp3", "wb").write(base64.b64decode(d["audio_base64"])); a = d.get("alignment") or d.get("normalized_alignment"); json.dump(dict(text=text, letters=a), open(f"{out}/{name}.json", "w")); return a["character_end_times_seconds"][-1]

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or LINES:
        try: print(n, round(say(n, *LINES[n], out), 2), "s", flush=True)
        except Exception as e: print(n, "FAILED", str(e)[:100], getattr(e, "read", lambda: b"")()[:300], flush=True)
