# 云计算系统

| 项目 | 内容 |
|------|------|
| 学期 | 大三上【2025-2026秋】 |
| 学分 | 2 |
| 类别 | 专业基础课 |
| 成绩构成 | （待补） |
| 环境 | Hadoop 伪分布式、HDFS、HBase、Java 8、MySQL、头歌（EduCoder）平台 |

## 怎么学

- 两次实验从「把环境搭起来」到「往上跑应用」：
  1. **HDFS 与 Hadoop 平台**——环境变量（`JAVA_HOME` / `HADOOP_HOME`）、SSH 免密登录、五个配置文件（`hadoop-env.sh`、`core-site.xml`、`hdfs-site.xml`、`mapred-site.xml`、`yarn-site.xml`），再到 HDFS 基础/高级命令与 Java API 读写删文件
  2. **HBase 与数据清洗**——HBase 表结构与 RowKey 设计，用 MapReduce 清洗电信话单与招聘数据（`LogMR`、`DBHelper`、`JsonMap` 等类）
- 第一份报告的配置参数（`hdfs-site.xml` 的副本数、`core-site.xml` 的 `fs.defaultFS`）可以直接照抄搭单机环境。
- 第二份报告的关键在处理：解析日志/JSON、清洗脏数据、写回 MySQL。
- 实验在头歌平台上提交，报告里附了各章评测通过截图（已裁掉个人卡片）。

## 作业与实验清单

| 序号 | 名称 | 本仓库路径 | 备注 |
|------|------|------------|------|
| 1 | 实验一 HDFS 与 Hadoop 平台 | [lab/实验一-HDFS与Hadoop平台.md](lab/实验一-HDFS与Hadoop平台.md) | 19.6KB；40 小节、14 图、51 段代码（shell / 配置 / Java） |
| 2 | 实验二 HBase 与数据清洗 | [lab/实验二-HBase与数据清洗.md](lab/实验二-HBase与数据清洗.md) | 16.3KB；15 小节、3 图、16 段代码（Java 为主） |
| — | 报告插图 | [lab/media/](lab/media/) | 17 张：配置截图、命令输出、评测结果 |

## 本仓库有什么

- 两份完整报告：环境搭建全流程 + HBase/MapReduce 数据清洗
- 51 + 16 段代码：`export` 环境变量、xml 配置、`hdfs dfs` 命令、HDFS Java API、MapReduce 清洗类
- 五个 Hadoop 配置文件的完整参数
- 头歌平台各章评测通过截图（关卡名称 + 通过状态 + 耗时，个人信息已裁）

## 本仓库没有什么

- **PDF 版本**（第一次实验 909KB、第二次实验 747KB）：与 docx 同内容
- 空白模板（`实验报告模板-改制的.docx`）
- 空的 `.docx`（0 字节）
- 原始 docx（文件名含班级、学号、姓名）

## 说明

原报告有两份 docx，是**两个不同实验**（HDFS / HBase+数据清洗），不是版本副本，均归档。
