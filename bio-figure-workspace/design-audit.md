# bio-figure 设计审计报告 (Design Audit)

> 评估方式：skill-creator 静态设计审计 (qualitative design review)
> 审计对象：`/Users/minixin/Desktop/code/skills/bio-figure/` (v1.0)
> 审计范围：SKILL.md (223 行) + 6 个 reference (674 行) + 2 个 script (460 行) + meta.json
> 总规模：1357 行
> 评估时间：2026-06-14

---

## 0. 总评 (TL;DR)

**等级：A− (优秀，可投入使用，建议在描述长度与示例覆盖上微调)**

bio-figure 是一份成熟度很高的生物图表生成 skill：
- **结论先行 + 统计完整性 hard gate** 是它最大的设计亮点，正面回应了 LLM 画图最容易翻车的"瞎编 p 值"问题；
- 四种工作模式 (0/A/B/C) 把"用户给/不给数据 × 指定/不指定图型"四种入口都覆盖了；
- 通过 `references/` + `scripts/` 实现了清晰的渐进披露 (progressive disclosure)；
- 自带的 `palette.py` (HCL 色空间 + 色盲模拟 + WCAG 对比) 是一份高质量的可复用工具，避免了每次重写。

最值得改进的两点：
1. **frontmatter description 偏长** (~270 词，Anthropic 推荐 ~100 词)，可能稀释触发关键词的权重；
2. **SKILL.md 缺少一条端到端 worked example** (从 prompt 到 report.md 条目)，模型在第一次使用时少了具锚。

---

## 1. 评估维度概览

| 维度 | 评分 | 关键观察 |
|---|---|---|
| Description 触发性 | B+ | 关键词覆盖充分，但词数偏多、句式偏长 |
| SKILL.md 结构 | A | 223 行，远低于 500 行上限；分节清晰 |
| 渐进披露 (Progressive disclosure) | A | 6 个 reference 按职责分离，主文件按需指引 |
| "Why" 说明 (而非堆砌 MUST) | A− | 多数指令都有理由；个别 reference 仍密集使用否定式 |
| 非过拟合性 (跨用户跨数据可用) | A | 19 类图谱 + 模式 0/A/B/C 覆盖面广 |
| 脚本质量 (bundled scripts) | A | `palette.py` 自含色空间运算，无第三方依赖 |
| 失败模式与边界 (non-goals + fallback) | A | 显式列出 §9 不做什么；缺包不"静默降级" |
| 可复现性 (Reproducibility) | A | 强制"先写脚本到 `code/` 再执行"的规则正确 |
| 一致性 (Self-consistency) | B+ | 个别策略在两处描述时表述略有出入 |
| 测试与 eval 资产 | C | 仓库中暂无 `evals/` 目录与 test prompts |

---

## 2. Description / Frontmatter 触发性分析

### 当前 description (节选)

> Publication-grade single-figure generator for biology / bioinformatics. Use when the user wants a volcano plot, DEG heatmap, UMAP / PCA / t-SNE, Kaplan-Meier survival curve, ROC / PR, GO / KEGG / GSEA enrichment, Manhattan / QQ, correlation matrix, box / violin + significance, MA plot, forest plot — or any "SCI figure / publication figure / Nature-style plot" of bio data. ……

### 优点
- **关键词密度高**：覆盖了 11+ 种具体图型 + "SCI figure / publication figure / Nature-style plot" 这种常见口语化触发短语；
- **包含"什么时候不要用"**：明确说 "Skip for, generic non-bio figures, multi-panel layout, interactive / web plots, or actually running heavy analysis pipelines" — 这非常符合 skill-creator 推荐的"主动设置反例"原则；
- **包含四种工作模式与默认产物路径**：模型读完 description 就能预判流程。

### 风险与建议
1. **词数偏多 (~270 词)**。Anthropic 文档建议 metadata 大约 100 词，因为它**始终留在上下文中**。当前长度可能：
   - 在 skill-router 阶段稀释关键词权重；
   - 在 Claude.ai 类竞争性 skill 多的环境里压低触发率。

2. **建议结构 (hook → trigger → skip)**：

   ```
   Publication-grade single-figure generator for biology / bioinformatics — turns
   data + a one-sentence conclusion into a vector PDF + 600dpi PNG with journal
   palette (NPG / NEJM / Lancet / Okabe-Ito), English Arial, archived under
   AI-figure/. Use whenever the user asks for a volcano, DEG heatmap, UMAP / PCA /
   t-SNE, Kaplan-Meier, ROC / PR, GO/KEGG/GSEA enrichment, Manhattan/QQ, forest,
   correlation matrix, box/violin + significance — or any "SCI figure" /
   "Nature-style plot" / "what should I plot from this data" request.
   Skip for: generic non-bio figures, multi-panel Fig 1 a–f composites,
   interactive plotly/altair, or running heavy pipelines (DESeq2 / full
   scRNA-seq) — for those, the user brings the pre-computed result table.
   ```

   此版本约 130 词，保留所有原触发关键词、四个 skip 类别和"结论先行"暗示，同时把模式 0/A/B/C 的细节留给 body。

3. **Triggering eval (推荐后续做)**：用 skill-creator 的 `scripts/run_loop.py` 生成 20 条 should-trigger / should-not-trigger 测试，验证简版 description 是否在保持触发率的前提下减少误触发。

---

## 3. SKILL.md 主文件结构分析

### 优点
- **223 行**，远低于 500 行警戒；
- 节段命名都有数字 + 短语，目录感强；
- §1.1 表格清晰区分"本 skill 能算" vs "用户必须提供结果表"，是核心边界声明；
- §5 输出布局给了完整目录树 + `report.md` 模板，模型直接照抄即可；
- §10 重申 "When to load / Do not load for"，重复声明降低漏触发风险。

### 待改进
1. **没有端到端 worked example**。建议在 §0 之后加一个"完整跑通一次 volcano"的示例段落，长度 ~30 行：

   ````markdown
   ## Worked example (mode 0 — volcano)

   **User:** "Plot a volcano from `deg.csv`."

   **Skill output:**
   1. Read `deg.csv` → infer `gene` / `log2FoldChange` / `padj` → echo: `mapping: gene=Gene, x=log2FoldChange, y=padj`.
   2. Apply default thresholds (`|log2FC|≥1`, `padj<0.05`).
   3. Compute counts: 142 up, 98 down, 8412 non-sig.
   4. Write `AI-figure/run-20260614-103200/code/volcano_TvsC.py` → execute → save PDF + 600dpi PNG.
   5. Overlap check: passed (legend outside; top-10 labels repositioned via adjustText).
   6. Conclusion: "Tumour vs Normal yields 142 up- and 98 down-regulated DEGs at |log2FC|≥1 & padj<0.05." `[computed]`
   ````

   一条具体示例对 LLM 行为塑造效果远超抽象指令。

2. **`Quick start` (§Quick start) 与 `Mode 0` (§2) 信息重复**。两处都讲了"读数据 → 写脚本 → 跑 → 导出 → 自查"。可合并，把 Mode 0 那段精简为 "see Quick start above"。

3. **"Self-contained" 原则在 §0 Core principles 第 6 条出现**，但全文未再被引用。这条偏元层级，建议挪到文末 §10 或脚注。

---

## 4. References 渐进披露评估

| 文件 | 行数 | 职责 | 评价 |
|---|---|---|---|
| `chart-types-bio.md` | 192 | 19 类图谱卡片 | A，但建议加 TOC |
| `color-system-bio.md` | 116 | 调色板决策 + 期刊配色 + 色盲安全 | A |
| `conclusion-gate.md` | 63 | 结论可证伪性 + 统计完整性硬规则 | A+ |
| `data-input-bio.md` | 106 | 文件格式 / 列映射 / 包依赖 | A |
| `export-bio.md` | 134 | 字体 / 尺寸 / 导出 / 自查代码 | A |
| `qa-checklist-bio.md` | 63 | 交付前 9 类 checklist | A |

### 亮点
- **`conclusion-gate.md`** 是整套 skill 的灵魂：用"完成态判定 + 来源标签 (`[computed]` / `[user-provided]` / `[question-form, no stats]`)"把 LLM 最容易瞎编的 p 值堵死，并给出 anti-pattern 清单。这种"通过明确反例锚定行为"的写法符合 skill-creator 推荐的"explain why"风格。
- **`export-bio.md` §4.1** 不仅指出"naive bbox ∩ data bbox"会误报，还给出像素级真检测函数。这是少见的、给模型可直接 copy-paste 的健壮工程片段。
- **`qa-checklist-bio.md`** 把 9 大类 30+ 条勾选项打包，模型自查时可以逐项确认，对应 `report.md` 的输出栏目。

### 待改进
1. **`chart-types-bio.md` 缺 TOC**。19 个图型分布在 5 节里 (I 比较 / II 降维 / III 临床 / IV 富集 / V 组成)。建议在开头加一句索引：

   ```
   Quick index: §I volcano · MA · bar · box/violin  |  §II PCA/UMAP · heatmap · corr · Manhattan  |  §III KM · forest · ROC/PR  |  §IV GO/KEGG bubble · GSEA · network  |  §V stacked bar · scatter+CI · bubble · line+CI · facet
   ```

2. **R 分支说明仅占 SKILL.md §8 一段 (5 行)**。如果用户真的说 "用 R 给我画"，目前依赖 LLM 自行翻译 Python 章节为 R。建议要么写一个 `references/r-branch.md` (ggplot2 主题、survminer/ggpubr 用法、`pdf()`/`png()` 导出代码)，要么明确"R 分支只支持 volcano + box + KM 三种最常见图"。

3. **`data-input-bio.md` §5 环境策略**与 SKILL.md §1.3 部分重复。建议 SKILL.md 只保留一句"see data-input-bio.md §5 for env policy"。

---

## 5. Scripts 评估

### `palette.py` (362 行)

**优点：**
- 纯标准库实现 sRGB ↔ XYZ ↔ Lab ↔ LCh 转换 + Brettel 色盲模拟；
- CLI 子命令清晰：`sequential / diverging / two-color / qualitative / check / swatch`；
- `parse_hue` 显式处理 "240 = 度数不是 hex" 这种边界 case，注释明确；
- WCAG 对比计算正确；
- `swatch` 自动按背景亮度选黑/白文本色——细节做到位。

**小问题：**
1. `legend_overlaps_data` 函数 (在 `export-bio.md` §4.1) 内部计算了 `ax_x0, ax_y0, ax_x1, ax_y1` 但**没有使用** (注释说"mask out the legend's own pixels by clipping to ax bbox"但实际没 clip)。建议要么删掉这些变量，要么真正用上：

   ```python
   inter_x0 = max(x0, ax_x0); inter_y0 = max(y0, ax_y0)
   inter_x1 = min(x1, ax_x1); inter_y1 = min(y1, ax_y1)
   if inter_x1 <= inter_x0 or inter_y1 <= inter_y0:
       return False
   region = img[inter_y0:inter_y1, inter_x0:inter_x1]
   ```

2. `two_color(seed_hex)` 的 fallback 是"hue + 180°"，但在 LCh 空间里 hue+180 对若干 seed (如纯黄、纯紫) 会落到色盲混淆区。考虑在 fallback 后**自动调一次 `simulate_cb`**，若崩则切回默认 Okabe-Ito 蓝/橙。

3. `sequential(hue, n)` 的 L 从 95 降到 25 是合理的，但 `C` 从 20 升到 70 在某些 hue (如蓝色) 会越界 sRGB gamut，产生 clip 失真。建议加一个 `gamut_safe=True` 参数，必要时把 C 限制到该 L+hue 下的最大可表示 chroma (二分搜索)。

### `fetch_palettes.py` (98 行)

**优点：** 纯 `urllib`、无 `requests` 依赖、网络失败优雅退出。

**小问题：**
1. `http://colormind.io/api/` 是非 HTTPS。如果用户系统强制 HTTPS-only 会失败。可改成 `https://` 并保留 fallback；
2. 文件本身已注明"only inspiration; always pass back through `palette.py check`"——这一点很好。

---

## 6. 整体一致性与潜在冲突

| # | 文件 1 | 文件 2 | 冲突/重复程度 | 建议 |
|---|---|---|---|---|
| 1 | SKILL.md §1.3 (env) | data-input-bio.md §5 (env) | 中度重复 | SKILL.md 只留指针 |
| 2 | SKILL.md "Quick start" | SKILL.md §2 Mode 0 | 高度重复 | 合并或互引 |
| 3 | SKILL.md §4 "Defaults" 列出 5 种调色策略 | color-system-bio.md §1 表格 | 轻度重复 | 可保留，作为前置摘要 |
| 4 | SKILL.md §6 overlap check | export-bio.md §4 | 主文件给摘要+引用 | 已经做好，可保留 |
| 5 | 模式 0 "do not block on conclusion" | conclusion-gate.md §2.4 | 一致 | OK |

---

## 7. 优势汇总 (Strengths)

1. **统计完整性硬规则 (statistic-integrity guardrail)**：所有 p/HR/AUC 必须有 `[computed]` 或 `[user-provided]` 来源标签，否则强制 question-form——这是同类 figure skill 罕见的、抓住 LLM 真实失败模式的设计。

2. **四模式 (0/A/B/C) 解构用户意图**：把"是否指定图型 × 是否给数据"做成正交决策树，避免模型在歧义场景下乱跳。

3. **可复现性强制**：先写 `code/<stem>.py` → 再执行该脚本 → 产物落到 `AI-figure/run-<timestamp>/`，禁止"事后凑脚本"——这一点直接对齐了 Nature-family 期刊的可复现要求。

4. **`palette.py` 是一份真正的 first-class 工具**：HCL 算法 + 色盲模拟 + WCAG 对比，全部用标准库实现，可被任何 figure skill 复用。

5. **明确的 non-goals (§9)**：不做多面板拼图、不做交互图、不跑重型 pipeline——防止用户预期蔓延，也让 skill router 更容易做决定。

6. **默认色板优先考虑色盲安全**：Okabe-Ito 作为默认，期刊配色需要时 warn——符合 Nature Methods 自 2018 起的建议。

7. **"echo column mapping back in one line" 仅在歧义时触发**：避免无意义的反复确认，对老用户友好。

---

## 8. 风险 / 待改进汇总 (Issues)

### 高优先 (建议下一版处理)

| ID | 问题 | 影响 |
|---|---|---|
| H1 | description 偏长 (~270 词) | 触发率与精度可能被稀释 |
| H2 | 缺少 worked end-to-end 示例 | 模型首次使用时缺锚，容易跳步 |
| H3 | 仓库内无 `evals/` 测试用例 | 难以做后续迭代验证 |

### 中优先

| ID | 问题 | 建议 |
|---|---|---|
| M1 | Quick start 与 Mode 0 重复 | 合并 |
| M2 | R 分支只占一段 | 加 `references/r-branch.md` 或缩小 R 支持承诺 |
| M3 | `legend_overlaps_data` 死变量 | 真正用上或删除 |
| M4 | `two_color` complement 可能撞色盲 | fallback 自动 check |

### 低优先 (cosmetic)

| ID | 问题 | 建议 |
|---|---|---|
| L1 | `chart-types-bio.md` 缺 TOC | 加 1 行索引 |
| L2 | `fetch_palettes.py` 用 HTTP | 改 HTTPS |
| L3 | "Self-contained" 原则只出现一次 | 挪到脚注 |
| L4 | env 策略两处重复 | 主文件仅留指针 |

---

## 9. 推荐改进路线 (Action Plan)

### Phase 1 — 立即可做 (0.5 天)
1. 改写 frontmatter description 至 ~130 词 (见 §2 建议版本)；
2. 在 SKILL.md `Quick start` 之后插入一条 "Worked example (mode 0 — volcano)"；
3. 合并 Quick start 与 §2 Mode 0；
4. 在 `chart-types-bio.md` 顶部加 quick index；
5. 修 `legend_overlaps_data` 的 dead variables。

### Phase 2 — 一轮验证 (1 天)
6. 建立 `evals/evals.json`，至少包含 3 条覆盖性测试：
   - mode 0：`"画一个 volcano，用 deg.csv"`
   - mode A：`"我有一份 expr.csv，你建议画什么？"`
   - mode C：`"把这套数据能画的图都画了"`
7. 用 skill-creator 的 `scripts/run_loop.py` 跑一次 description 触发优化，验证简版 description 的 trigger rate。

### Phase 3 — 长期 (按需)
8. 若 R 用例频繁，新增 `references/r-branch.md`；
9. `palette.py sequential` 加 `gamut_safe` 选项；
10. 增加 `report.md` 的真实样例 (不是模板) 作为 `references/report-example.md`。

---

## 10. 结论

bio-figure 在**设计哲学 (结论先行 + 统计完整性 + 可复现)**、**工程实现 (`palette.py` 自含算法)**、**渐进披露 (主文件薄、references 厚)** 三方面都达到了发布质量。它真正抓住了 LLM 画 bio 图的核心痛点——"瞎编 p 值"和"事后凑脚本"——并用 hard rule 堵住了这两条路。

主要改进空间集中在**外围**：description 长度、worked example、测试用例。这些都不影响现有用户的可用性，但会决定它在更大规模上的触发精度与迭代速度。

如果只挑一件事改，**先改 description**——它是所有未来触发率的入口。

---

*审计完成。如需进入 Phase 2 验证 (建立 `evals/` + 运行触发率优化)，告诉我。*
