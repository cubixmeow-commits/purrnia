# Skill Evals: How We Will Test Vault Skills

Status: working. Design assembled from three approved grafts, Dec 7 to 9, 2026. Build in January, when the building starts.

The problem this solves: a skill that sounds right can still make the work slower or worse, and nothing in the current setup would catch that. These five pieces together are the test rig for the Purrnia and vault skills.

1. **Pass/fail evals per skill.** Each skill gets a small set of tasks with a clear pass or fail, run before the skill is trusted. (Greg Isenberg piece, adopted in part Dec 7, 2026.)

2. **Sealed answers.** The expected answers are kept where the system under test never sees them, so a skill cannot pass by reading the answer key. (GBrain evals graft, Dec 8, 2026.)

3. **Regression across versions.** The same eval set runs again whenever a skill changes, so a fix that quietly breaks an older case shows up in the numbers instead of in published work. (GBrain evals graft, Dec 8, 2026.)

4. **Blind ablation.** Run the same tasks twice, once with the skill and once without, and judge the results blind, without knowing which run had the skill. Keep the skill only if it measurably wins. Uber's warehouse example: 13 percent fewer tool calls, 31 percent less time, and the with-skill runs won 87 percent of blind comparisons. A skill that cannot beat no-skill gets cut, however good it reads. (Uber Engineering graft, approved by Noa Dec 9, 2026.)

5. **The papercut loop.** When a skill trips the agent mid-task, file a short structured report: the task, where it snagged, what the skill said, and what was actually needed. Papercuts become fixes to the skill, and the snag becomes a new eval case, so the test set grows out of real failures instead of guesses. (Uber Engineering graft, approved by Noa Dec 9, 2026.)

One health note from the Uber piece: a pass rate around 70 to 90 percent is healthier than 100 percent. A suite that everything passes is not testing anything.

Sources: Greg Isenberg, "How to get dangerously good with AI agents" (X, graded Dec 7, 2026). GBrain evals write-up, github.com/garrytan/gbrain-evals (graded Dec 8, 2026; the evals are the tool author's own and not independently verified). Uber Engineering, "How Uber Evals 1 Million Agent Skill Invocations a Month" (X article, Nov 23, 2026; graded Dec 9, 2026).
