# 如何补一门课

完整约定在 [docs/conventions.md](docs/conventions.md)，入库步骤在 [docs/ingest.md](docs/ingest.md)。Agent 从 [AGENTS.md](AGENTS.md) 进。

最短路径：

1. 把课加进 [`docs/catalog.json`](docs/catalog.json)
2. 复制 [`_template/course/README.md`](_template/course/README.md) 到 `{学期}/{序号}.{课程名}/README.md`
3. `python -I scripts/render_indexes.py`
4. 打码后再放作业；`python -I scripts/check_repo.py`

开源前：去姓名学号教师与组员名单；不上传课件和未公开试卷；代码不要打 zip；单文件尽量小于 50MB。
