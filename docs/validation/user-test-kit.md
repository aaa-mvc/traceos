# TraceOS User Validation Kit

> **Purpose**: Give this to someone who has never seen TraceOS. Observe, don't explain.

---

## Task (One Sentence)

Install TraceOS and run the Golden Demo — you have 30 minutes.

---

## Materials Provided

1. [README.md](../../README.md) — this is your only documentation
2. This computer has Python 3.10+ and git installed

---

## Steps (Hints — show only if stuck > 5 min)

<details>
<summary>Hint 1: How to install</summary>
Clone the repo and run `pip install -e .` inside it.
</details>

<details>
<summary>Hint 2: Which command to run</summary>
`experiment run configs/mock_bottles.yaml`
</details>

<details>
<summary>Hint 3: Where are the outputs</summary>
Look in `outputs/<run-id>/report.html`
</details>

---

## Success Criteria

- [ ] Ran `experiment` without reading source code
- [ ] Saw "Success rate: 85.0%" (or similar)
- [ ] Found and opened `report.html` in a browser
- [ ] Completed in ≤ 30 minutes

---

## Observer Notes Template

```
Date: __________
Tester: __________ (role/background)

Timeline:
  0:00 — Started
  __:__ — First command typed
  __:__ — First error encountered (what?)
  __:__ — Experiment completed
  __:__ — Opened report
  __:__ — Total time

Questions asked:
  1.
  2.
  3.

Where they got stuck:
  1.
  2.

What confused them:
  1.
  2.

Post-test question:
  "Is TraceOS easier than running the original ABC scripts directly?"

  Answer: ________________________________________________
  Because: ________________________________________________
```

---

## For the Tester (Post-Task)

After you're done, please answer:

1. **Was the README enough to get started?** (Yes / No / Partly)
2. **What was the hardest part?**
3. **Did the output make sense?** (What did you see? What was confusing?)
4. **Would you use this for your own experiments?** (Yes / No / Maybe)
   - If yes: Why?
   - If no: What's missing?
