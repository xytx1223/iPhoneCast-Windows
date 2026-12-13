# Third-party notices · iPhoneCast

iPhoneCast 应用自有部分包括 Windows 启动器、中文显示窗口、网卡选择、实时统计、时钟换算、运行环境准备、构建和测试代码。源代码与修改按随附 `LICENSE`（GPL-3.0-only）发布。仅供在获准的设备和内容上使用。与 Apple 无隶属或认证关系。

## 协议层

`app/iphone_mirror/` 来自 [0xCodez/iphone-mirror-windows](https://github.com/0xCodez/iphone-mirror-windows/tree/453a8db9fa5f4e5c8e5c43c62f6433a683501bd4) 的 GPL-3.0 代码，保留其许可和 `app/licenses/playfair-LICENSE.md`。感谢作者及 UxPlay、RPiPlay、shairplay 社区。未使用该项目的 UI、远程控制、设置文件和安装程序。没有启动、调用或分发 uxplay-windows。

2026-12-12 的适配包含单网卡广播、同子网来源限制、媒体和控制连接匹配、单镜像会话、负载上限、时间探测、画面时间戳匹配、低积压解码与断线清理。clock.py 为新增代码。协议处理使用开源实现，不能保证所有 iOS 版本、应用或受保护内容兼容。

## 运行依赖

运行时依赖见 `app/requirements.txt`，使用 Windows x64 CPython 3.12。离线构建保留 Python 和各依赖包内随附的许可证。主要项目包括 Python、PyAV / FFmpeg、pygame-ce / SDL、NumPy、psutil、python-zeroconf、ifaddr、cryptography、cffi、pycparser 和 sounddevice。上游源码和许可证入口分别见 https://www.python.org/downloads/release/python-31210/ 和各个 PyPI 项目页。
