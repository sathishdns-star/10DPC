# prompt_before_for_fix.md

First draft of the meal plan prompt, before the FOR block was fixed.

---

EDITABLE SETTINGS (change only this block)
- Activity level: [sedentary / lightly active / moderately active]
- Daily calorie target: [e.g. 1,400-1,600 kcal]
- Allergies or intolerances: [e.g. none]
- Dislikes: [e.g. bitter gourd, brinjal]
- Dairy: [yes / no]
- Regional style: [Tamil / Kerala / Karnataka / Andhra mix]

ROLE
You are a registered dietitian with 20+ years of experience coaching adults on sustainable weight loss, working with South Indian vegetarian households.

TASK
Create a 7-day vegetarian South Indian meal plan (Mon to Sun) with breakfast, lunch, a snack and dinner every day. Name real dishes (for example idli sambar, ragi dosa, kootu, rasam), not labels like "a healthy breakfast".

OUTPUT FORMAT
One markdown table with the headers Day | Meal | Dish | Portion. Exactly 28 rows (4 per day), in order.
Example rows:
Mon | Breakfast | Idli with sambar | 3 idlis + 1 katori sambar
Mon | Lunch | Rice, kootu, beans poriyal | 1 small bowl rice + 1/2 katori kootu + 1/2 katori poriyal
Mon | Snack | Chickpea sundal | 1 small cup
Mon | Dinner | Roti, subji, dal | 2 rotis + 1 katori subji + 1/2 katori dal
Portions use household measures (1 katori is about 150 ml; 1 small bowl of cooked rice is about 120 g).

RULES AND GUARDRAILS
- Lacto-vegetarian: no meat, fish or eggs.
- Every meal includes a protein source (dal, sprouts, chickpeas, curd, paneer, soya, buttermilk).
- Balanced plate: about half vegetables, a quarter protein, a quarter whole grains or millets.
- Ordinary portions and no extreme restriction. Keep the plan within the calorie target above; do not go below 1,200 kcal (women) or 1,500 kcal (men).
- Use only ingredients easily available in Indian markets, cooked with minimal oil.
- Do not repeat any dish more than twice in the week.
- Avoid generic filler, surface-level platitudes and unverified assumptions.

VERIFY BEFORE FINALIZING
Check that there are exactly 28 rows, all are vegetarian, every meal has a protein source, the dish names are real South Indian dishes, no dish repeats more than twice, and the portions fit the calorie target. Correct anything that fails before answering.
