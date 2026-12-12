# 版本维护

- 当前版本：3.1.3（榫卯改造阶段A：A1写者路径单点化(6文件名收敛到paths.py,读者侧冻结不动)+A2逻辑删除工具(disable.py:tombstone入archive唯一真相/不物理删/无孤儿)+A3 schema_version加性字段(不参与unit_id,存量不回填);打分链recall/core逐字节未变召回零差异;eval 64→78；schema 仍 2.1）
- 上一版：3.1.2（名词查询闭环：以 agent 识别+直接用为准则，撤回 v3.1.1 写入 16 篇 main.md 的对照节（100% 冗余、agent 不读），术语唯一权威仍为 术语源.json；检索.py hits 新增 definition/en 让 agent 一次拿到定义与英文标识；alias 精确匹配加 lower() 大小写兜底（精确写法仍优先）；SKILL 路由表补名词查询一行；schema 注释补 term；schema 仍 2.1）
- 版本权威源：`SKILL.md` frontmatter / `manifest.json` / 本文件三处平级，eval 强校验一致（eval 从本行读版本号）
- 完整维护说明：见同目录 `MAINTENANCE.md`（结构 / 层级 / 依赖 / 更新 / 回滚）
- 本包为唯一正版：运行时不拉取 / 不更新 / 不部署；默认按需升级，可选平台每周定时调度，详见手册 §4.3
- 禁止绕过：先读 SKILL.md 入口与路由再动手；已绕过立即回补
- 事件驱动：使用前每天首次做两池同步 + 完整性校验；使用后回写 feedback
