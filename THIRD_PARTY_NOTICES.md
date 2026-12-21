# 第三方字体与授权

本仓库中的 MIT 许可只适用于自行编写的代码、脚本及文档，**不是** OPPO、Apple、Google 或其他字体供应商字体的重新授权。

## OPPO Sans / OPlus Sans

OPPO 官方下载页：

- https://open.oppomobile.com/documentation/page/info?id=13223
- https://open.oppomobile.com/documentation/page/info?id=13254

OPPO Sans 4.0 官方页面声明可供个人和企业免费使用（含商用），同时明确列出不对字体进行改编或二次开发、不对外售卖、不向他方提供其他下载渠道、不用于违法用途。随包 OPPO Sans Fonts License Agreement 还要求保留版权与协议声明。

本仓库仅提供官方下载入口和保存在用户自己设备上的工作流，不将字体当作 open-source 或 OFL 字体进行公共镜像分发。`scripts/fetch_oppo_fonts.py` 记录官方 URL 和交付哈希，帮助用户核对来源。可变字重实例只保存于本地，不表示获得了改编、再发布许可。

## Apple SF Pro / PingFang

Apple 字体随 Mac 获得，相关使用范围受 Apple 许可约束。官方的字体页面与法律信息应从下列入口阅读：

- https://developer.apple.com/fonts/
- https://www.apple.com/legal/sla/

`scripts/build_apple_font.py` 仅从用户自己 Mac 上的既有字体工作，不提取、包含或传播 Apple 字体本体。生成的合并字体留在用户自己的目录中，不因此获得公共分发许可。未经授权，不得把合并结果上传到公共仓库或分发给他人。

## Google 等系统内置字体

不同固件中的 Roboto、Noto 等字体可能有各自的授权。不要以一个厂商的做法推及全部字体；随固件复制前，先保留其原始协议并单独核验。

