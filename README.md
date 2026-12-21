# Android Font Lab

面向个人研究、备份和自有设备的 Android 字体实践仓库。重点是**可复现、可回滚、按机型核验**，而不是把某台手机上的做法宣称为通用方法。

## 内容

- [方法总览：不同品牌、Root 与非 Root 路径](docs/overview.md)
- [Vivo：完整的本地主题字体交接手册](docs/vivo.md)
- [字体授权与公开分享的边界](docs/licensing.md)
- [仓库脚本速查](docs/scripts.md)

`docs/` 提供知识，`scripts/` 提供可运行实现，`artifacts/` 保存你自己的字体和主题包。`artifacts/` 中只提交说明与校验清单，字体二进制默认只留在本地。

## 快速开始（Vivo / 自有 Root 设备）

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 从本地字体生成 .itz，不改动原字体。
.venv/bin/python scripts/build_itz.py build \
  --ttf artifacts/OPPO/'OPPO Sans 4.0.ttf' \
  --output build/ColorOS17.itz \
  --title 'OPPO Sans 4.0' \
  --package-id A4991002

# 只执行文件安装和扫描；最后由用户在 i主题中点击应用。
python3 scripts/install_vivo_itz.py build/ColorOS17.itz
```

要使用 Medium，可在上述构建命令后添加 `--weight 500`。此功能仅使用字体已有的可变字重，不做人工描边或合并。

也可以从 OPPO 官方地址重新获取字体：

```sh
.venv/bin/python scripts/fetch_oppo_fonts.py --output artifacts/OPPO
```

## 已验证的个人环境

- Vivo V2419A / Android 16 / Funtouch 16.0 / SukiSU Ultra 4.3.0。
- OPPO Sans 4.0 官方 SC/TC 可变字体，原生 `wght=100–700`。
- 简体主字体：`wght=100–700`、覆盖英文、数字、简体以及大量繁体码位；TC 包用于繁体地区字形。
- 官方字符串和 cmap 实测：简体主字体 GB2312 汉字 6861/6861；TC 繁体包 Big5 汉字 13063/13063。
- Mac System Font 合并脚本使用本机 SF Pro 与 PingFang，支持通过 `FONT_WEIGHT` 选择 400、500 等字重。

Vivo 机制和软件包扫描、字体应用技巧见[交接手册](docs/vivo.md)。OPPO Medium 包的当前设备状态如实记录在哪里，不把预览、数据库条目或扫描成功等同于字体已经全局生效。

## 为什么不上传字体二进制

本仓库公开的是方法、脚本、预览和来源。OPPO 官方条款不允许改编字体或提供其他下载渠道；Apple 字体也不是可以自由公共再分发的开源字体。因此仓库使用官方链接与本地构建，不将受限字体、`.itz` 或其二进制变体提交到公开 Git 历史。

## 许可证

本仓库自行编写的文档和脚本采用 [MIT License](LICENSE)。这不改变第三方字体的独立授权，详见[第三方声明](THIRD_PARTY_NOTICES.md)。
