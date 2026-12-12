# 本机词表（不进 git）

把检索词放在同目录的 `pii-needles.md`，一行一条，`#` 开头为注释。

`scripts/check_repo.py` 会读取该文件，扫仓库里的路径和文本。此文件已写入 `.gitignore`，**不要提交**。

公开规则见 [../pii.md](../pii.md)。
