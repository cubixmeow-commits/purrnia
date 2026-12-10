# Skill Evals: How We Will Test Vault Skills

Status: working. Design assembled from approved grafts, Dec 7 to 10, 2026. Build in January, when the building starts.

The problem this solves: a skill that sounds right can still make the work slower or worse, and nothing in the current setup would catch that. These seven pieces together are the test rig for the Purrnia and vault skills.

1. **Pass/fail evals per skill.** Each skill gets a small set of tasks with a clear pass or fail, run before the skill is trusted. (Greg Isenberg piece, adopted in part Dec 7, 2026.)

2. **Sealed answers.** The expected answers are kept where the system under test never sees them, so a skill cannot pass by reading the answer key. (GBrain evals graft, Dec 8, 2026.)

3. **Regression across versions.** The same eval set runs again whenever a skill changes, so a fix that quietly breaks an older case shows up in the numbers instead of in published work. (GBrain evals graft, Dec 8, 2026.)

4. **Blind ablation.** Run the same tasks twice, once with the skill and once without, and judge the results blind, without knowing which run had the skill. Keep the skill only if it measurably wins. Uber's warehouse example: 13 percent fewer tool calls, 31 percent less time, and the with-skill runs won 87 percent of blind comparisons. A skill that cannot beat no-skill gets cut, however good it reads. (Uber Engineering graft, approved by Noa Dec 9, 2026.)

5. **The papercut loop.** When a skill trips the agent mid-task, file a short structured report: the task, where it snagged, what the skill said, and what was actually needed. Papercuts become fixes to the skill, and the snag becomes a new eval case, so the test set grows out of real failures instead of guesses. (Uber Engineering graft, approved by Noa Dec 9, 2026.)

6. **Memory is an intervention, not a win.** Three independent 2026 evaluations found no uniform gain from agent memory: the same technique gained one model 16 points and another nothing, correctly retrieved memory scored below no memory at all on trap tests (reasoning fixation and belief distortion), and silently stale notes collapsed retrieval accuracy from 0.834 to 0.184. What we take: every memory or vault-context change gets measured against a no-memory control on our own model and task; add an unrelated-task check, because correct retrieval can still distort reasoning elsewhere; store each note's premises and provenance and recheck the premises on read; and when a source fact is corrected, repair must reach every conclusion derived from it, which for Purrnia means a ruling change hunts down the compiled notes built on the old ruling. Re-test after any model swap, since the payoff is model-specific. (LLM Digest synthesis graft, approved by Noa Dec 10, 2026.)

7. **Questions that do not give away the answer.** Eval questions come in three types: decision (a choice the author stated), investigation (something the author asked to have checked), and verdict (the result of a test or check). Each question is phrased the way someone would ask weeks later, carries no word from the answer, and shares no four-word sequence with the source, so the test cannot be passed by keyword matching. Report median answer length alongside hits, so dumping the whole vault into context cannot inflate the score. (Hugging Face recall-eval question-design graft, approved by Noa Dec 10, 2026; the dataset itself is not needed.)

One health note from the Uber piece: a pass rate around 70 to 90 percent is healthier than 100 percent. A suite that everything passes is not testing anything.

Sources: Greg Isenberg, "How to get dangerously good with AI agents" (X, graded Dec 7, 2026). GBrain evals write-up, github.com/garrytan/gbrain-evals (graded Dec 8, 2026; the evals are the tool author's own and not independently verified). Uber Engineering, "How Uber Evals 1 Million Agent Skill Invocations a Month" (X article, Nov 23, 2026; graded Dec 9, 2026). LLM Digest, "Does adding memory to an agent actually make it better?" (llm-digest.com, updated Dec 2, 2026; synthesis of nine 2026 evaluations including StaleWorld, MemTrapBench, and ALTK-Evolve; graded Dec 10, 2026). Hugging Face recall-eval, David Corvoysier (published Dec 9, 2026; graded Dec 10, 2026, question-design rules only).
