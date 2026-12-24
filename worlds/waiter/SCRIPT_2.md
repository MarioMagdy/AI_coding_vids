# Gerald works for tips, version 2

**The problem:** Margaret is my only customer, and she is still waiting for her meatballs.
**The plan:** I can't teach a robot to be a waiter, but I can pay him for doing something right.
**The goal, from the first ten seconds to the last ten:** a meatball on Margaret's plate.
**The idea you leave with:** he does exactly what I pay for, never what I meant.

About 1:55. Not filmed yet: the owner says yes or no to this page first. Lines marked (new) still have to be recorded. Everything else exists already.

Two numbers stay on the screen the whole time: **Gerald's coins**, which go up and up, and **meatballs on her plate**, which stays at 0.

## The hook

**GERALD:** Good evening, mad-
*He falls flat on his face. One meatball rolls across the whole restaurant and stops at her feet.*
**ME:** The meatball made it.

## The problem

**ME:** This is Gerald. He's an AI. I built him because I have a problem. (new)
*Margaret, waiting, knife and fork in her hands.*
**ME:** That's Margaret. She's my only customer. She's been waiting for her meatballs since Tuesday. (new)
*Her empty plate. The counter appears: 0.*
**ME:** So, one goal. Meatballs. On that plate. (new)

## The plan

**ME:** I can't teach a robot to be a waiter. I have no idea how. But I can pay him. (new) Do something right, get a coin.
**LOOK INSIDE 1, five seconds.** *The training room. Twenty Geralds fall over. Each one gets a number: what he earned, compared with the average.*
**ME:** What paid more than usual, he does a bit more. What paid less, a bit less. That's the whole trick. It's called PPO.
**GERALD:** Does falling pay?
**ME:** No, Gerald.
**GERALD:** Ah.

## Tip 1: close

**ME:** First tip. One coin for every meatball that gets close to Margaret.
*He drops the lot and shovels it across the floor.*
**ME:** Yes! Good! He's going the right w- No. Gerald. Pick them up. GERALD!
**LOOK INSIDE 2, five seconds.** *The picture freezes into lines. What he feels goes in, what he does comes out, and his pay keeps climbing.*
**ME:** This is his brain. What he feels goes in. What he does comes out. Nobody told him about floors.
*On the screen: "close to Margaret: 1 coin. Not on the floor: I forgot to say."*
**GERALD:** Bon appétit.
**ME:** They're on the floor!
**GERALD:** They're close.
**MARGARET:** Have you got a longer one?
*Coins: 6. On her plate: 0.*

## Tip 2: stay up, and keep the food on the plate

*Falls. Falls. Falls. Then the good ride, in slow motion, with the choir.*
**ME:** He's doing it. Nobody breathe. GERALD!
**GERALD:** Madam.
**MARGARET:** Oh, he's lovely.
*He stands there, holding the food. Her fork comes closer. He doesn't move. Silence.*
**ME:** Gerald. Give her the food. (new)
**GERALD:** You pay me to keep it on the plate, sir. (new)
**ME:** ...Not THAT plate. (new)
*Coins: 8. On her plate: 0.*

## Tip 3: lean

**ME:** He only has to lean forward, and they'll roll onto hers. (new)
**GERALD:** How much is leaning? (new)
**ME:** I don't know. A coin a second?
*Long silence. He looks at the coins. He looks at the table. He smiles.*
*Out of the kitchen at full speed, face first into the table. Ding. Ding.*
**ME:** Very polite. You can get up now. ... Gerald.
**GERALD:** *(into the table)* Madam.
**MARGARET:** Is he all right, dear?
**ME:** He's on sixty coins a minute, Margaret. He is never getting up.
**LOOK INSIDE 3, seven seconds.** *The slam again, slowly, with a line that climbs as his face gets closer to the table.*
**ME:** This is how much he expects to earn. Watch what happens when his face gets close to the table. ... That's not a mistake. That's the best idea he's ever had.
*Six hours later. Night. A mountain of coins: 21,605. On her plate: 0.*

## Tip 4: what I actually want

**ME:** He never got it wrong. He did exactly what I paid for. Every time. (new)
**ME:** Last tip. One coin. Once. When a meatball is on HER plate. (new)
*He comes in. He stops. He tilts the plate. Four meatballs hit the floor. The fifth lands on her plate, rolls to one edge... to the other edge... and stays.*
*Ding. One coin. On her plate: 1.*
**ME:** *(whispering)* The meatball made it. (new)
*Silence. Margaret looks at the meatball. She looks at us.*
**MARGARET:** I ordered the soup. (new)
*Gerald's eyes move to the camera. Black. Crash.*

---

## What changed from version 1, and why

The owner watched version 1 (`videos/gerald_works_for_tips.mp4`) and said: high quality, a bit funny, but no plot and no idea at the end, and nothing about how the science works.

| Problem in version 1 | Now |
|---|---|
| Nobody says what I'm trying to do | The problem and the plan come right after the hook |
| The food arrives halfway, then a second goal starts ("he should bow") | One goal. Every tip is a new attempt at it, and the lean is how the food is supposed to roll onto her plate |
| It ends with a joke and no idea | He gets what I pay for, and in the end I finally pay for the right thing. Then it turns out I got the order wrong, too |
| The science is one sentence | Three looks inside, five to seven seconds each, drawn from his real networks |

## What is real

| Scene | What was rewarded | What he learned |
|---|---|---|
| Tip 1 | Distance from the meatballs to Margaret's plate | He pushes them along the floor |
| Tip 2 | Staying up, reaching the table, food on his own plate | About 1 run in 5 ends upright at the table with the food still in his hand |
| Tip 3 | The same, plus points for every moment he leans forward | In 95% of runs his face is on the table and stays there |
| Tip 4 | Points once, for a meatball lying on her plate | In 84% of 512 new runs at least one lies on her plate at the end, and he is still upright in 98%. Eight more minutes of training, starting from tip 2 |

The looks inside use the real numbers of the same recordings (`brain.py`):

- **1:** what each of twenty first tries earned, minus the average. That difference is what PPO learns from.
- **2:** the network that moves him. 51 things he feels, two layers of 128 neurons, 5 motors. The picture shows the nine busiest neurons of each layer. "Nobody told him about floors" is about the pay: the rule only counts distance.
- **3:** PPO has a second network that guesses how much is still to come. It says 2.1 when he leaves the kitchen, climbs all the way, and peaks at 5.8 just before his face lands. Under the same rule, standing nicely at the table pays 1.6 points a second and his face on the table 3.0.

"Sixty coins a minute" and 21,605 are the story's prices. The points in the looks inside are the simulator's own.
