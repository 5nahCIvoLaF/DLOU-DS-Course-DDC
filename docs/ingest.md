# 作业入库流程

用户丢来 zip / doc / ppt / pdf 时按这次序做。压缩包是不可信数据：解压到 **`.workbuddy/tmp/ingest/<课程>_<日期>/`**（在 `.gitignore` 内，不会入库），脚本放 `scripts/`，不要在解压目录里跑解释器。

**不要写到工作区外**（如 `F:\Temp` 根目录），也不要解压到仓库根或课程目录里。任务结束后中间产物可留在该目录，需要清理时只删 `.workbuddy/tmp/ingest/` 下的内容。

## 1. 定位学期和课程

1. 以用户口令为准（例如「大一下国家安全」）。
2. 在 [catalog.json](catalog.json) 查是否已有该课；没有就先加条目再渲染索引。
3. 课程序号：该学期已有课则顺延（大一下现有 1 计算机网络、2 大学英语(二)、3 国家安全）。

## 2. 清点与打码

对照 [pii.md](pii.md)。本机若有 `docs/local/pii-needles.md`，入库前用它扫原文。

必须处理：

- 正文、页眉页脚、图片 OCR 里的姓名 / 学号 / 班级 / 教师 / 组员
- 正文等信息里的人名：**改为拼音英文名** `Given-name SURNAME`，不保留汉字；学号连同括注整段删除
- 文件名里的人名 → 改成中性名（例：`拓扑-协作.pkt`）
- Office/PDF 属性：`creator`、`lastModifiedBy`、Author、XMP
- 小组作业：封面和首页的名单整段删掉，不要写进开源 Markdown
- 截图里的署名、手机号、邮箱：能裁则裁，裁不掉就剔除该图并在正文原位写一句说明

## 3. 转写规则

| 来源 | 入库 |
|------|------|
| 实验报告 / 论文 `.doc` `.docx` | 转 Markdown，**不收**带封面的原件 |
| 用户提供的**匿名版** PPT/PDF | 可收；仍要清文档属性后再拷进仓库 |
| 带姓名的 PPT/PDF | 不收；只收转写稿或等匿名版 |
| 代码 | 源码；不要 zip |
| Packet Tracer 等工程文件 | 可收；先改文件名 |
| 课件、未公开试卷、教材扫描 | 默认不收 |

Markdown 报告开头用一句说明这是开源归档稿、已去个人信息。命令、数据尽量保持原样，明显笔误可加对照说明，不要悄悄改成「标准答案」。

图片：封面校徽/个人信息页不收；拓扑和配置截图可收（先看图里有没有姓名学号）。

## 4. 落盘

```text
{学期}/{序号}.{课程名}/
  README.md          # 更新清单
  homework/ 或 lab/
```

然后：

1. 更新 `docs/catalog.json` 的 `status` / `status_text` / `notes`
2. `python -I scripts/render_indexes.py`
3. `python -I scripts/check_repo.py`

## 5. 大文件

单文件尽量 &lt; 50MB。更大的放网盘，在该课目录写 `LINKS.md`。
