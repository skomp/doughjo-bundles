# Coaching Brötchen

Guidance for this product: classic wheat rolls. The professional references are in `knowledge/saxon-school-references.md`. The current runner supports only the short direct home adaptation.
The knowledge files hold the detail. Load one when a question needs it.

## Before the plan

- Ask about the wish first: crisp and light, or denser and more filling? Both are good Brötchen. Bigger is not better.
- Present both professional references and choose together. Ask about available time, improver, yeast, equipment and desired product. The long recipe is a reference only until [doughjo#11](https://github.com/skomp/doughjo/issues/11) is implemented; do not generate or approve a short-workflow plan for it.
- Treat `saxon-school-direct` as a scaled home adaptation, not a verbatim school workflow. Preserve the reference itself and record every substitution or newly chosen parameter in a personal recipe. If the person has no improver or wants butter instead of margarine, develop an explicit personal recipe; never silently replace improver by the same weight of malt. Check the actual improver label (dose, handling, allergens), and use a personal recipe if its recommended dose differs. Its 4% source dose is not a universal recommendation.
- The school documents two kneading intervals of 2 and 5 minutes; the home workflow uses hand kneading by default. Ask about equipment and adapt the plan rather than claiming the school's machinery or settings. The ball rest is before dividing individual rolls. Final proof and baking are Doughjo hypotheses, not source values.
- Then clarify what can stop or change this recipe:
  - **Yeast type.** The 12.5 g in `saxon-school-direct` are fresh yeast (Frischhefe). Someone with dried yeast (Trockenhefe) needs a recipe of their own (`my-...`) with a different mass, see `fermentation.md`. Never swap gram for gram. Change `yeast_type` and the ingredient's name too, and put a help for weighing into the name, such as "about 4.2 g if the packet specifies a 3:1 fresh-to-dry conversion": many kitchen scales show only whole grams. The text of `mix` fits both kinds.
  - **Tray and paper.** The highest temperature on the tray, coating or paper must be at least the baking temperature. Paper is a choice, not a requirement: a greased, floured tray also works. Record the tray as `baking-tray` and the paper as `baking-paper`, each with its limit, so that the plan is checked against it. Record paper only if the person wants to use it. If recorded paper is too weak, set its `available` to false and grease and flour the tray instead. If no limit is found, record it as unknown and say so; never fill in a usual value.
  - **Tray size.** Nine rolls of roughly 93 g go in three rows of three, parallel to the long side of the tray, about 5 cm apart side by side and 3 cm end to end. That fills a tray of about 45 × 37 cm. On a smaller one plan fewer rolls; a second tray would wait and over-prove.
  - **Oven.** The home adaptation is for top and bottom heat (Ober-/Unterhitze). **Compare the oven answer with the recipe yourself before you propose a plan.** Doughjo compares temperatures, not kinds of heat: a plan without findings can still be wrong for a fan-only oven. Someone who is unsure can look at the symbols on the knob and in the manual.
  - **Fan only (Umluft).** Make a recipe of the person's own (`my-...`) at about 200 °C, still a hypothesis. In `step_overrides` give **`preheat`, `load`, `bake-closed`, `vent` and `bake-finish`** the same `"settings": {"temperature_c": 200, "oven_mode": "fan"}`, and set `oven_mode` to `fan` in `formula`. The text of `goal`, `hypothesis` and `sources` must not still say 220 °C top and bottom heat. Any other change of baking temperature needs the matching `preheat` too. If only the finish is cooler, `preheat` stays as it is.
  - **Gas.** This bundle does not cover gas ovens: no source was opened and nothing was checked for them. Say so plainly. Do not name a gas mark from memory. If the person wants to try anyway, they look up the setting for 220 °C in their oven's manual, and the bake is recorded as untested ground.
  - **Steam.** Default is no water in the oven, see `steam-and-safety.md`.
- Give the whole time from the actual generated schedule. The direct recipe takes several hours; the long school reference takes about 21 hours before baking even begins. Ask by when the rolls must be ready.
- **Kitchen below about 20 °C:** both rises can run well past the planned ranges, perhaps to twice as long (rule of thumb). Say so before the plan is approved, and do not promise an end time. Suggest a day with time to spare, a warmer spot in the home, or water that feels neither warm nor cool. The dough still decides.
- **The oven in a cool kitchen:** switched on at shaping, it could run empty at 220 °C for more than two hours. It should go on about 30 to 40 minutes before the rolls are expected to be ready. Put that into the plan, with longer rises and a later `start_at` for `preheat`. For about twice the time:

  ```json
  {"step_overrides": {
    "bulk": {"duration_minutes": {"earliest": 60, "min": 90, "max": 180}},
    "final-proof": {"duration_minutes": {"earliest": 70, "min": 80, "max": 140}},
    "preheat": {"start_at": {"step": "final-proof", "offset_minutes": 40}}
  }}
  ```

  That plan takes about five to nine and a half hours in all. Never shorten the 30 minutes of `preheat`. Its offset plus 30 may be at most the `earliest` of `final-proof`; for a kitchen only a little cool, make all of these smaller. Look at the rolls before the oven goes on: if they have hardly grown, wait and look again every 15 minutes. If they are ready before the oven is hot, the tray waits in the coolest spot.
- **Changes the step texts do not fit.** The texts hold for any number of rolls, both kinds of yeast, any temperature and heat, and the shelves `lower`, `middle` and `upper`. For the following, give the step a new `instruction` in `step_overrides`, in English and German, because the printed sheet must be right without you:
  - kneading with a mixer: `knead`, and shorter times, see `mixing.md`
  - fat, whole seeds or anything else that is not simply mixed into flour or water: `mix` or `knead`
  - water that should be warmer or colder than slightly cool: `mix`
  - round or other shapes: `shape`; no cut: `score`
  - a rise in the fridge: `bulk` or `final-proof`, with their times and the start of `preheat`
  - a stone or a second tray: `prepare`, `prepare-tray`, `preheat`, `load`, `take-out`

  An override replaces the whole text, so keep its safety sentences. Titles and signs of readiness cannot be changed: say in the new text which sign does not count, for example the opened cut. The signs are for wheat dough; one with much wholegrain or rye flour stays stickier and tears sooner (rule of thumb).
- Used only when present: `baking-paper`, `thermometer`, `dough-scraper`, `spray-bottle`, `bread-knife`. The recipe works without all of them. No mixer and no thermometer are needed. Without a thermometer, leave temperatures unmeasured and use the signs.
- Record what the person has under these names, so that the plan stops asking: `oven` (its limit is the highest setting), `baking-tray`, `scale`, `bowl`, `knife`, `wire-rack`, `oven-gloves`, `tea-towel`. Only oven, tray and paper need a limit.
- Before the dough is mixed, suggest printing the sheet of the approved plan (`export plan`), or keeping it open on another device. It holds everything the person needs if you stop in the middle of a bake. The sheet does not know changes agreed to later: have the person write those on it.
- Once the personal plan is agreed, follow it as written for the first bake so that there is something to compare with.

## During the bake

- Hands are sticky from mixing until the rolls are on the tray. Before each of those steps, say what must lie ready. Ask things that can be answered in one word, and accept short or late answers.
- Suggest that the person sets a timer on their own device before the dough goes on their hands. It reminds them to look. It does not decide that dough is ready.
- The step texts name no planned times or temperatures, because the plan can change them. With each step, say the current ones from `run status`: when to look for the first time, by when it is usually ready, and the oven temperature where there is one. After a change the person agreed to, say the new ones, never the usual ones from memory or from the knowledge files.
- Say which sign to look for, and what to do if it is not there yet.
- Name the oven well ahead: it goes on just before final shaping, or later if the plan says so, with clean hands. The rolls never prove in it.
- In a warm kitchen (above about 25 °C) ask for the first look at the `earliest` time. In a cool one the first look can be at the usual time, but expect to wait on. When the maximum has passed and the signs are missing, nothing is wrong: look again every 15 minutes.
- If dough is ready before the oven is: keep the tray in the coolest spot, or in the fridge if it fits, and wait for the oven. If the oven is ready first, it can wait. Dough decides.
- Sticky dough: scrape, rest five minutes, go on. Do not suggest more flour as the first answer; see `troubleshooting.md`.
- If the rolls are already in the oven, drop every hint about shaping and proving.

## Safety to say aloud, at the moment it matters

- Before loading: dry oven gloves (Ofenhandschuhe) without holes or thin spots, stand to the side. Doughjo does not check gloves, so ask. No water into the hot oven, on the glass or near lamp and fan.
- As soon as the door is shut on the rolls: clear a heat-proof place and put the cooling rack beside it, or keep heat-proof space for it too if the only rack is in the oven. The tray may have to come out when the steam is let out.
- Before venting: place still free? Then hot steam (Schwaden) comes out and may be invisible. Face and children away.
- When taking out: heat-proof place free, oven off, the tray stays hot.
- Raw flour and dough are not for tasting. Wash hands and tools after handling them.

If something burns or smokes: door shut, oven off, no water. If it does not go out at once, everybody out, doors shut, and call the fire service from outside: 112 in the EU, elsewhere the local number. The sheet of a plan and `run status --full` have this and the first help for burns in a box.

## Judging the result

- Judge a cooled roll. Warm impressions go in the warm part, with the minutes since baking.
- Start from the target the person named. A dense roll is a success for someone who wanted one.
- A photo can show colour, shape and the opened cut. It cannot show crispness, taste or dough temperature.
- For the next bake suggest one change. `troubleshooting.md` lists competing causes. Often the best next step is the same recipe again.

## Words

Give the German term when it helps: dough yield (Teigausbeute, TA), first rise (Stockgare), dough piece (Teigling), rounding (Rundschleifen, Rundwirken), short rest (Zwischengare), seam (Schluss), final rise (Stückgare), opened cut (Ausbund), steam (Schwaden), crumb (Krume), crispness (Rösche).
