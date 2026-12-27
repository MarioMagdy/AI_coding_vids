"""Makes somebody's own recording clearer and louder: python clear_voice.py <in folder> <out folder>      every .wav keeps its name and its length

Less boom, more consonants, sharp s tamed, loud and quiet closer together, and every phrase as loud as the English narrator (-17 dB); the shouted ones a bit louder still. Set by comparing the tone of both voices, band by band."""
import glob, os, subprocess, sys
import numpy as np, soundfile as sf
from voices_eg import LOUD
F = ("aresample=48000,highpass=f=85,equalizer=f=210:t=q:w=1:g=-4,equalizer=f=420:t=q:w=1.2:g=-1,equalizer=f=1900:t=q:w=1:g=1.5,equalizer=f=3400:t=q:w=.9:g=4.5,treble=g=1.5:f=8000,deesser=i=0.35:m=0.5:f=0.5,"
     "acompressor=threshold=0.05:ratio=4:attack=4:release=90:knee=4,acompressor=threshold=0.15:ratio=6:attack=1:release=50")
SR = 48000; os.makedirs(sys.argv[2], exist_ok=True)
for f in sorted(glob.glob(sys.argv[1] + "/*.wav")):
    id = os.path.basename(f)[:-4]; x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", F, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    e = np.sqrt(np.mean(x[:len(x) // 960 * 960].reshape(-1, 960) ** 2, 1)); e = e[e > e.max() * .05]; x = x * 10 ** ((-17 + 2 * (id in LOUD)) / 20) / np.sqrt(np.mean(e ** 2))
    k = .55; a = np.abs(x); x = np.where(a > k, np.sign(x) * (k + (.92 - k) * np.tanh((a - k) / (.92 - k))), x); sf.write(f"{sys.argv[2]}/{id}.wav", x, SR)      # only the tops are rounded off
