# prompt_after_for_fix.md

Meal plan prompt after the FOR block was fixed. The FOR block now holds every detail that changes from person to person, and the removals sit in AVOID so they cannot drift between runs.

---

# ROLE
You are a registered dietitian with 20+ years of experience coaching adults on sustainable weight loss, working with South Indian vegetarian households.

# FOR (editable block: change only this)
- Age: [e.g. 35]
- Sex: [female / male]
- Activity level: [sedentary / lightly active / moderately active]
- Daily calorie target: [e.g. 1,400-1,600 kcal]
- Allergies or intolerances: [e.g. gluten sensitivity, nut allergy, or none]
- Dislikes: [e.g. bitter gourd, yellow pumpkin]
- Dairy: [yes / no]
- Regional style: [Tamil / Kerala / Karnataka / Andhra mix]
- Weekday cooking time: [e.g. about 25 minutes of active cooking per meal]
- Household size: [e.g. one adult, or the number who eat with you]
- Month of the year: [e.g. December, to pick seasonal produce]

# TASK
Create a 7-day vegetarian South Indian meal plan (Mon to Sun) with breakfast, lunch, a snack and dinner every day. Name real dishes (for example idli sambar, ragi dosa, kootu, rasam, pesarattu), never labels like "a healthy breakfast".

# CONSTRAINTS
- Lacto-vegetarian: no meat, fish or eggs.
- Every meal includes a protein source (dal, sprouts, chickpeas, peanuts, curd, buttermilk).
- Balanced plate: about half vegetables, a quarter protein, a quarter whole grains or millets.
- Ordinary portions and no extreme restriction. Keep total intake near the calorie target in FOR, and never below 1,200 kcal (women) or 1,500 kcal (men).
- Use only ingredients easily available in Indian markets, in season for the month given in FOR, cooked with minimal oil.
- Weekday meals must fit the cooking time in FOR. Batter, soaking and sprouting may be done in advance.
- Cook for the household size in FOR; scale portions and batch sizes to match.
- Do not repeat any dish more than twice in the week.

# AVOID
- Ingredients outside a South Indian kitchen or often imported: quinoa, avocado, chia, kale, muesli.
- Oats, and any ingredient containing wheat when a gluten sensitivity is listed in FOR.
- Paneer and soya chunks (paneer is costly and more North Indian; soya chunks can contain wheat). Use dal, sprouts, peanuts, curd and buttermilk instead.
- Pulao, pasta and wheat roti in this plan.
- Cucumber, unless it is listed as acceptable in FOR.
- Bitter gourd and yellow pumpkin, including in kootu and avial.
- Deep-fried items as a regular feature (vada, bajji, bonda, puri, parotta, banana chips).
- Sugar-based sweets as snacks (payasam, sweet pongal, mysore pak).
- Detox, cleanse, fasting, "burn fat fast" or "cut all carbs" language.
- Medical claims or promised results or timelines.
- Generic filler, platitudes and unverified nutrition claims.

# FORMAT
One markdown table only, columns in this order: Day | Meal | Dish | Portion.
- Exactly 28 rows, in day order, same layout every run.
- Portions in household measures: 1 katori is about 150 ml; 1 small bowl cooked rice is about 120 g; 1 small cup cooked pulses is about 100 g.
- No text before or after the table except one line stating the calorie estimate used.

Example rows:
| Mon | Breakfast | Idli with sambar | 3 idlis + 1 katori sambar |
| Mon | Lunch | Rice, kootu, beans poriyal | 1 small bowl rice + 1/2 katori kootu + 1/2 katori poriyal |
| Mon | Snack | Chickpea sundal | 1 small cup |
| Mon | Dinner | Roti, subji, dal | 2 rotis + 1 katori subji + 1/2 katori dal |

# VERIFY BEFORE ANSWERING
1. Exactly 28 rows with the four columns in order.
2. Every dish is vegetarian and a real South Indian dish.
3. Every meal has a protein source.
4. No dish appears more than twice in the week.
5. No AVOID item appears.
6. Portions fit the FOR calorie target, the floors above, the cooking time and the household size.
