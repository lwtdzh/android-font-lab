# 脚本说明

## 依赖

仅创建并检查字体包需要 Python 3、`fonttools` 和 `Pillow`：

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

设备操作另需 `adb` 和手机自身可用的 `su`。远程发布只用本地现有的 GitHub 身份，不把凭据写入任何脚本或仓库。

## `build_itz.py`

从原始 TTF 或字体已有的可变轴构建 Vivo `.itz` 包。`--title` 同时决定描述文件的标题以及压缩包内的 TTF 文件名；`--package-id` 是本地 AI 字体兼容路径的 A4 前缀 ID。

```sh
.venv/bin/python scripts/build_itz.py build \
  --ttf '/path/to/font.ttf' \
  --title '我的字体' \
  --package-id A4991002 \
  --output build/my-font.itz
```

`--weight 500` 使用原生可变轴产生 Medium。省略 `--weight` 时不对字体进行实例化。自动计算并打印内置 TTF 与包的 SHA-256，不在原文件上写入。

## `install_vivo_itz.py`

把单个 `.itz` 推入 ADB 可见的设备目录，修改其所有者为 `u0_a237`（仅在当前验证了该 UID 的 V2419A 上默认启用）、停止主题 App 并复制包。文件安装完成后脚本立即结束，不会通过 ADB 启动主题 App、进入字体页、选择或应用字体。后续扫描和应用由用户自行决定。

```sh
python3 scripts/install_vivo_itz.py build/my-font.itz --serial ADB_SERIAL
```

不传 `--serial` 时只接受恰好一台已连接设备。`set -e` 等价的子进程错误会让工具终止；不使用不受限的 shell 拼接执行用户路径。

## `fetch_oppo_fonts.py`

从 OPPO 官方 URL 下载原版 SC、TC、许可协议，记录 SHA-256，验证 ZIP CRC 与 TTF 内的字重轴。不会覆盖不同内容的已有文件。

## `build_apple_font.py`

源自之前在 Mac 上实际构建 Mac System Font 的脚本，支持 `FONT_WEIGHT=400/500/600`。它从用户自己机器上的 `/System/Library/Fonts/SFNS.ttf` 和 AssetsV2 的 PingFang TTC 读取字体，在目标路径新建合并 TTF。

## 测试

```sh
python3 -m unittest discover -s tests -v
.venv/bin/python scripts/verify_repository.py
```

没有手机连接时也可以运行全部仓库级测试。

