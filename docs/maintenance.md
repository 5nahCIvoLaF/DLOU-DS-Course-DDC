# 文档维护机制

原则：**课程名单以 `docs/catalog.json` 为准；公开页面由脚本生成；每次入库用 `check_repo.py` 收口。**

## 触发 → 要改的文件

| 发生了什么 | 改哪里 | 再跑 |
|------------|--------|------|
| 新学期仍用现成文件夹 | 一般不用改文件夹名 | — |
| **新加一门课** | `docs/catalog.json`；`_template/course/README.md` 复制到课程目录 | `render_indexes.py` → `check_repo.py` |
| 课里新归档作业 | 课程 `README.md` 的清单；必要时改 catalog 的 `status` / `status_text` | `render_indexes.py`（若改了 catalog）→ `check_repo.py` |
| 用户给匿名版 PPT/PDF | 课程 `homework/` 或 `lab/`；课程 README 清单 | `check_repo.py` |
| 致谢加一个人 | 根目录 `README.md` 致谢表**追加一行** | 目视三列表头还在 |
| 打码词表有新名字 | **只写** `docs/local/pii-needles.md`（gitignore） | `check_repo.py` |
| 改命名规则 / 入库步骤 | `docs/conventions.md` 或 `docs/ingest.md`；必要时改 `AGENTS.md` | — |
| 学年/年级不是 2023 级 | 先和用户确认，再改学期文件夹名 + catalog 里所有 `path` | `render_indexes.py` |

不要做的：

- 不要手改各学期 `README.md` 里的课程表（下次渲染会被覆盖）
- 不要手改 `docs/catalog.md`（生成物）
- 不要把 `docs/local/pii-needles.md` 提交到 git
- 不要为了「看起来完整」去编未给出的课

## 脚本

| 脚本 | 作用 |
|------|------|
| [scripts/render_indexes.py](../scripts/render_indexes.py) | `catalog.json` → `docs/catalog.md` + 八个学期 README |
| [scripts/check_repo.py](../scripts/check_repo.py) | 学期/课程目录与 catalog 对齐；扫描 PII；检查致谢表表头 |

在仓库根目录执行，用 `python -I`（不读取解压目录里的本地包）。

## 建议节奏

1. 用户丢材料或口令  
2. 按 [ingest.md](ingest.md) 入库  
3. 更新 catalog / 课程 README / 致谢（按上表）  
4. 渲染索引  
5. 检查脚本通过再结束
