# 版本维护

- 当前版本：3.1.2（名词查询闭环：以 agent 识别+直接用为准则，撤回 v3.1.1 写入 16 篇 main.md 的对照节（100% 冗余、agent 不读），术语唯一权威仍为 术语源.json；检索.py hits 新增 definition/en 让 agent 一次拿到定义与英文标识；alias 精确匹配加 lower() 大小写兜底（精确写法仍优先）；SKILL 路由表补名词查询一行；schema 注释补 term；schema 仍 2.1）
- 上一版：3.1.1（业务名词解释与中英对照原生化：术语源.json 唯一权威，137 条定义入 concept.definition、230 条英文/标识入 alias(translation, en)，新概念 c_term_ 稳定 ID；仅已有 16 板块；16 篇 main.md §4 加对照节；checksum 纳入 definition；schema 仍 2.1）
- 版本权威源：`SKILL.md` frontmatter / `manifest.json` / 本文件三处平级，eval 强校验一致（eval 从本行读版本号）
- 完整维护说明：见同目录 `MAINTENANCE.md`（结构 / 层级 / 依赖 / 更新 / 回滚）
- 本包为唯一正版：运行时不拉取 / 不更新 / 不部署；默认按需升级，可选平台每周定时调度，详见手册 §4.3
- 禁止绕过：先读 SKILL.md 入口与路由再动手；已绕过立即回补
- 事件驱动：使用前每天首次做两池同步 + 完整性校验；使用后回写 feedback
