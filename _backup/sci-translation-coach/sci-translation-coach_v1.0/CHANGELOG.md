# sci-translation-coach — CHANGELOG

## v1.0 (2026-06-29)

Initial release. SCI / scientific-English translation coach.

- **Inputs:** English science passage (usually a paper abstract) + the user's own Chinese translation.
- **Deliverable:** a teaching-oriented 3-part Chinese review written to `翻译/<tag>-摘要翻译点评.md`:
  1. 第一部分 总体评价 — five-dimension scoring (准确性 / 专业术语 / 中文表达 / 逻辑结构 / 科技论文语言风格), strengths, top-3 issues.
  2. 第二部分 逐句点评 — fixed five-block format (原文 / 我的翻译 / 存在的问题 / 更推荐的译法 / 修改原因), error-type tags, （致命） marking for meaning-distorting errors.
  3. 第三部分 总结 — 5 frequent problem types, habits to keep, 3 suggestions, + optional full reference translation.
- **Error-log glossary:** appends this round's problem words to `翻译/单词.md` as `英文：中文译法`, with `★` marking words actually mistranslated (doubles as 错题本).
- **Principles:** teach not replace; don't change a good rendering just to change it; honest severity-tagged critique; zero English residue baseline; concept words over literal feel.
- **Files:** `SKILL.md`, `meta.json`, `references/{scoring-rubric, review-template, pitfalls, glossary-log}.md`.
