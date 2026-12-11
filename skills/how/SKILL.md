---
name: how
description: Use when asking how something works, wanting a code walkthrough before changing it, or asking where new code should live, which module owns something, or whether a layer is the right one. For motivation and history, use why.
disable-model-invocation: true
---

# How

Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Spawn one read-only subagent that explores and explains in one pass: the `Agent` tool with `subagent_type: general-purpose`. If you have no subagent tool, or you are a subagent yourself, do the exploring and writing yourself. Give it the user's question and this brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. You have read-only access to the codebase: change no file. Write in the language the question is written in, and keep code names as they are.

## 2. Present

Present the subagent's output. Light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.
