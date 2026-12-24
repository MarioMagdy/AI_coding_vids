# Gerald works for tips, version 2

**The problem:** Margaret is my only customer. She ordered meatballs on Tuesday. It's Thursday.
**The plan:** I can't teach a robot to be a waiter, but I can pay him.
**The goal, from the first twenty seconds to the last ten:** a meatball on Margaret's plate.
**The idea you leave with:** he never got it wrong. He did exactly what I paid for.

This is the script as it was filmed: `videos/gerald_works_for_tips_v2.mp4`, 2:24.

Two numbers stay on the screen: **on her plate**, which stays at 0 until ten seconds before the end, and **his tips**, which go up to 21,606.

## The hook

**GERALD:** Good evening, mad-
*He falls flat on his face. One meatball rolls across the whole restaurant and stops at her feet.*
**ME:** The meatball made it.

## The problem

**ME:** This is Gerald. He's an AI, he's my new waiter, and this... is my problem.
*Margaret. She smiles at us, full of hope.*
**ME:** Margaret. My only customer. She ordered meatballs on Tuesday.
*She looks at the kitchen. She looks at her empty plate. Her stomach rumbles.*
**ME:** It's Thursday.
**ME:** So I need one thing. Meatballs. On that plate.

## The plan

**ME:** I can't teach a robot to be a waiter. But I can pay him.
**THE TRAINING ROOM.** *Twenty Geralds fall over. The picture freezes on two of them.*
**ME:** This is reinforcement learning. This one fell on his face. Plus three. This one fell on his back. Minus four.
**GERALD:** Does falling pay?
**ME:** No, Gerald. ...Well. On your face. A bit.
**GERALD:** Aah.

## Tip 1: close

**ME:** One coin for every meatball that gets close to Margaret.
*He drops the lot and shovels it across the floor.*
**ME:** Yes! Good! He's going the right w- No. Pick them up. Why is he DOING that?
**INSIDE GERALD'S HEAD.** *Restaurant music. His real network, thinking.*
**GERALD, calm:** Am I lying on the floor? Yes. Does that cost me anything? No. Splendid.
*Ding. Ding. Ding. Ding. Ding.*
**GERALD:** Bon appétit.
**ME:** They're on the floor!
**GERALD:** They're close.
**MARGARET:** Have you got a longer one?

## Tip 2: stay up, and keep the food on the plate

*Three falls. Then the good ride, in slow motion, with a choir.*
**ME:** He's doing it. Nobody breathe. GERALD!
**GERALD:** Madam.
**MARGARET:** Oh, he's lovely.
*Her fork comes closer. He doesn't move.*
**ME:** Gerald. Give her the food.
**GERALD:** You are paying me to keep it on the plate, sir.
**ME:** Not THAT plate.

## Tip 3: lean

**ME:** Okay. He leans forward, and they roll onto hers. Easy.
**GERALD:** How much is leaning?
**ME:** I don't know. A coin a second?
*He looks at the coins. He looks at the table. He smiles at us.*
*Out of the kitchen, face first into the table.*
**ME:** Very polite. You can get up now. ... Gerald.
**GERALD:** *(into the table)* Madam.
**MARGARET:** Is he all right, dear?
**ME:** He's on sixty coins a minute, Margaret. He is never getting up.
**INSIDE GERALD'S HEAD.** *The slam again, slowly. The table starts to glow. The choir is back.*
**GERALD, doing his accounts:** Standing nicely: half a coin. Face on the table... a whole coin.
*Six hours later. Night. A mountain of coins. On her plate: 0.*
**ME:** That's the best idea he's ever had.

## Tip 4: what I actually want

**ME:** He never got it wrong. *(Gerald's eye opens.)* He did exactly what I paid for.
**ME:** Last tip. One coin. ONE. For a meatball on HER plate.
**ME:** *(whispering)* Come on. Come on.
*A meatball rolls over her plate and off the table.*
**ME:** No.
*The next one stays on. It rolls to one edge. To the other edge.*
**ME:** *(as if to a dog)* Stay. Stay. Staaay.
*Ding. On her plate: 1.*
**ME:** *(close to tears)* The meatball... made it.
**MARGARET:** I ordered the soup.
*Gerald looks at the plate. At her. At us.*
**GERALD:** How much is soup?
*Black. Crash.*

---

## What the owner said, and what changed

| Said | Now |
|---|---|
| Version 1: no plot, and no idea at the end | The problem and the plan come right after the hook, and every tip is a new try at the same goal |
| The food arrives halfway, then a second goal starts | It arrives ten seconds before the end |
| Nothing about how the science works | Three looks: the training room, his network, what he expects to earn |
| The looks alone, cut out of the film: not that funny | Gerald talks in them now, instead of me explaining. And they are back in the film |

## What is real

| Scene | What was rewarded | What he learned |
|---|---|---|
| Tip 1 | Distance from the meatballs to Margaret's plate | He pushes them along the floor |
| Tip 2 | Staying up, reaching the table, food on his own plate | About 1 run in 5 ends upright at the table with the food still in his hand |
| Tip 3 | The same, plus points for every moment he leans forward | In 95% of runs his face is on the table and stays there |
| Tip 4 | Points once, for a meatball lying on her plate | In 84% of 512 new runs at least one lies on her plate at the end, and he is still upright in 98%. Eight more minutes of training, starting from tip 2 |

The looks use the real numbers of the same recordings (`brain.py`):

- **The training room:** two of twenty first tries. The numbers are what each one earned, compared with the average of the twenty (3.3 and -3.9, rounded). That difference is what PPO learns from.
- **His network:** 51 things he feels, two layers of 128 neurons, 5 motors. The picture shows the nine busiest neurons of each layer. That lying on the floor costs him nothing is true: the rule only counts distance.
- **What he expects to earn:** PPO has a second network that guesses how much is still to come. The line and the bar are its real guesses during that slam. "Half a coin" and "a whole coin" are 1.6 and 3.0 points a second under the same rule, in the story's currency.

The try numbers count tries of six seconds: 82 in every round of training.

Not from the simulation: the voices, the coins, the days of the week, everything Margaret does, Gerald's face and words, the night and the soup.
