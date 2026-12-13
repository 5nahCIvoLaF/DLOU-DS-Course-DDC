# 文档地图

维护者和 Agent 从这里找该改哪一篇。同学用的说明在仓库根目录 [README.md](../README.md)。

| 文件 | 谁读 | 干什么 |
|------|------|--------|
| [../AGENTS.md](../AGENTS.md) | Agent | 硬约束和必读顺序 |
| [catalog.json](catalog.json) | Agent / 脚本 | **课程名单唯一数据源** |
| [catalog.md](catalog.md) | 人 | catalog.json 的可读表（脚本生成，勿手改） |
| [curriculum.md](curriculum.md) | 两者 | 2023 级培养计划全表：78 门课程、课程号、学分、类别（不含成绩） |
| [credits.md](credits.md) | 两者 | 贡献记录：指导教师、同学协作、小组作业成员、资料引用 |
| [conventions.md](conventions.md) | 两者 | 目录命名、课内结构、课程 README 字段 |
| [ingest.md](ingest.md) | Agent | 压缩包 / 作业如何打码入库 |
| [pii.md](pii.md) | 两者 | 公开的打码规则（不含具体姓名学号） |
| [maintenance.md](maintenance.md) | 两者 | 改动发生后要同步哪些文件 |
| [local/README.md](local/README.md) | 本机 Agent | 不进 git 的词表怎么放 |

生成物与检查：

```text
python -I scripts/render_indexes.py   # catalog.json → catalog.md + 各学期 README
python -I scripts/check_repo.py       # 结构、目录漂移、PII
```
