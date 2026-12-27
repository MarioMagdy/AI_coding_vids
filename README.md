# AI coding videos

**Read [RULES.md](RULES.md) first.** It says what every video has to get right, and in which order the work is done.

Small AI experiments that are meant to be fun to watch. First one: **Hamada, an AI, learns to cross the street in Cairo.**

The training is real and it is filmed. Hamada learns with reinforcement learning (PPO) inside a physics engine (MuJoCo),
and a "tape" writes down what the practicing crowd does at chosen batches, from the very first attempt to the last.
The video replays those tapes. Scenery, camera, faces, captions, sound and narrator are added on top.

## How it works

| Step | File | What it does |
|---|---|---|
| Body | `sim/hamada.py` | An egg with six leg motors. The arms have none; they just flap. |
| Lessons | `sim/walk.py`, `sim/cross.py` | Walking, then traffic. `RULES` holds each set of rewards, including the ones that went wrong. |
| Trainer | `sim/ppo.py` | The learning algorithm. |
| Filmed training | `sim/live.py` | Runs the lessons in full physics and records batches as they happen. |
| Finding the jokes | `sim/scout.py` | Lists who got hit by what, who crossed and who refused to move on a tape. |
| Developing the film | `sim/film.py` | Turns a tape into something the renderer can play. When a car hits him his motors switch off and he flies. |
| Script | `episodes/cairo_lines.py` | Every spoken word. `\|` marks a cut so pauses can be timed. |
| Edit | `episodes/cairo.py`, `cairo_end.py` | The shots: camera, captions, what is said when. Also writes the subtitles (`.srt`). |
| Narrator | `render/voice.py` | Makes the spoken lines, or uses your own recordings. |
| Picture | `render/` | three.js: the street and everyone on it (`world.js`), the rooftop (`roof.js`), Hamada (`hamada.js`), camera and captions (`page.js`). |
| Sound | `render/sound.py` | Music and effects, all synthesised here, plus the narrator mixed on top. |

## Run it

```bash
pip install mujoco numpy scipy torch
cd render && npm install && cd ..
python sim/live.py walk runs/walk 9                                 # 9 minutes on 4 cores
python sim/live.py cross runs/fear fear 52 runs/walk/last.pt        # also: careful 52, nopave 40, final 250
python sim/film.py runs/fear/tape/it0042.npz out/data/fear_42.bin
python sim/scout.py out/data/fear_42.bin
python episodes/cairo.py out && node render/render.mjs out/cairo.json out/seg && python render/sound.py out/cairo.json out/sound.wav
render/build.sh out/cairo.json out/seg out/sound.wav out/final.mp4
```

`render.mjs` needs Playwright with Chromium. Add `--still 1,2.5` to render single frames instead of video.
The trained brains of episode 1 are in `brains/`. `sim/exam.py` tests one on streets it has never seen.
Training is not exactly repeatable, so a new run gives new tapes, and the edit has to be pointed at new moments.
`sim/pack.py` stores the tapes, voice and edit of a finished episode in one archive, so it can be re-cut later.

## What is real and what is not

- Real: every step, fall, hesitation and decision of every Hamada, the batch numbers, and the scores on screen.
- Practice time is added up over all copies: walking took about nine minutes on the clock and 82 hours of practice.
- The percentage on screen is for all 24 practice streets, from one lane to five. The five-lane street is much harder:
  on 24 new five-lane streets the final brain finished 491 of 2,221 attempts, about 1 in 5. The finale shows the best of those streets, where 28 of 32 made it on their first try.
- The overview of batch 1 was filmed separately with the same untrained brain.
- A crowd shares one brain and one street, which is why it often moves as a pack.
- Exaggerated on purpose: how high he flies when he is hit.
- Added by hand: the scenery, the café, the judges, the sheep, the cat (and its walk), the eyes, the camera and the captions.
- Also staged: standing at the koshary counter, turning back to the road, and the last steps of those who walk into the café.

## Shorts

`episodes/parts.py` turns the episode into five shorts (1080x1920, 33 to 50 seconds). Each one stands on its own and opens with the story, never with
"Part 4": this is Hamada, he wants koshary, there is one small problem, and "Okay, first try!" with cars hitting everybody, sped up. Only then come the title and a
small part number, with a line that makes people curious about an earlier part. After that: one problem, one payoff, and a look at the next part.
Set-up lines are spoken 25% faster than in the long video. Punchlines and the silence around them are left almost alone.

### Four extra shorts, no narrator needed

`episodes/extra.py` makes four shorts that each ask the trained brain one new question. The simulator does the talking (`episodes/extra_lines.py`, voiced by `episodes/computer_voice.py`
with Kokoro, which is free to use). `sim/stage.py` runs the tests: 24 new streets at a time, 32 Hamadas on each, and only everybody's first attempt counts.
Every percentage is out of 1,536 Hamadas on 48 streets (seeds 21 and 22). One street is filmed, chosen because it shows a typical result or a good story.

| Short | Question | Answer |
|---|---|---|
| `lanes` | He practiced on up to five lanes. What about more? | 1 lane 83%, 3 lanes 53%, 5 lanes 25%, 8 lanes 3%, 10 lanes 2% |
| `pick` | Six of him, one brain, one street: who makes it? | One of the six. The runner who started 86 cm from the winner was hit by a bus |
| `days` | How much does practice help? | 0%, 3%, 12% and 21% after 0, 1, 2 and 3 days. After ten days: 25% |
| `phone` | What if his brain is told that there is no traffic? | 7% instead of 25% |

A "day" is a day of practice added up over all 768 copies; one batch is about an hour. The six runners were picked from the 32 on that street so that they go out one by one.
The phone, the text messages, the closed sign and the scenes at the koshary counter are staged.

```bash
python sim/stage.py runs/extra l10 brains/cross_final.pt brains/walk.pt --lanes 10 --streets 24 --seed 21 --seconds 50 --film 2
python sim/film.py runs/extra/tape/l10_2.npz out/data/x_l10_2.bin
python episodes/computer_voice.py <kokoro files> out/ex extra_lines && python episodes/extra.py out lanes
```

`episodes/reels.py` holds an earlier attempt, cut from the long video without that structure. They were hard to follow on their own; `parts.py` still uses its camera setups.

## A new world each time: "Technically, it worked"

The main series is not about one character. Every video gives an AI one simple job in a new world, with its own look and its own way of learning, and the AI finds the worst answer that still counts. Each world lives in its own folder in `worlds/`.

**`worlds/office`: Dave has an office job.** Pixel art, drawn on a 216 x 384 canvas. Dave learns with Q-learning and his whole brain is one small table: how close the footsteps are, whether they come closer, and what he is doing now.

```bash
python worlds/office/learn.py out/office.json                              # 6 seconds: 30 days under rule 1, 12 days under rule 2
python episodes/computer_voice.py <kokoro folder> out/vo office_lines
python worlds/office/film.py out/office.json out/vo out/dave.mp4           # 30 seconds
```

What is real: every visit, nap and phone in the picture comes from those days, and so do the numbers. Rule 1 ("don't get caught doing nothing"): caught 248 times on day 1, never from day 19 on, 56 minutes of work in the 8 hours of day 19. On day 1 half of what he does is a random try, and he tries less at random every day; that is part of why he gets caught less. Nobody told him to swap the nap for the phone when he hears distant footsteps: waking up takes 2 seconds, and he learned to allow for that. Rule 2 ("one point for every key"): after 2 minutes and 52 seconds he prefers his face on the keyboard, and on day 12 he holds the keys down all day (864,000 key presses, no work). What is not real: the boss walks past about 250 times a day, and the thumbs up is only a drawing.

**`worlds/waiter`: Gerald works for tips.** Gerald rides on one wheel in MuJoCo and learns with PPO. His real recordings then move a MakeHuman character in a restaurant drawn with Blender. [The script](worlds/waiter/SCRIPT.md), [how it is made](worlds/waiter/README.md).

**`worlds/vacuum`: Susan never bumps into things.** A soft 3D living room (three.js). Susan is a robot vacuum and learns by evolution: a hundred copies, the best ten are kept and copied with small random changes, twenty times over.

```bash
python worlds/vacuum/learn.py out/vac                                      # 45 seconds; writes film.json and the two swarms
python episodes/computer_voice.py <kokoro folder> out/vv vacuum_lines
node worlds/vacuum/film.mjs out/vac out/vv out/susan --jobs 4              # silent film in four parts, plus cues.json
# join the parts with ffmpeg into out/susan/silent.mp4, then:
python worlds/vacuum/noises.py out/susan/cues.json out/vv out/susan/silent.mp4 out/susan.mp4
```

What is real: cleaning gives points, and every bump she feels costs 3 (and a little more for as long as she keeps pushing). Her bumper is at the front only. In generation 1 the hundred vacuums feel 1,811 bumps in two minutes, and 46 of them drive backwards. In generation 3 they feel 96, and all 100 drive backwards. They still hit things 2,245 times. The best one of generation 20 feels 0 bumps in two minutes and hits something 34 times. With a bumper all the way round, twenty more generations teach her to drive one small circle: she cleans 16% of the floor and knocks over one tower of blocks at the start. The same two things happened with all four random seeds I tried. What is not real: the cat riding on her at the end. Inspired by [a post by smingleigh](https://twitter.com/smingleigh/status/1060325665671692288), whose real Roomba also began to drive backwards.

**`worlds/exam`: Kevin got 100% on the exam.** A school notebook, drawn with [rough.js](https://roughjs.com). Kevin is a small neural network (784 pixels, 24 neurons, one answer) that has to say whether a doodle is a cat or a dog. The doodles are real ones from Google's [Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset) dataset (CC BY 4.0).

```bash
# get cat.ndjson and dog.ndjson first; the command is at the top of learn.py
python worlds/exam/learn.py out/doodles out/exam.json                      # a few seconds; add --explore for the thirty other exams
python episodes/computer_voice.py <kokoro folder> out/vk exam_lines
node worlds/film.mjs exam out/exam.json out/vk out/kevin --jobs 4          # 35 seconds
# join the parts with ffmpeg into out/kevin/silent.mp4, then:
python worlds/exam/noises.py out/kevin/cues.json out/vk out/kevin/silent.mp4 out/kevin.mp4
```

What is real: he starts with 11 of 20, has all 20 right from try 17 on, and practices up to try 300. On 2,000 new doodles he then gets 53.3%. Twenty Kevins with different random starts average 53.6% (48% to 61%). When coin flips write the answers, he still reaches 100%, on try 23, and so do nineteen others; on new doodles that Kevin gets 50.8%. He really is 97% sure that the vet's patient is a cat. What I chose: the twenty exam doodles are easy to recognise, and the patient is one of his most confident mistakes. With random exam doodles and shorter or longer practice, thirty other Kevins averaged 55% to 61%. The cure is more drawings: with 16,000 to practice on, he no longer gets 100% (88%), but gets 82% on new ones.

`worlds/film.mjs` and `worlds/mixer.py` are shared: a new world needs only its own `page.js` and `noises.py`.

## Roblox

`roblox/` is the same experiment as a Roblox game that trains live. `blender/` makes the Roblox-style pictures: Roblox's official avatar, dressed as Hamada,
in the same Cairo street with real textures and light. The first story, "Nobody Crosses This Road", is written in `episodes/nobody_crosses.py` and filmed
in `blender/nobody_crosses.py`. Its "science break" shows the real training inside a simulator window (`render/lab.js`), explained by a free computer voice (`episodes/computer_voice.py`). What the popular Roblox shorts do, and the next stories: `episodes/roblox_plan.md`.

## In Egyptian Arabic

The same pictures, new words: jokes for people who cross that road every day, not a translation. `episodes/cairo_lines_eg.py` is the script of the long
film, `worlds/waiter/two_eg.py` the one of Gerald (he only speaks formal Arabic, like the butler of an old dubbed film, and works for baksheesh).
The screen is Arabic too: right to left, Arabic digits, and crashes that say "معلش!".

**The owner doesn't like this AI voice** and plans to record the narrator themselves. One long phone recording is enough, with stumbles and repeats:

```bash
python episodes/own_voice.py hamada picked faster-whisper-large-v3-turbo recording.m4a              # finds every line, keeps the last good try
python episodes/pack_eg.py picked out/voice as-is && python episodes/cairo_eg.py out                # the film follows their timing
```

The AI voices, still useful as a stand-in: they are made on this computer with [VoiceTuT-TTS](https://huggingface.co/mohammedaly22/VoiceTut-TTS), a fine-tune of OmniVoice on Egyptian speech. **Its base
weights are for non-commercial use only**, so these films are for trying out; record the lines again before one of them earns money. The speakers are
nobody: they were made from a description (`episodes/speakers_eg/`).

```bash
for k in 1 2 3; do python episodes/voices_eg.py hamada OmniVoice voicetut-model takes $k; done      # or: gerald
python episodes/pick_eg.py hamada takes picked faster-whisper-large-v3-turbo                        # cuts the phrases, keeps the best take
```

The chosen recordings are saved in `episodes/saved_eg/`, so `picked` can also be one of the folders in there.

The long film. `out` holds `data/` and `final.log` of the English one, and `voice/a_ramses.mp3`:

```bash
python episodes/pack_eg.py picked out/voice && python episodes/cairo_eg.py out                      # then render.mjs, sound.py and build.sh as above
```

Gerald. `work` is the folder of the English version 2, with all its frames:

```bash
python worlds/waiter/two_eg.py picked work/story_eg && python worlds/waiter/finish_eg.py work gerald_eg.mp4
```

## Voice

The narrator in episode 1 was made with elevenlabs.io on a free plan. That plan does not allow commercial use, so record the lines yourself
or remake them on a paid plan before monetising. The audio files are not in this repo.
