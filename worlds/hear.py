"""Writes down what a listener would hear, to find lines nobody can understand: python hear.py film.mp4 [voice.mp3 ...]      needs faster-whisper and ffmpeg"""
import subprocess, sys, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=2)
for f in sys.argv[1:]:
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    print("---", f.split("/")[-1], " ".join(x.text.strip() for x in m.transcribe(a, beam_size=2)[0]))
