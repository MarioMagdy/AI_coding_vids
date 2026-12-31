# Finished videos (narrator's voice in the first seven: elevenlabs.io)

| File | What it is | Length |
| --- | --- | --- |
| `long_ai_crosses_a_street_in_cairo.mp4` | The long video for YouTube, full quality, 1920x1080 | 4:27 |
| `roblox_nobody_crosses_this_road.mp4` | The Roblox short, 1080x1920 | 1:30 |
| `part_1.mp4` to `part_5.mp4` | The five shorts cut from the story, 1080x1920 | 0:33 to 0:50 |

**In Egyptian Arabic**, to test on the Mario channel. New jokes, not a translation, and everything on the screen in Arabic. **Do not post it yet:** the owner finds the AI voice bad and plans to record the narrator. The model is for non-commercial use only anyway:

| File | What it is | Length |
| --- | --- | --- |
| `long_ai_crosses_a_street_in_cairo_egyptian.mp4` | The long street film, 1920x1080. With captions to upload (`.srt`) and a thumbnail (`.jpg`) of the same name | 4:17 |

**Four extra shorts, ready to post as they are** (1080x1920, free voice, no ElevenLabs):

| File | What it is | Length |
| --- | --- | --- |
| `pick_a_hamada.mp4` | Six Hamadas race for one bowl of koshary | 0:31 |
| `how_many_lanes.mp4` | One lane, three, five, eight, ten | 0:43 |
| `on_his_phone.mp4` | The same AI, now looking at his phone | 0:35 |
| `ten_days_of_practice.mp4` | What each day of practice changes | 0:35 |

**The full videos of the new series, "Technically, it worked"** (1080x1920):

| File | World | The idea | Length |
| --- | --- | --- | --- |
| `dennis_brought_the_bed.mp4` | A bedroom, a hallway, and a lawyer's office inside a head | **The newest.** I can't get out of bed, so I train an AI to do it. All of him, through the door, before nine. He brings the bed (reinforcement learning: a better reward against a better penalty). Script: `worlds/bed/SCRIPT.md` | 2:50 |
| `dennis_hook_2_asleep.mp4` | The same | The same film with another opening: "This man is asleep. He's also on his way to work." Shows the best picture first, and so gives it away | 2:52 |
| `dennis_hook_3_lawyer.mp4` | The same | The same film with another opening: "There's a small lawyer in your head." | 2:52 |
| `gerald_works_for_tips_v2.mp4` | A restaurant, real-looking people | One customer, one plate, and an AI waiter who does exactly what he is paid for (reinforcement learning). With a plot, and three looks inside his head. Goes out first. With subtitles to upload in English and Egyptian Arabic (`.srt`), and a cover for TikTok (`gerald_cover.jpg`). Script: `worlds/waiter/SCRIPT_2.md` | 2:24 |
| `gerald_works_for_tips.mp4` | The same | Version 1. The owner would keep watching, but missed a plot and an idea at the end. Script: `worlds/waiter/SCRIPT.md` | 1:35 |

Dennis's voices are open source (Qwen3-TTS, Apache 2.0): no credit in the title needed, and it may earn money. Gerald's voices are from elevenlabs.io, on the free plan: the title has to contain "elevenlabs.io", and no commercial use.

**Tests for the new series**. They do not pass [RULES.md](../RULES.md) yet, so do not post them (1080x1920):

| File | World | The idea | Length |
| --- | --- | --- | --- |
| `dave_office_job.mp4` | A pixel-art office | You get what you measure (Q-learning) | 0:52 |
| `susan_never_bumps.mp4` | A 3D living room | An AI only knows what its sensors tell it (evolution) | 0:50 |
| `kevin_100_percent.mp4` | A school notebook | Test it on what it practiced, and you only test its memory (neural network) | 0:55 |
| `test_susan_rewritten.mp4` | The same living room | A 41 second test of the rules: same simulation, new script, a narrator who acts (elevenlabs.io) and a Susan who answers back. Made by `worlds/vacuum/denial.py` | 0:41 |
| `test_gerald_raw.mp4` | A restaurant, simple shapes | The silent simulation behind the next script: a waiter on one wheel who works for tips. Script: `worlds/waiter/SCRIPT.md` | 0:18 |
| `test_gerald_brain.mp4` | Inside Gerald's head | A first try at the looks inside for version 2, cut out of the film. On its own it isn't funny and makes no sense; version 2 has better ones. Voices: elevenlabs.io | 0:38 |
| `test_gerald_bow.mp4` | A restaurant at night, real-looking people | The bow scene of "Gerald works for tips", made first as a test of the look: he is paid to bow, so he puts his face on the table and leaves it there. Voices: elevenlabs.io | 0:35 |
| `test_bed_raw.mp4` | A bedroom, simple shapes | The silent simulation behind the next script: a man who has to get out of bed, and brings the bed. 1080x560. Script: `worlds/bed/SCRIPT.md` | 0:27 |

The cats and dogs in Kevin's exam come from Google's Quick, Draw! dataset (CC BY 4.0). Say so in the description when you post it.

To save one on github.com: open the file and press the download button ("Download raw file").

The videos are kept in Git LFS, and a normal clone does not download them. To get them with git: `git lfs pull -I "videos/*" -X ""`

The narrator of the first seven videos was made on ElevenLabs' free plan: the credit has to stay in the title, and no commercial use. The simulator's computer voice, in the Roblox short, the four extra shorts and the new series, is Kokoro (open source, Apache 2.0).

## For the new channel

`channel_banner.jpg` (2560x1440, the words stay inside the part that phones show) and `channel_picture.jpg` (800x800).
