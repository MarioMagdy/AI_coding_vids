"""Cuts the Egyptian Gerald: python finish_eg.py <work folder> <out.mp4> [--sheet picture.png <second> ...]      Same pictures and same sound as finish_two.py; every word drawn on them is Arabic.

The work folder holds story_eg/story_two.json (two_eg.py). Rows with a label on one side and an answer on the other are mirrored, because Arabic is read from the right."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import arabic as A
SRC = open(HERE + "/finish_two.py").read().replace("/story_two/story_two.json", "/story_eg/story_two.json").replace("/sound_two.wav", "/sound_eg.wav").replace('small("his tips"', 'small("البقشيش"').replace('small("on her plate"', 'small("في طبقها"').replace('s = f"{n:,}"', 's = A.digits(f"{n:,}")').replace("words(d, str(n)", "words(d, A.digits(n)").replace('tip = l.startswith("tip")', 'tip = l.startswith("بقشيش")')
exec(compile(SRC.replace("import finish as F, brain as B", "import finish as F, brain as B; A.install(F, B, work)"), HERE + "/finish_two.py", "exec"))
