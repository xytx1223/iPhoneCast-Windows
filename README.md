# iPhoneCast for Windows

[English](README.en.md)

iPhoneCast 是一个面向 Windows 的开源 AirPlay 屏幕镜像接收器。iPhone 和电脑连接同一个可信局域网后，可以直接在 iPhone 控制中心选择「屏幕镜像」，不需要在手机上安装额外 App。

> **当前状态：1.2.0-alpha.2，尚未正式发布。**
>
> 2026-12-13 的一次真机测试中，非 120 Hz iPhone 通过家里 Wi-Fi 投到 Windows，画面为 500×1080，收到/解码约 55–56，提交 55–57 FPS，解码队列 0、错误 0。这只是单台设备、短时滑动的结果，不能证明所有环境都能稳定 60 FPS，更不能证明 120 FPS。旧的未签名二进制曾被 Defender 以机器学习启发式规则拦截，原因尚未完全查明；在完成安全复核前，不应分发旧二进制文件。

![iPhoneCast等待连接界面](docs/assets/waiting-screen.png)

## 功能

- 使用 iPhone 系统「屏幕镜像」投屏到 Windows
- 中文界面，支持网卡选择、全屏和静音
- 分别统计收到的视频包、成功解码帧和提交给显示系统的新帧
- 显示投屏延迟估计、电脑处理耗时、解码队列和帧间隔诊断
- 平滑与低延迟两种画面调度模式
- 可向发送端声明最高 60 FPS 或 120 FPS；实际发送帧率由 iPhone、内容和网络决定
- 接收身份在每次运行时临时生成，不把配对凭据写入磁盘
- 默认只接受所选网卡同一子网内的连接

## 系统要求

- Windows 10/11 x64
- Python 3.12 x64（从源码运行时）
- iPhone 与电脑位于同一个可信家庭局域网
- 路由器需要允许设备间通信和 mDNS；访客网络、AP 隔离可能导致找不到接收器

目前只处理 H.264 镜像。受保护视频、部分 App 内容或不兼容的 iOS 版本可能黑屏或无法连接。

## 从源码运行

在 PowerShell 中进入仓库根目录：

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --disable-pip-version-check --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r app\requirements.txt
.venv\Scripts\python.exe app\iphonecast.py
```

`app/requirements.txt` 中的哈希对应 Windows x64 依赖包。不要在不了解来源的情况下删除哈希校验，也不要关闭 Windows 安全防护来运行程序。

启动后：

1. 确认窗口显示的网卡和局域网 IP 正确；不对时按 `N` 切换，按 `R` 重试。
2. Windows 防火墙询问时，只允许**专用网络**，不要放行公用网络。
3. 在 iPhone 控制中心打开「屏幕镜像」，选择「iPhoneCast」。
4. 结束时在 iPhone 上停止镜像，或在电脑窗口按 `Esc` 退出。

## 快捷键

| 按键 | 功能 |
| --- | --- |
| `F11` / 双击 | 切换全屏 |
| `Esc` | 退出全屏或关闭程序 |
| `F` | 连接前切换声明上限 60 / 120 FPS，重新连接后生效 |
| `B` | 切换平滑 / 低延迟模式 |
| `D` | 显示或隐藏详细诊断 |
| `H` | 显示或隐藏统计栏 |
| `M` | 静音 / 取消静音 |
| `N` | 切换网卡 |
| `R` | 重新扫描网卡并重试 |

## 帧率说明

界面中的三个数字含义不同：

- **收到**：过去 1 秒收到的视频包数量；
- **解码**：过去 1 秒成功解码的画面数量；
- **提交**：过去 1 秒提交给显示系统的新帧数量。

提交帧数不等于显示器实际刷新次数，程序也不会用重复绘制旧帧来凑帧率。声明 120 FPS 只是告诉发送端接收能力，不代表 iPhone 一定会以 120 FPS 发送。详细测试记录和限制见 [docs/TESTING.md](docs/TESTING.md)。

## 隐私与安全

- 投屏只应在可信家庭局域网中使用，不要做端口转发，不要在公共 Wi-Fi 上运行。
- 当前版本没有用户身份验证；同子网限制不能替代配对确认或访问控制。
- 程序不保存屏幕画面。会话身份和密钥在内存中临时生成。
- 通知也可能被投到电脑上，投屏前建议开启 iPhone 专注模式。
- 安全问题请按 [SECURITY.md](SECURITY.md) 私下报告，不要在公开 Issue 中贴密钥、令牌或私人网络信息。

## 开发与测试

```powershell
.venv\Scripts\python.exe -m compileall -q app build
Set-Location app
..\.venv\Scripts\python.exe -m unittest -v
```

mDNS 发现集成测试需要真实多播环境，默认跳过。需要时可设置：

```powershell
$env:XIAOGUANGCAST_NETWORK_TESTS = "1"
..\.venv\Scripts\python.exe -m unittest -v
```

构建脚本位于 `build/`。正式发布前必须完成 [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) 中的真机、安全和签名检查；不要把 EXE、ZIP、运行环境或依赖包提交进源码仓库。

## 参与贡献

欢迎提交 Bug 报告、真机兼容性记录和代码改进。提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。报告帧率问题时，请同时提供 iPhone 型号、iOS 版本、Windows 版本、显示器刷新率、网络连接方式，以及界面上的收到/解码/提交三项数据。

## 许可证与来源

iPhoneCast以 [GPL-3.0-only](LICENSE) 发布。协议层包含并改编了其他 GPL-3.0 开源项目代码，来源和归属见 [THIRD_PARTY.md](THIRD_PARTY.md)。

本项目与 Apple Inc. 没有隶属、赞助或认证关系。AirPlay、iPhone 等名称和商标归其各自权利人所有。使用者应只在自己有权使用的设备和内容上运行本软件。
