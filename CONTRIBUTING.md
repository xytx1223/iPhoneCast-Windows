# Contributing to iPhoneCast

感谢你愿意改进 iPhoneCast。Bug 报告、真机兼容性记录、文档修正和代码贡献都欢迎。

## 开始之前

- 先搜索现有 Issue，避免重复报告。
- 安全漏洞不要公开提交，请阅读 [SECURITY.md](SECURITY.md)。
- 不要在 Issue、日志或截图中公开密码、令牌、配对密钥、私人 IP、通知内容或私人画面。
- 涉及 AirPlay 协议改动时，请说明来源、许可证和测试方法。不要提交来源不明或许可证不兼容的代码。

## 本地开发

需要 Windows 10/11 x64 和 Python 3.12 x64：

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --disable-pip-version-check --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r app\requirements.txt
.venv\Scripts\python.exe -m compileall -q app build
Set-Location app
..\.venv\Scripts\python.exe -m unittest -v
```

mDNS 集成测试默认跳过。需要验证真实发现流程时：

```powershell
$env:XIAOGUANGCAST_NETWORK_TESTS = "1"
..\.venv\Scripts\python.exe -m unittest -v
```

## 真机测试记录

报告兼容性或帧率时，请尽量提供：

- iPhone 型号和 iOS 版本；
- Windows 版本、CPU/GPU、显示器分辨率与刷新率；
- 路由器连接方式：2.4 GHz、5 GHz、6 GHz、电脑有线或无线；
- 测试内容：静止画面、快速滚动、本地视频或游戏；
- 持续时间；
- 界面显示的收到、解码、提交三项数据；
- 是否有声音、断线、黑屏、花屏或明显延迟。

不要只写“很流畅”或“不到 60 帧”。模拟测试、真机测试和显示器实际刷新是三件不同的事，记录时请分开说明。

## Pull Request

- 一个 PR 尽量只解决一个问题。
- 说明改动原因、影响范围和测试结果。
- 新增或修改协议、网络、安全、构建逻辑时，必须补充测试或说明为什么无法自动测试。
- 不要提交 EXE、ZIP、Python 运行环境、下载的依赖、日志、录屏或个人配置。
- 不要把真实密钥、令牌、域名、IP 地址或私人仓库信息写进代码和测试。
- 保持 GPL-3.0-only 许可证兼容，并更新 `THIRD_PARTY.md` 中的第三方来源。

提交贡献即表示你有权按本项目许可证提供该贡献。
