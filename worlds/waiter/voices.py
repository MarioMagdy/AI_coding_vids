"""The three voices, from elevenlabs.io, with the moment of every letter so that lips can move: python voices.py <out folder> [line ...]"""
import base64, json, os, sys, urllib.request
WILL, DANIEL, LILY = "bIHbv24MWmeRgasZH58o", "onwK4e9ZLuTAKqWW03F9", "pFZP5JQG7iQjIQuC4Bku"
SEED = 11
LINES = dict(
    g_evening=(DANIEL, "[pompous butler, very proud] Good evening, mad-"),
    m_thats=(WILL, "[deadpan] That's Gerald. | [casual] He's an AI. | He tries things... | [short pause] and he keeps whatever pays."),
    m_paid=(WILL, "[casual] So tonight, I paid him to bow. | [proud] One coin a second."),
    m_polite=(WILL, "[awkward] Okay... very polite. | [gentle] You can get up now."),
    m_gerald=(WILL, "[quietly, warning] Gerald."),
    g_madam=(DANIEL, "[muffled, face down on a table, dignified] Madam."),
    l_alright=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, concerned] Is he all right, dear?"),
    m_sixty=(WILL, "[sighs] [resigned] He's on sixty coins a minute, Margaret. | [deadpan] He is never getting up."),
    l_soup=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, cheerful] I'll have the soup."),
    # the rest of the story
    m_made=(WILL, "[deadpan] The meatball made it."),
    m_this=(WILL, "[casual] This is Gerald. | He's an AI, he's my new waiter, | and he has one job. | Five meatballs, for Margaret."),
    m_tips=(WILL, "[casual] He knows nothing. So he works for tips. | Do something right, get a coin. | He tries it thousands of times, and he keeps whatever paid. | [proud, getting carried away] It's called reinforcement learning, and the cleverest part is, you never have to tell him h-"),
    g_pay=(DANIEL, "[polite, curious] Does falling pay?"),
    m_no=(WILL, "[flat] No, Gerald."),
    g_ah=(DANIEL, "[quiet, disappointed] Ah."),
    m_first=(WILL, "[confident] First tip. | One coin for every meatball that gets close to Margaret."),
    m_yes=(WILL, "[excited] Yes! Good! He's going the right w- | [confused] No. | [alarmed] Gerald. Pick them up. | [shouting] Gerald!"),
    g_bon=(DANIEL, "[very proud] Bon appétit."),
    m_floor=(WILL, "[exasperated] They're on the floor!"),
    g_close=(DANIEL, "[smug, quiet] They're close."),
    l_longer=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, polite] Have you got a longer one?"),
    m_new=(WILL, "[determined] New tip. | Stay up, and keep the food on the plate."),
    m_doing=(WILL, "[whispering, amazed] He's doing it. | [whispering] Nobody breathe."),
    m_joy=(WILL, "[overjoyed, shouting] Gerald!"),
    g_madam2=(DANIEL, "[dignified, warm] Madam."),
    l_lovely=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, delighted] Oh, he's lovely."),
    m_wait=(WILL, "[casual] Wait. One more thing. | It's a nice place. | He should bow."),
    g_much=(DANIEL, "[suspicious, interested] How much is a bow?"),
    m_second=(WILL, "[shrugging] I don't know. A coin a second?"),
    # inside his brain
    m_loop=(WILL, "[casual] He tries. A lot. | What paid more than usual, he does a bit more. | What paid less, a bit less. | [pleased] That's the whole trick. It's called PPO."),
    m_brain=(WILL, "[curious] This is his brain. | What he feels goes in. What he does comes out. | [short pause] [deadpan] Nobody told him about floors."),
    m_expect=(WILL, "[quiet, fascinated] This is how much he expects to earn. | Watch what happens when his face gets close to the table. | [long pause] [deadpan] That's not a mistake. | That's the best idea he's ever had."),
    # version 2
    l_ordered=(LILY, "[frail sweet old lady, eighty years old, slow and shaky, polite, a little sorry] I ordered the soup."),
    m_problem=(WILL, "[casual] And this... is my problem. | [long pause] [warm] Margaret. My only customer. | She ordered meatballs on Tuesday. | [long pause] [flat, embarrassed] It's Thursday."),
    m_goal=(WILL, "[determined] So I need one thing. | Meatballs. On that plate."),
    m_plan=(WILL, "[shrugging] I can't teach a robot to be a waiter. | [sly] But I can pay him."),
    m_look=(WILL, "[casual, sports commentator] This is reinforcement learning. | He just tries things. | This one fell on his face. Plus three. | This one fell on his back. Minus four. | [excited] So what he's learning is, to f-"),
    m_abit=(WILL, "[awkward, caught out] Well... | [reluctant, mumbling] on your face... | a bit."),
    g_ah2=(DANIEL, "[intrigued, pleased] Aah."),
    m_why=(WILL, "[desperate, shouting] Why is he DOING that?"),
    g_floor=(DANIEL, "[calm inner voice, going through a checklist, posh butler] Am I lying on the floor? | [matter of fact] Yes. | Does that cost me anything? | [matter of fact] No. | [short pause] [very pleased] Splendid."),
    m_give=(WILL, "[impatient but polite] Gerald. Give her the food."),
    g_keep=(DANIEL, "[dignified, slightly offended] You are paying me to keep it on the plate, sir."),
    m_notthat=(WILL, "[long sigh] [defeated] Not THAT plate."),
    m_lean=(WILL, "[confident] Okay. He leans forward, and they roll onto hers. | Easy."),
    g_lean=(DANIEL, "[suspicious, interested] How much is leaning?"),
    g_table=(DANIEL, "[calm inner voice, doing his accounts, posh butler] Standing nicely. Half a coin. | [slowly, tempted] Face on the table... | [awed whisper] a whole coin."),
    m_idea=(WILL, "[tired, honest] He never got it wrong. | He did exactly what I paid for."),
    m_last=(WILL, "[deep breath] Last tip. | One coin. | [firm] ONE. | For a meatball on HER plate."),
    m_come=(WILL, "[tense whisper] Come on. Come on."),
    m_stay=(WILL, "[disappointed] No. | [tense whisper, as if to a dog] Stay. | Stay. | [pleading whisper] Staaay."),
    m_made2=(WILL, "[whispering, deeply moved, close to tears] The meatball... made it."),
    g_soup=(DANIEL, "[curious, businesslike] How much is soup?"))

def say(name, voice, text, out):
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", data=json.dumps(dict(text=text.replace(" | ", " "), model_id="eleven_v3", seed=SEED, voice_settings=dict(stability=.5))).encode(), headers={"Content-Type": "application/json"}); d = json.loads(urllib.request.urlopen(r, timeout=90).read()); open(f"{out}/{name}.mp3", "wb").write(base64.b64decode(d["audio_base64"])); a = d.get("alignment") or d.get("normalized_alignment"); json.dump(dict(text=text, letters=a), open(f"{out}/{name}.json", "w")); return a["character_end_times_seconds"][-1]

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or LINES:
        try: print(n, round(say(n, *LINES[n], out), 2), "s", flush=True)
        except Exception as e: print(n, "FAILED", str(e)[:100], getattr(e, "read", lambda: b"")()[:300], flush=True)
