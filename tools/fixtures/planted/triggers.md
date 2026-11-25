# Planted trigger phrases (rule trigger_twice)

Two invented skills in front-matter form. A phrase the second claims after the first did,
quoted or as an unquoted Chinese item, in any case, is reported on the line that claims it;
the first claim and the phrases only one skill names are not.

---
name: alpha
description: >-
  Does task A. Use when the user says "polish this", "Audit My Draft", 润色, 改一下. <!-- expect: none -->
  Not for task B (beta). "a quoted phrase after the trigger sentence" is not a trigger. <!-- expect: none -->
---

---
name: beta
description: >-
  Does task B. Triggers: "audit my draft", 改一下, "something only beta says". Not for A. <!-- expect: trigger_twice -->
  Also "polish this", outside the trigger sentence, which is not read. <!-- expect: none -->
---
