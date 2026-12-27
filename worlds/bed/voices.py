"""Everybody who talks, recorded with Qwen3-TTS (open source, Apache licence, runs on this computer): python voices.py <model folder> <out folder> <me|brain|others> [line ...]

Every line has a direction, like a note to an actor. The narrator is the model's own speaker "Ryan"; the lawyer, the mother and the sleeper are voices made from a description. Several takes of each line; pick.py keeps one."""
import os, sys, time
ME = dict(
    # hook 1: five more minutes
    m_five=("Five more minutes.", "Muffled, half asleep, face in a pillow, annoyed, mumbling."), m_five2=("Five more.", "Muffled, almost asleep again, barely a mumble."),
    m_cant=("I can't get out of bed.", "Groggy, just woke up, croaky, honest, a little ashamed."), m_built=("So I built a man who can.", "Quietly proud, sly, like telling a secret."),
    m_up=("YES! He's up!", "Overjoyed, shouting, like a football fan when his team scores."), m_hisfeet=("His FEET are up.", "Deadpan, flat, deeply disappointed. Slow and dry."),
    # hook 2: this man is asleep
    m_asleep=("This man is asleep.", "Hushed and serious, like a wildlife documentary."), m_work=("He's also on his way to work.", "Deadpan, matter of fact, dry."), m_explain=("I can explain.", "Quick, guilty, awkward."),
    # hook 3: the lawyer in your head
    m_lawyer=("There's a small lawyer in your head.", "Low, confidential, like telling a friend a dark secret."), m_before=("He wakes up before you do.", "Low, confidential, ominous, slow."), m_beat=("I wanted to beat him. So I built my own.", "Determined, a bit proud."),
    # the problem and the plan
    m_dennis=("This is Dennis. He's an AI.", "Proud, cheerful, introducing a new employee."), m_either=("He can't either.", "Flat, disappointed, dry."), m_job=("The job is simple.", "Determined, brisk, like a coach before a match."), m_all1=("All of him.", "Firm, slow, strict."), m_through=("Through that door.", "Firm, strict."), m_nine1=("Before nine.", "Firm, strict, final."),
    m_rl=("This is reinforcement learning.", "Casual, confident, like a sports commentator."), m_tries=("He tries things. What pays, he does again.", "Casual, confident, quick."), m_try=("He does have to TRY things.", "Deadpan, dry, running out of patience."),
    # rule one, two, three
    m_small=("Okay. Small steps.", "Encouraging, patient, as if to a small child."), m_point=("One point for every foot on the floor.", "Encouraging, businesslike, clear."),
    m_no=("No. ALL of you. Out of the bed.", "Firm, annoyed, strict."), m_zero=("Zero! He's out! He's out of b-", "Very excited, fast, nearly shouting, cut off in the middle of the last word."), m_name=("Dennis.", "Flat, very disappointed, slow."), m_floor=("That's the floor.", "Deadpan, flat, tired."),
    m_door=("The DOOR, Dennis! Points for the DOOR!", "Desperate, shouting, losing his mind."), m_fall=("And if you fall over, you start again!", "Desperate, shouting, strict."), m_walk=("He's walking.", "Whispering, amazed, trying not to wake anybody."), m_walk2=("He's WALKING!", "Whispering with huge joy, close to tears."),
    m_what=("What is that.", "Flat, worried, slow, dreading the answer."), m_fit=("It won't fit, Dennis.", "Calm, worried, gentle warning."), m_okay=("Okay.", "Long tired sigh, giving up."), m_ninety=("Ninety-one percent of him is out.", "Tired, trying to stay positive."), m_ninep=("The other nine percent is asleep.", "Deadpan, defeated."),
    # the offer
    m_fine=("Fine! FOUR times the points!", "Desperate, shouting, at the end of his rope."), m_three=("He's three hundredths of a second faster.", "Quiet, empty, completely defeated."),
    # my mother
    m_ohno=("Oh no.", "Terrified whisper."), m_stand=("He didn't even stand up.", "Stunned, quiet, slow."), m_pay=("What did you PAY him?", "Amazed, urgent, really wants to know."), m_kept=("I kept making the door better.", "Quiet, honest, tired, thinking aloud."), m_she=("She just made the bed worse.", "Quiet, honest, full of admiration."),
    m_working=("I'm working.", "Small guilty voice, obviously lying."), m_imup=("I'm up! I'm up!", "Panicking, shouting, terrified."))
LAWYER = "A calm, very expensive British lawyer in his fifties. Deep, smooth, quiet and unhurried, speaking close to the microphone, extremely pleased with himself. He pauses to calculate after every question. He says 'Lovely' with deep private satisfaction, and in the last two sentences he is suddenly terrified, in a tiny voice."
BRAIN = "Two feet. On the floor. And how much of the bed can we keep? ... Most of it. ... Lovely.\nAnd how much of the bed can we keep? ... None. ... Is there anything else... flat?\nTo the door. Without falling. And how much of the bed can we keep? ... Oh. ... It has wheels.\nFour times. Wonderful. And how much of the bed can we keep? ... The same. ... Lovely.\nSeven o'clock. ... Objection.\nAnd how much of the bed can we k- ... None. ... None of the bed."
OTHERS = dict(
    mum=("It's almost noon.\n\nPay?\n\nAnd you?", "A mother in her late fifties, speaking very softly and sweetly, dangerously calm, in a warm low voice that makes everyone nervous. Slow, with a long silence between the sentences. 'Pay?' is honestly confused. 'And you?' is slow and threatening."),
    scared=("None... None of the bed.", "A posh British lawyer in his fifties with a deep voice, who has just seen something terrifying. He whispers in a tiny, trembling, high, breathless voice, close to tears, swallowing hard between the words."),
    mm1=("Mm-hm.", "A man who is fast asleep, mumbling happily into his pillow. Low, breathy, content."), mm2=("Mmmm-hm.", "A man who is fast asleep, deeply content, a long low hum through his nose, almost a snore."))

if __name__ == "__main__":
    import numpy as np, soundfile as sf, torch; from qwen_tts import Qwen3TTSModel
    models, out, who = sys.argv[1:4]; os.makedirs(out, exist_ok=True); torch.set_num_threads(4); load = lambda n: Qwen3TTSModel.from_pretrained(f"{models}/Qwen3-TTS-12Hz-1.7B-{n}", device_map="cpu", dtype=getattr(torch, os.environ.get("KIND", "float32"))); TAKES = int(os.environ.get("TAKES", 3)); first = int(os.environ.get("FIRST", 0)); BATCH = int(os.environ.get("BATCH", 4)); t0 = time.time(); most = lambda B: int(12.5 * (3 + .14 * max(len(b[2]) for b in B)))      # 12.5 steps make a second of sound; without a limit a take can go on forever
    if who == "me": J = [(n, k, *ME[n]) for n in sys.argv[4:] or ME for k in range(first, first + TAKES)]; m = load("CustomVoice"); go = lambda B: m.generate_custom_voice(text=[b[2] for b in B], language=["English"] * len(B), speaker=["ryan"] * len(B), instruct=[b[3] for b in B], max_new_tokens=most(B))
    else: J = [("brain", k, BRAIN, LAWYER) for k in range(first, first + TAKES)] if who == "brain" else [(n, k, *OTHERS[n]) for n in sys.argv[4:] or OTHERS for k in range(first, first + TAKES)]; m = load("VoiceDesign"); go = lambda B: m.generate_voice_design(text=[b[2] for b in B], language=["English"] * len(B), instruct=[b[3] for b in B], max_new_tokens=most(B))
    J.sort(key=lambda j: len(j[2]))                                          # lines of one length together: a batch is as slow as its longest line
    for i in range(0, len(J), BATCH):
        torch.manual_seed(1000 * first + i); W, sr = go(J[i:i + BATCH]); [sf.write(f"{out}/{n}_{k}.wav", w, sr) for (n, k, *_), w in zip(J[i:i + BATCH], W)]; print(f"{min(i + BATCH, len(J))}/{len(J)} after {time.time() - t0:.0f} s", flush=True)
    print("ALL DONE", who)
