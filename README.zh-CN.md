# DCC-MCP FilmCraft

为 FilmCraft Web/WASM 和原生本地引擎提供实验性的 DCC-MCP Core 适配器、真正的 MCP stdio 服务，以及类型化浏览器 SDK。[English](README.md)

Python 适配器通过 Core 0.22.2 和官方 MCP SDK 提供 stdio 协议。浏览器模式注册 19 个工具，共享同一个编辑器页面；原生模式注册 18 个工具，共享一个官方 filmcraft-cli MCP 进程。两种模式分别提供 skill 和真实宿主验收。没有任意代码、任意宿主命令或 HTTP 控制网关。

## 安装官方 CLI

`dccmcp` 是 DCC-MCP 标准命令行控制面，`dcc-mcp-cli` 仅作为兼容别名保留；不要从旧版 Core 附带的传统 CLI 安装。

Linux 和 macOS：

```sh
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
cat install-cli.sh
sh ./install-cli.sh
```

Windows PowerShell：

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
Get-Content -Raw .\install-cli.ps1
& .\install-cli.ps1
```

WinGet 接受该包后，Windows 也可使用 `winget install --id DccMcp.DccMcpCli --exact`，macOS 可使用
`brew tap dcc-mcp/tap && brew install dccmcp`。使用 `dccmcp update` 保持 CLI
为当前版本。

## 安装并启用本适配器

在具备受支持 FilmCraft 运行时的环境中安装适配器包：

```sh
python -m pip install '.[browser]'
python -m playwright install chromium
```

通过 **stdio** 启动 Core MCP 服务，并在 MCP 客户端中启用该命令：

```sh
# 下载下方官方运行时 ZIP；适配器会校验精确哈希。
dcc-mcp-filmcraft serve --runtime-zip /path/to/filmcraft-web-0.7.2.zip
```

在 MCP 客户端中通过 **stdio** 配置并启动该命令；适配器不会向 CLI 实例注册表注册，
也不提供 MCP HTTP 端点。不要增加公开 HTTP 命令网关：本适配器没有 TCP
命令接口。默认打开可见编辑器；`--headless` 是显式自动测试选项。`--evidence-dir /path`
记录同一个页面，`--chromium /path` 可指定已安装的兼容 Chromium。
`dcc-mcp-filmcraft status` 显示协议与运行时要求。

使用[官方 FilmCraft v0.7.2 浏览器 ZIP](https://github.com/storytold/filmcraft/releases/download/v0.7.2/filmcraft-web-0.7.2.zip)，SHA-256 必须为 `48d4f48728fa6b5c028612a4b7f59a5832ff38d430c6a7bd417a2c77d75ae4f9`。适配器不会自动下载或安装运行时。需要 Python >=3.10，Core >=0.22.2,<0.23.0。wheel 包含浏览器 SDK、桥接脚本、tools.yaml 与工作流 skill；MCP prompts/get 可获取 filmcraft-browser。

## 原生本地模式

```sh
dcc-mcp-filmcraft serve --mode native \
  --native-cli /path/to/filmcraft-cli --workspace /path/to/filmcraft-work
```

使用官方 FilmCraft 0.7.2 或 0.12.0 CLI，在一个持久化原生引擎中创建、导入、编辑、变速、撤销重做、保存和重开项目，以及导出视频/音频。它是无窗口的本地引擎，不等同于桌面 GUI。没有启动 TCP 控制端口。原生 MCP 提供 filmcraft-native 工作流和 18 个工具，不提供 filmcraft_capture_view；浏览器的 19 工具与截图能力保留。

基础 Python 包无需 Playwright 或 Chromium；浏览器模式通过 `browser` extra 保留。
解释器由现有 DCC-MCP Runtime/启动配置选择，本适配器不另建 Python 运行时安装器。
省略 `--native-cli` 时，依次检查 `FILMCRAFT_CLI`、PATH 和官方 Craft Launcher
的 `installed.json` 及原生安装目录。`FILMCRAFT_LAUNCHER_DATA` 可指定绝对路径的便携数据目录。
显式路径无效时直接报错；`status` 只做文件系统发现，不启动程序。这些路径只是位置线索，
运行前仍须核验官方来源；不会安装、更新或解包 AppImage，也不代表已绑定桌面窗口。

启动参数中的工作目录由操作者指定，每个会话建立新的私有子目录。工具只接收本会话的虚拟路径和产物 ID。结束 stdio 后保留已保存的项目、导入媒体和导出文件；未保存的内存编辑随宿主进程结束。原生进程丢失后永久撤销执行，不会启动替代进程重放修改。

已审查的原生 0.12.0 模式新增显式参数：`filmcraft_reopen_project` 可传 `restart_native: true`。
它要求当前工程干净、所有本会话导出任务已终止，并核对保存文件、全部导入媒体、工作目录身份和 CLI 字节。
确认旧自有进程已退出后，才在保留的私有工作目录启动新自有进程，核对相同运行时身份并打开该保存文件。
任何不确定结果都会永久撤权，不会再次启动。默认仍在同一进程重开；浏览器模式明确拒绝该参数。
这是主动重启，不是丢失进程后的恢复、任意工程导入或跨机媒体打包。新能力仍待精确 head 的 Linux 原生 CI 验收。

原生文件读取会核对打开的文件描述符与已检查文件的身份，并重新检查会话目录；发现读取期间的文件替换或变化时，在发布产物字节前拒绝读取。这不是针对恶意并发写入者的沙箱，工作目录仍须由操作者控制。

原生 CI 在执行前核验官方 Linux 发行包和 CLI 文件的 SHA-256；适配器不自动安装软件。旧 Linux 基线为 0.7.2，当前 CI 固定 0.12.0。Windows 0.12.0 已通过完整无界面视频/音频工作流，以及 PhotoCraft PNG 导入、原生保存重开和 H.264 导出；macOS 原生和桌面 GUI 仍未验收。跨平台单元测试不能代替宿主实测。历史桌面 GUI 启动遇到云桌面 X11 共享内存绘制错误，尚未接入适配器。[完整模式对照与边界](docs/native-mode.md)。

## 已实现能力

- 创建空项目、导入授权媒体字节、创建和重命名序列
- 对视频及关联音频变速、撤销/重做、读取真实时间线
- 保存原生 .fcproj，校验其完整性并在同一会话重新打开
- 原生导出 H.264/MP4（带音频）和 WAV，观察和取消本会话导出任务
- 只有成功结束的导出才能读取；文件以 SHA-256 产物 ID 返回，每次最多读取 256 KiB
- 捕获同一编辑器截图；保留超时/取消请求的原始回执
- 拒绝越界参数、额外参数、任意代码、非本会话文件或任务、路径穿越、覆盖和并行修改

媒体导入最多 16 MiB，单个导出产物读取最多 32 MiB（不是磁盘导出的硬配额），产物缓存总量最多 128 MiB。没有工具可读写任意操作系统路径或访问任意 URL。Core 调度前增加完整 JSON Schema 校验。

## 会话与安全边界

Playwright 的私有管道连接固定页面函数；导航后永久撤销执行权限。仅用于静态文件的 loopback 服务提供已校验的官方运行时与适配器脚本，没有命令、上传、文件浏览或代理路由。禁止跨来源网络请求。启动的是适配器自己的新浏览器页面，不会接管任意现有用户标签。

浏览器派发前取消不会执行。派发后取消/超时不等于宿主取消或回滚，必须核对原始回执，不得重试修改。回执核对只使用原页面保留的闭包；页面销毁时报告结果不确定，不能在新页面重新获得权限。

原生重开要求导入媒体仍在同一会话中；.fcproj 并非媒体打包文件。上游没有原子的版本比较并执行机制，工具工作时不要同时手动编辑。disconnect 只关闭类型化客户端并保留页面；终止 stdio 进程会关闭临时浏览器，请先读取所需产物。

这是未发行的有边界集成，没有实现 Core 网关发现、桌面 TCP、WASI 或跨重启恢复。未创建上游 fork、新凭证、release、merge 或部署。[MCP 验收证据](docs/mcp-acceptance.md)；[浏览器边界](docs/browser-boundary.md)。

[生态边界与包发布准备](docs/ecosystem-integration.md)。

## 验证

```sh
npm ci --ignore-scripts
npm run check && npm test && npm run typecheck
python -m pip install -e '.[dev]'
python -m pytest
python -m playwright install chromium
python tests/mcp-e2e.py --runtime-zip /path/to/filmcraft-web-0.7.2.zip
python tests/mcp-lifecycle.py --runtime-zip /path/to/filmcraft-web-0.7.2.zip
```

媒体验收需要 FFmpeg/ffprobe，使用自制校准视频和声音，独立解码验证变速后的图像和音频；不冒充主观听音验证。官方系列库存包含 13 个有浏览器发行包的 Crafting Apps，但并非每个都提供相同的 JS API。已有 PhotoCraft/PdfCraft 仓库继续复用。
原生取消验收单独使用 20 秒、1280×720 的程序化视频，避免短小的影音校准导出在取消请求到达前完成；仍严格要求终态已取消，并拒绝读取取消产物。
