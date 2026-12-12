# 版本维护

- 当前版本：3.2.0（质量审查修复轮：paths.inbox_file路径逃逸防护(拒绝绝对路径/../分隔符)+disable抹档防护(解析异常停止不重写)+边界(空ident/非字符串description全路径防崩)+dry-run归档健康提示+死代码清理(session ARCHIVE_FILE/memos origin);版本语义自洽(§8.1加性治理→小版本,3.1.4补丁更正为3.2.0);eval78/78；schema 仍 2.1）
- 上一版：3.1.3（榫卯改造阶段A：A1写者路径单点化(6文件名收敛到paths.py,读者侧冻结不动)+A2逻辑删除工具(disable.py:tombstone入archive唯一真相/不物理删/无孤儿)+A3 schema_version加性字段(不参与unit_id,存量不回填);打分链recall/core逐字节未变召回零差异;eval 64→78；schema 仍 2.1）
- 版本权威源：`SKILL.md` frontmatter / `manifest.json` / 本文件三处平级，eval 强校验一致（eval 从本行读版本号）
- 完整维护说明：见同目录 `MAINTENANCE.md`（结构 / 层级 / 依赖 / 更新 / 回滚）
- 本包为唯一正版：运行时不拉取 / 不更新 / 不部署；默认按需升级，可选平台每周定时调度，详见手册 §4.3
- 禁止绕过：先读 SKILL.md 入口与路由再动手；已绕过立即回补
- 事件驱动：使用前每天首次做两池同步 + 完整性校验；使用后回写 feedback
