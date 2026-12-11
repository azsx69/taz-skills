---
name: principle-encode-lessons-in-structure
description: Use when the same instruction or correction comes up a second time, or when asked to make a rule in CLAUDE.md, a README, or a prompt stronger or clearer because it keeps being ignored.
disable-model-invocation: true
---

# Encode Lessons in Structure

When an instruction has to be written a second time, or a correction recurs, encode the rule as a lint, metadata flag, runtime check, test, schema constraint, or script instead of more text.

If the lesson needs judgment and cannot be encoded, make the instruction more prominent and add an example of the failure mode.

**Corollary:** If the fix is structural, only use the structural fix. The instruction is the symptom.

When someone asks for the text and a structural fix exists, say so, propose the structural fix, and let them choose before you build it.
