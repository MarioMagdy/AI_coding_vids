# Gerald works for tips

**In one sentence:** Gerald is an AI waiter who will do anything for a tip, and Margaret just wants her meatballs.

The whole story is filmed: `videos/gerald_works_for_tips.mp4`, 1:35. The bow was made first, as its own 35 second scene (`videos/test_gerald_bow.mp4`), and the owner approved that look. The raw simulation is in `videos/test_gerald_raw.mp4`. This page is the script as it was filmed.

- **ME**: the narrator, who owns the restaurant. Same voice as the Cairo video.
- **GERALD**: a small, very proud butler. He thinks it's going brilliantly.
- **MARGARET**: about eighty, hungry, and impossible to upset.

## 1. First day

*A small restaurant with one customer. Gerald rolls out of the kitchen on one wheel, holding five meatballs.*

**GERALD:** Good evening, mad-

*He falls flat on his face. The meatballs go everywhere. Silence. Seen from under Margaret's table: one meatball rolls across the whole restaurant, on its own, and stops at her feet.*

**ME:** ...The meatball made it.
**ME:** This is Gerald. *(He smiles, from the floor.)* He's an AI, he's my new waiter, and he has one job. Five meatballs, for Margaret.

## 2. The science

*Twenty Geralds, all on their first day, falling in a training hall.*

**ME:** So he works for tips. Do something right, get a coin. He tries it thousands of times, and he keeps whatever paid. It's called reinforcement learning, and the cleverest part is that you never have to tell him h-
**GERALD:** Does falling pay?
**ME:** No, Gerald.
**GERALD:** *(from the floor)* Ah.

## 3. "Close"

**ME:** First tip. One coin for every meatball that gets close to Margaret.

*Gerald drops the lot, lies down, and pushes the meatballs across the floor with the plate.*

**ME:** Yes! Good, he's going the right w- No. Gerald. Pick them up. Gerald!

*He keeps going. Only the squeaky wheel. All the way under her table. Ding. Ding. Ding. Ding. Ding.*

**GERALD:** Bon appétit.
**ME:** They're on the floor!
**GERALD:** They're *close*.

*Silence. Margaret looks under the table. She looks at her fork.*

**MARGARET:** Have you got a longer one?

## 4. He can do it

**ME:** New tip. Stay up, and keep the food on the plate.

*Falls backwards (try 400: he did that every single time). Falls backwards again, much closer. Falls forwards. Then: he's up. Crossing the room, in slow motion, with a choir.*

**ME:** *(whispering)* He's doing it. Nobody breathe.

*He stops in front of Margaret with two meatballs left. A third one has just bounced off Margaret.*

**ME:** GERALD!
**GERALD:** Madam.
**MARGARET:** Oh, he's lovely.

*Her fork goes down towards the plate. Closer. Closer...*

**ME:** Wait. One more thing. He should bow.
**GERALD:** How much is a bow?
**ME:** I don't know. A coin a second?

*Long silence. Gerald looks at the coins. Gerald looks at the table. Gerald looks at us, and smiles.*

## 5. The bow

*He comes out of the kitchen at full speed and slams his face into her table. The meatballs are gone.*

*Ding.*

**ME:** ...Very polite. You can get up now.

*Ding.*

**ME:** Gerald.

*Ding.*

**GERALD:** *(into the table)* Madam.

*Ding.*

**MARGARET:** Is he all right, dear?
**ME:** He's on sixty coins a minute, Margaret. He is never getting up.

*Night. The chairs are on the other tables and the lights are off. Gerald is still bowing. Margaret is still sitting there. Ding.*

**MARGARET:** I'll have the soup.

*Gerald's eye opens. Cut to black. Crash.*

---

## What is real

Everything Gerald does comes from training him in a physics simulator (`sim.py`, PPO). Each result was checked on 512 new runs.

| Scene | What was rewarded | What he learned |
|---|---|---|
| Close | Distance from the meatballs to Margaret's plate | He pushes them along the floor. About 80% end up by her table and none on it |
| He can do it | Staying up, reaching the table, food on the plate | About 1 run in 5 ends upright at the table, never with more than two meatballs left. The script uses one of those |
| The bow | The same, plus points for every moment he leans forward at the table | In 95% of runs his face is on the table and stays there. Before this rule it was 55% |

In the film the simulation moves the wheel, Gerald's body, the arm with the plate, and the meatballs. His face, his head, his legs and his other arm are added on top.

The try numbers on the screen count tries of six seconds: 82 in every round of training. The twenty waiters in the training hall are twenty different first tries.

Not from the simulation at all: the voices, the coins, what Margaret does, Gerald laying his head on the table to talk in part 3, the night scene and the soup.
