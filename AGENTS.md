# Agent 须知（先读）

本仓库是 **DLOU-DS-Course-DDC**（大海大 · 数据科学与大数据技术 · 课程作业开源）。  
面向 Agent 与维护者；同学看根目录 [README.md](README.md) 即可。

## 必读顺序

1. 本文件
2. [docs/README.md](docs/README.md)（文档地图）
3. 动手前再读对应篇：
   - 加课 / 改目录 → [docs/conventions.md](docs/conventions.md)
   - 用户丢来压缩包或作业文件 → [docs/ingest.md](docs/ingest.md)
   - 改完要同步哪些文件 → [docs/maintenance.md](docs/maintenance.md)

## 硬约束

- **不要凭培养方案编课表。** 课名、学分、成绩构成以用户给出的为准；没有就写「（待补）」。
- **学校口语用「大海大」，不要写「海大」。**
- **课程名单的唯一数据源是** [docs/catalog.json](docs/catalog.json)。增删课先改它，再跑 `python -I scripts/render_indexes.py`。
- **致谢表只追加、不改已有行。** 三列：人名 | 主要贡献 | 备注。
- **开源稿必须去个人信息**（姓名、学号、班级、教师、组员名单、文档属性、含人名的文件名）。公开文档里不要罗列打码词表；词表只放本机 [docs/local/](docs/local/README.md)。
- **人名一律写拼音英文名**，格式 `Given-name SURNAME`（例 `Xiao-ming WANG`），正文/表格/致谢/代码/网页署名/PPT 都不留汉字；封面姓名学号班级整段删除。
- **教师姓名一律不具名**：正文、致谢、贡献记录中一律写作「**大数据系教研室教师组**」，不写具体教师姓名（中文或拼音都不写）。
- 原始带封面的 Word / PPT / PDF 默认不入库；转 Markdown 或使用用户提供的匿名版，并清掉文件属性。
- **临时文件只放工作区**：解压、中间产物、转换脚本一律放在 `.workbuddy/tmp/` 下，**不要在工作区外**（如 `F:\Temp` 根目录）创建目录，也不要解压到仓库根或课程目录。
- 不要把老师课件、教材扫描、未公开试卷放进仓库。

## 做完必跑

```bash
python -I scripts/check_repo.py
```

有报错先修再结束任务。

检查通过后**直接 commit 并 push**，不需要事前征求确认。commit 用中文 conventional 风格，一次改动一个 commit。
