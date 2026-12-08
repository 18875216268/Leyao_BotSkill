# 命令手册

> 何时读：要敲具体命令、看参数格式时。入口逻辑见 `SKILL.md` §3。
> 所有命令在技能包根目录执行。

## 资产完整性（首次/资产变更后）

```bash
python -S evolution/register/verify_integrity.py
python -S evolution/register/register_task.py
python -S task/数据查询/查询引擎/建索引.py          # 全量重建，生成索引源.json（eval 守门依赖）
python -S task/数据查询/查询引擎/初始化.py --import     # 索引源.json → 重建五层库（索引源变更时）
python -S task/数据查询/查询引擎/初始化.py --dump      # 库 → data.sql 快照（提交前必跑；与 --import 分开执行）
```

## 两池知识同步（每天首次；需外网，失败不阻断其他步骤）

```bash
python -S evolution/register/sync_pool.py --dry-run   # 先预览
python -S evolution/register/sync_pool.py             # 落 inbox
```

## 问 OS（语义摘要 + 执行器路径 + pool_id；未命中带 evidence）

```bash
python -S evolution/runtime/memos_client.py recall "本月出库金额口径"
python -S evolution/runtime/memos_client.py recall "成本优势率怎么算" --top-k 10
```

未命中（hits 为空）时结果自带 `evidence`：`verdict`（`corpus_missing`=库里没有这些词 / `query_mismatch`=问法或拆词问题 / `low_relevance`=词在但分数不足）、`missing_terms`（缺席词）、`present_terms`（命中词）、`related_terms`（相近词）、`corpus_size`。换问法据此：删口语修饰（"上个月/怎么样"）、用 `related_terms` 替代表述、补 `missing_terms` 指向的业务对象词；多轮无果如实说没找到，不编造。

## 调执行器：先看 action，再 dry-run 预览，最后真实取数

```bash
python -S evolution/runtime/memos_client.py execute "数据查询/契约/scripts/bi_a运营线/bi_a2Ultra_出库统计执行器.py" --list-actions
python -S evolution/runtime/memos_client.py execute "数据查询/契约/scripts/bi_a运营线/bi_a2Ultra_出库统计执行器.py" --action data --set limit=1 --dry-run
python -S evolution/runtime/memos_client.py execute "数据查询/契约/scripts/bi_a运营线/bi_a2Ultra_出库统计执行器.py" --action data --set 2026-09
```

写操作必须显式确认，否则拒绝执行：

```bash
python -S evolution/runtime/memos_client.py execute "<执行器>" --action submit --confirm-write "<理由>"
```

## 回池核验

必须检查 items 非空；空结果返回 `ok:false` / `status:not_found`，不能当已核验。

```bash
python -S evolution/loader/scripts/hub.py read --pool-id <id>
```

## 回归（改动后必跑；前置：已 register_task 且索引源存在）

```bash
python -S evolution/runtime/eval.py
```

## 会话池：捕获一切可描述内容

`stats` 只统计本会话池捕获的单元，非全库。

```bash
python -S evolution/runtime/memos_client.py session note "描述" --kind 自由标签
python -S evolution/runtime/memos_client.py session chain "任务类型" <执行器路径> <action>
python -S evolution/runtime/memos_client.py session prefer "用户偏好"
python -S evolution/runtime/memos_client.py session credit <原始unit_id> adopted
python -S evolution/runtime/memos_client.py session stats
```

## 反馈与蒸馏

先 register_task 才有可纠正单元；distill 输出 reason 说明为何 processed=0。

```bash
python -S evolution/runtime/memos_client.py feedback "成本优势率怎么算" --verdict reject --note "应按不含税口径"
python -S evolution/runtime/memos_client.py distill --dry-run
python -S evolution/runtime/memos_client.py distill
```

## 启动方式约定

全包命令固化 `python -S`，跳过 site 初始化以降低启动开销。L3 引擎零外部 pip 依赖，`-S` 安全；若目标环境因 `.pth` / `sitecustomize` 注入导致模块找不到，去掉 `-S` 重试即可（等价回退，不改代码）。Windows 下 shebang 不生效，必须在调用处写 `-S`。L2 执行器所需第三方依赖及安装见 `version/MAINTENANCE.md` §3。
