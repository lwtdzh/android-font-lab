# 本地字体工作区（不公开上传）

此目录保存用户自己的 OPPO、Apple 字体和 `.itz` 包。`.gitignore` 排除其中所有二进制文件，只保留本说明和 `SHA256SUMS.txt`，避免受限字体进入公开 Git 历史。

OPPO 字体可以通过 `scripts/fetch_oppo_fonts.py` 从官方来源重新下载；Mac 字体应由用户自己 Mac 上的 `scripts/build_apple_font.py` 构建。Google Action 和发布前本地测试也会检查这一点。

历史工作目录只作为使用者自己的备份位置，不是脚本依赖。更新或替换这些本地文件后，应同步重新计算 `SHA256SUMS.txt`，避免记录与实际文件不符。

