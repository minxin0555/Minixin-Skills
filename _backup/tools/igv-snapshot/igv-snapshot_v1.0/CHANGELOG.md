# CHANGELOG — igv-snapshot v1.0

- 版本：1.0（初始版本）
- 上一版本：无
- 日期：2026-12-11

## 本次更新内容
- 新建 `tools/igv-snapshot` 独立英文 skill，用于 AI Agent 自动化调用 IGV 生成位点 PNG 截图并保存 `review_session.xml`。
- `SKILL.md` 定义核心流程、高可读性默认参数、防静默失败规则，以及“已跑通隔离方案 → 简单回退（xvfb-run / igv.sh）→ 官方 IGV MCP”三层方法阶梯。
- `references/isolated-launch.md` 提供 Linux 多用户服务器零侵入隔离运行方案（无端口 `Xvnc` + IGV 自带 JDK + 临时 `TMP_HOME`/`igvDirectory` + `PORT_ENABLED=false` + `trap` 清理）及 `xvfb-run` / `igv.sh` 回退模板。
- `references/view-recipe.md` 提供预置 `prefs.properties`（高分画布与字体放大）、Session XML 模板（`CoverageTrack height="170"`、`EXPANDED` + `THIRD_GEN`、`dividerFractions="0.04,0.95"`）、长/短读长差异配置及极端高深度动态下采样切换规则。
- `references/windows-and-coordinates.md` 提供 0-based/1-based 坐标规范化、`.fai` 边界裁剪与双尺度（总览 ±10 kb + 详细图保底 2 kb / 5% 封顶 2 kb）取窗规则及 Python 辅助函数。
- `references/batch-commands.md` 提供基于 Session 的 IGV Batch 模板、`review_session.xml` 生成与常用命令参考。
- `references/igv-mcp.md` 保留官方 `igvteam/igv-mcp` 作为最后回退方案，建议使用独立实例与自定义端口。
