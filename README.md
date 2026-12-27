# 次元映画 Studio · 应用更新桥接仓库

本仓库是 **次元映画 Studio（Windows 本地 AI 视频工作台）** 的官方更新桥接与发布说明仓库：应用读取根目录的签名清单 `update.json`，获取最新版本、更新说明与下载线路并完成更新。

- 应用项目：`h3-tela-studio`
- 当前版本：**v3.9.3（3.0.3）**
- 更新清单：`update.json`（RSA-2048 + SHA-256 签名，客户端用 `bridge/update-trust.json` 验签）
- 更新线路：
  - `https://gh-proxy.com/https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
  - `https://ghproxy.net/https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
  - `https://fastly.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json`
  - `https://gcore.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json`
  - `https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
- 更新包：`update-v3.9.3.zip`（688 KB，16 个程序文件；SHA-256 `8f64f42e6180b1c909bbab29ba5700ecc153cc49e8289b5c6b6f2bfc92dec324`）
  - 直链：`https://qu.ax/x/x5jyU.zip`（请求头需带 `Referer: https://qu.ax/x5jyU`）
  - 更新日期：2026-12-28
  - 更新说明：[`releases/v3.9.3/notes.md`](releases/v3.9.3/notes.md)
  - 本版内容：参考页二采分辨率可设置（默认 / 720P / 1080P / 2K，按一采尺寸显示实际输出宽高并透传 `upscale_factor`）；编码器常驻内存按本机总内存校验阈值；显存预算、编码器常驻、额外启动参数与采样预览运行中切换即时生效；成片逐帧画面质检（识别单帧闪烁与荧光色块/偏色）；豆包 MCP 自定义连接器使用 `webui\mcp_server.py` 绝对路径参数；Spectral / LiteCa 提速排除范围与设置页文案一致。

## 目录结构

```
update.json                      # 当前版本签名清单
bridge/update-sources.json       # 多线路更新源
bridge/update-trust.json         # 验签公钥
releases/v3.9.3/release.json     # v3.9.3 元数据
releases/v3.9.3/notes.md         # v3.9.3 更新说明
tools/publish_update.py          # 发布工具：pack / release / verify
docs/UPDATE_GUIDE.md             # 发版流程
```

## 使用方式

1. 在界面左下角/页脚点击 **「更新检查」**，或等待应用启动后自动检查。
2. 有新版本时，应用显示版本说明与可用下载线路，按顺序自动回退线路下载、断点续传。
3. 下载完成后校验清单签名、整包 SHA-256 与包内每个文件哈希，然后一键安装并重启。
4. 安装时自动备份旧文件，失败回滚；模型、素材、历史作品、缓存和设置保持不变。

## 发布流程

详见 [`docs/UPDATE_GUIDE.md`](docs/UPDATE_GUIDE.md)：

1. 用 `tools/publish_update.py pack` 对比新旧纯净包目录，生成带签名 `manifest.json` 的增量更新 zip。
2. 把增量 zip 上传到 HTTPS 直链托管（目前使用 qu.ax 永久直链）。
3. 用 `tools/publish_update.py release` 生成 `update.json`、`releases/<版本>/release.json` 与 `notes.md`。
4. 提交到本仓库 `main` 分支，应用在下一次检查更新时获取新版本并完成下载、验签、安装。

## 安全

- 清单使用 **RSASSA-PKCS1-v1_5 + SHA-256** 签名；私钥仅保存在发布者本机，不在仓库与发布包中。
- 客户端只接受 HTTPS 线路（本机 `127.0.0.1` 自测需设置 `TELA_UPDATE_TEST=1`），并校验清单签名、包大小、SHA-256、包内每个参与更新的文件哈希与路径白名单。
- 仓库内不存放用户数据、账号、模型权重或私钥。

## 说明

- `update.json` 结构：`{"manifest": "<base64 清单 JSON>", "signature": "<base64 RSA 签名>"}`。
- 更新包格式：zip 内 `manifest.json` + `payload/<相对路径>` 文件；客户端逐文件校验大小与 SHA-256，白名单之外的任何文件都会被拒绝。
- 更新器设计参考 tela / 花果山画布的签名增量更新机制。
