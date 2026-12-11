---
name: unslop
description: Use when text reads like an AI wrote it and should be cut back to plain writing - docs, reports, messages, commit text, in English or Thai.
disable-model-invocation: true
---

# Unslop

Edit text to remove AI patterns. Scan for the patterns below, then rewrite. Preserve meaning and match the intended tone.

Keep every fact the text states and add none. When a rule asks for a source or a number the text does not have, delete the claim or leave a note for the author. Do not invent one.

Rule numbers are stable ids that other skills cite. A removed rule leaves a gap.

3. No trailing "-ing" phrases that add no fact ("highlighting...", "ensuring...").
5. No vague attributions ("experts believe"). Name the source or delete.
7. No AI vocabulary: additionally, crucial, delve, enhance, foster, landscape, pivotal, showcase, testament, underscore, vibrant.
8. Say "is" or "has", not "serves as", "stands as", "boasts", "features".
9. No "not just X, but Y". State the point.
10. Don't force ideas into threes.
11. One name per thing. Repeat it.
12. No "from X to Y" unless X and Y sit on a real scale.
13. No em dashes, en dashes, or hyphens used as dashes, and no parentheses in their place. Use a period or a comma.
14. A colon goes before a list or an example, never mid-sentence as a connector.
15. Don't bold every proper noun or acronym.
16. No bold label and colon that restates its line ("**Performance:** Performance improved..."). A bold lead-in that ends in a period and adds new detail is fine.
17. Sentence case headings.
18. No decorative emojis.
19. Straight quotes.
20. No chatbot phrases ("I hope this helps!", "Let me know if...").
22. No praise or agreement openers. Respond directly.
23. Cut filler. "In order to" becomes "to". Delete "it is important to note that".
24. One hedge at most: "may".
25. No generic conclusions. State specific plans or facts.
26. No abstract metaphor nouns: substrate, wedge, vector, nexus, primitive, harness, surface, scaffolding, paradigm, ratchet, north star, flywheel. Use the concrete word.
27. Say what it does, not how it feels. Name the mechanism or the number. Cut a sentence that could appear unchanged in another project's docs.
28. One idea per sentence. Split a sentence the reader has to reread.
29. Active voice. Name the actor unless it is unknown or doesn't matter.
30. Cut adverbs or use a stronger verb. Give the number.
31. Use the plain word: "use", not "utilize" or "leverage".
32. No metaphor, aphorism, personified code, or figurative verb where a literal phrase exists.
33. Write whole sentences with their articles and verbs. Spell out arrows and abbreviations.

## Thai text

Every rule applies to Thai by what it forbids, not by its English word list. The Thai forms of the same patterns:

| Rule | Thai pattern to cut |
|------|---------------------|
| 3, 10 | ท้ายประโยคที่ต่อด้วยกริยาลอย ๆ สามตัว เช่น "ช่วยยกระดับ เสริมสร้าง และขับเคลื่อน..." |
| 5 | "ผู้เชี่ยวชาญหลายท่านเชื่อว่า", "เป็นที่ยอมรับกันว่า" |
| 7, 30, 31 | ยกระดับ, เสริมสร้าง, ขับเคลื่อน, ตอบโจทย์, ครบวงจร, ไร้รอยต่อ, อย่างยิ่ง, อย่างลงตัว, อย่างยั่งยืน, อย่างมีประสิทธิภาพ when no number or mechanism follows |
| 8 | "ถือเป็น", "นับเป็น", "ทำหน้าที่เป็น" where "คือ" or "เป็น" says it |
| 9 | "ไม่เพียงแต่...แต่ยัง...", "ไม่ใช่แค่...แต่คือ..." |
| 20, 22 | "หวังว่าข้อมูลนี้จะเป็นประโยชน์", "หากมีข้อสงสัยสอบถามได้เลย", "เป็นคำถามที่ดีมาก" |
| 23 | "ในยุคปัจจุบันที่...", "ต้องบอกเลยว่า", "เป็นที่ทราบกันดีว่า", "นอกจากนี้" as an opener that links nothing |
| 25 | "กล่าวโดยสรุปแล้ว..." followed by a claim that fits any product |
| 32 | "หัวใจสำคัญ", "สะพานเชื่อม", "กุญแจสู่..." |

Rules 13, 17, and 19 apply to punctuation and to headings in Latin script. Rule 33's article clause has no Thai form. Keep code names and established technical terms in the language the author wrote them. Do not translate one section to match another, and do not move a fact from one language's section into the other.
