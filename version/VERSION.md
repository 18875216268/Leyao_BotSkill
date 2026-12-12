# 版本维护

- 当前版本：4.0.0（阶段B全量事件化：append-only事件日志+纯函数投影+O_EXCL退避锁+os.replace原子落盘+schema upcast；新增evolution_bridge修复feedback→credit死信与undo回滚；五写者走事件通道，七环闭环，recall/core打分链零改动）
- 上一版：3.8.0（终审证据链补强：新增 reason 字面契约守门，eval 78→79；变异测试可复现脚本落地）
- 版本权威源：`SKILL.md` frontmatter / `manifest.json` / 本文件三处平级，eval 强校验一致（eval 从本行读版本号）
- 完整维护说明：见同目录 `MAINTENANCE.md`（结构 / 层级 / 依赖 / 更新 / 回滚）
- 本包为唯一正版：运行时不拉取 / 不更新 / 不部署；默认按需升级，可选平台每周定时调度，详见手册 §4.3
- 禁止绕过：先读 SKILL.md 入口与路由再动手；已绕过立即回补
- 事件驱动：使用前每天首次做两池同步 + 完整性校验；使用后回写 feedback
