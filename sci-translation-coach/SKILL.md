---
name: sci-translation-coach
description: SCI / scientific-English translation coach. Use when a user gives an English science passage (most often a paper abstract) **plus their own Chinese translation** and wants feedback — i.e. "点评我的翻译 / 帮我提高科技英语翻译 / 翻译评估 / review my translation / 翻译打分 / 逐句点评". The goal is teaching, not handing back a fresh translation: it produces a 3-part Chinese review (五维打分 + 逐句点评[原文/我的翻译/存在的问题/更推荐的译法/修改原因] + 总结[常犯问题/值得保留的习惯/改进建议]) written to a `.md` file in the project's 翻译/ folder, plus an appended error-log entry in a 单词.md glossary marking the words that were actually mistranslated. Honest critique with severity tags (致命/critical); never change a good rendering just to change it. Skip when the user only wants a translation produced (no critique), wants English-target or non-science translation, or wants generic prose editing rather than translation-skill coaching.
version: "1.0"
---

# sci-translation-coach — 科技英语翻译导师

Turn `(English source + the user's own Chinese translation)` into a structured, teaching-oriented review that raises the user's translation skill — **not** a replacement translation. Default deliverable: a Chinese `.md` review written into the project's `翻译/` folder, plus an appended entry in a `单词.md` error-log glossary.

## Core principles

1. **Teach, don't replace.** The point is to help the user improve, not to hand over a polished translation. Every issue must come with *why it is an issue* and *how to think about it next time* — not just a corrected string.
2. **Don't change what is already right.** If a rendering is already good, say so and leave it. Only surface genuinely worthwhile improvements. Never rewrite for the sake of rewriting.
3. **Honest, severity-tagged critique.** Mark meaning-distorting errors as **（致命）/critical** (a mistranslation the reader cannot detect but is misled by — reversed negation, wrong terminology, a concept word translated by feel). Lesser issues (register, smoothness) are noted but not inflated. Faithfully report when the translation is weak *and* when it is strong.
4. **Zero English residue is the baseline.** Any untranslated English word left in a Chinese rendering is a "not finished" signal and must be flagged.
5. **Concept words over literal feel.** Cross-discipline terms (AI × biology, physics, etc.) have *fixed* established translations (autocomplete→自动补全, prior→先验, conservation→保守性, activity→活性). Flag any term translated by surface intuition.
6. **Self-contained.** This skill's files do not depend on any other skill. If compatible skills are present at runtime they may cooperate, but nothing here names or relies on them.

---

## Inputs

The user provides two things (pasted inline, or as file paths the skill should read):

- **Source (原文):** an English science passage — usually a paper abstract.
- **My Translation (我的翻译):** the user's own Chinese rendering.

If only the source is given (no user translation), this skill does **not** apply — that is a translation request, not a coaching request. Say so and stop, or offer to produce a translation instead (different task).

---

## Workflow

### Step 0 — Locate the output folder

1. Find the project root (the directory the user is working in; if a git repo, `git rev-parse --show-toplevel`, else cwd).
2. Look for an existing `翻译/` (or `translation/`) folder under it. If present, write there. If absent, create `翻译/`.
3. Decide the review filename: `<tag>-摘要翻译点评.md`, where `<tag>` is a short label for the paper (e.g. a group id like `Group2`, or a short slug of the title). If the user gives no tag and the source has no obvious title, fall back to `翻译点评-YYYYMMDD.md`. **Never overwrite** an existing review that this skill did not create — surface it and ask.

### Step 1 — Read carefully before scoring

Read the source and the user's translation **sentence-aligned**. For each source sentence, identify: the main clause skeleton (who does what to what), the technical terms, the logical connectives (however / thus / in the absence of / including …), and any negation. This alignment is what later drives the sentence-by-sentence section — do it first, do not score from a skim.

### Step 2 — Write the 3-part review (the deliverable)

Follow `references/review-template.md` exactly. The three parts:

1. **第一部分 总体评价** — score five dimensions out of 10 (准确性 / 专业术语 / 中文表达 / 逻辑结构 / 科技论文语言风格), each with a one-line reason, in a table. Then: 主要优点 (2–3) and 最需要改进的核心问题 (top 3). Scoring anchors: `references/scoring-rubric.md`.
2. **第二部分 逐句点评** — for every sentence, the fixed five-block format: `#### 原文` / `#### 我的翻译` / `#### 存在的问题` (bulleted, each tagged by error type, with *why*; mark （致命） where meaning is distorted) / `#### 更推荐的译法` / `#### 修改原因`. Error-type vocabulary and how to spot each: `references/pitfalls.md`.
3. **第三部分 总结** — (1) the user's 5 most frequent problem types, (2) habits worth keeping, (3) three concrete suggestions for next time. End with an optional `附：参考整段译文（供对照，不是唯一答案）` — one clean full-paragraph rendering, clearly labelled as a reference, not "the answer".

Write the whole review in Chinese. Match the tone of a senior advisor: precise, direct, encouraging where earned.

### Step 3 — Append to the error-log glossary (单词.md)

After the review, update (or create) `翻译/单词.md` per `references/glossary-log.md`:
- Append the words/terms that caused problems **this round**, as `英文：中文译法`.
- Put a separator line marking the batch (e.g. `—— 以下为 <tag> 本次易错词 ——`).
- Mark words the user actually **mistranslated** with `★` and a short note (e.g. `autocomplete：自动补全（★勿译成「自我完善」）`), so the glossary doubles as an error-log / 错题本.
- Do not duplicate words already in the file; if a word recurs, it is worth noting the recurrence.

If the user explicitly only wants the review, skip Step 3 — but by default do it, it is the highest-leverage follow-up.

### Step 4 — Report back

In chat, give a short summary: the five scores, the 2–3 most important fixes (especially every （致命） item), and the file paths written. Do not paste the entire review into chat — it lives in the file.

---

## Output layout

```
<project root>/翻译/
├── <tag>-摘要翻译点评.md     # the 3-part review (this skill's main deliverable)
└── 单词.md                   # appended error-log glossary (英文：中文译法, ★ = 本次译错)
```

If the user supplies an explicit path/filename, honour it instead.

---

## What good output looks like (calibration)

- The 逐句点评 quotes the source and the user's text verbatim, then explains the *mechanism* of each error (not just "this is wrong"). Critical meaning errors are tagged （致命）.
- Suggested renderings read like real Chinese scientific prose: long attributive chains are split ("先亮主体——再短句分述"), 让步/并列 structures are reconstructed, register is formal and concise.
- The summary generalises across sentences into *patterns* (e.g. "concept words translated by feel", "并列项辖域掉队"), so the user learns transferable rules, not one-off corrections.
- Strengths are named honestly; if the translation is already strong, the review says so and stays short rather than manufacturing problems.

---

## Non-goals

- Producing a translation from scratch (no user translation given) — that is a different task.
- English-target translation, or non-science / literary translation.
- Generic prose copy-editing of already-Chinese text.
- Silently rewriting the user's translation without explaining the teaching point.

---

## When to load

**Load when the user:**
- Gives an English science passage **and their own Chinese translation** and asks for feedback / 点评 / 打分 / 逐句点评 / "帮我提高科技英语翻译".
- Wants the structured 五维打分 + 逐句点评 + 总结 review, written to the 翻译/ folder.
- Wants their recurring translation mistakes tracked (single词/错题本).

**Do not load when the user:**
- Only wants a translation produced (no critique).
- Wants English-target or non-science translation.
- Wants generic editing of Chinese prose unrelated to translating a source.
