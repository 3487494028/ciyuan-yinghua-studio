# 次元映画 Studio · 应用更新桥接仓库

本仓库是 **次元映画 Studio（Windows 本地 AI 视频工作台）** 的官方更新桥接与发布说明仓库：应用会读取根目录的签名清单 `update.json`，拿到新版本号、更新说明与**国内加速下载线路**后完成更新。

- 应用项目：`h3-tela-studio`（内部版本号三段式，如 `2.7.1` = `v3.5.1`）
- 当前基线：**v3.5.1（2.7.1）**
- 更新清单：`update.json`（RSA-2048 + SHA-256 签名，客户端用 `bridge/update-trust.json` 验签）
- 国内加速线路（已实测 2026-12-26 可用）：
  - `https://gh-proxy.com/https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
  - `https://ghproxy.net/https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
  - `https://fastly.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json`
  - `https://gcore.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json`
  - GitHub 直连（备用）：`https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`

## 目录结构

```
update.json                      # 当前线上版本清单（已签名，应用读这个）
bridge/update-sources.json       # 应用内置的多线路更新源（国内加速优先）
bridge/update-trust.json         # 应用内置的验签公钥（modulus / exponent）
releases/v3.5.1/release.json     # v3.5.1 基线元数据（版本、日期、整包大小/SHA256、加速线路）
releases/v3.5.1/notes.md         # v3.5.1 更新说明
tools/publish_update.py          # 发布工具：生成并签名 update.json / 发布新版本
docs/UPDATE_GUIDE.md             # 每次发版如何更新仓库、如何生成更新包
```

## 使用方式（用户侧）

1. 使用 v3.5.1 及以上版本（内置本仓库更新源与公钥）。
2. 点击界面页脚的 **「更新检查」**，或等待应用启动后自动检查。
3. 有新版本时，应用显示版本说明与可用下载线路，自动选择最快的国内加速线路下载并校验；下载完成后可一键安装并重启。

> 更新只替换程序文件（`webui/*.py`、`webui/static/*`、`webui/update-*.json` 等），不会碰你的模型、素材、历史作品、缓存和设置。

## 发布者：每次更新如何发到本仓库

详见 [`docs/UPDATE_GUIDE.md`](docs/UPDATE_GUIDE.md)。简要流程：

1. 本机运行 `tools/publish_update.py release ...`，传入新版本号、更新说明、更新包/整包；脚本用本机私钥（**不在本仓库**）生成新的 `update.json` 与 `releases/<版本>/` 文件。
2. 把生成的 `update.json`、`releases/<版本>/`、`bridge/` 提交到本仓库 `main` 分支。
3. 把更新包（或完整安装包）上传到 GitHub Releases 对应 tag，或填入手动指定的国内直链镜像。
4. 应用下一次检查更新时就会收到新版本信息并走国内加速线路下载。

## 安全

- 清单使用 **RSASSA-PKCS1-v1_5 + SHA-256** 签名；私钥只保存在发布者本机 `F:\llama\tela-studio\_publish\`，不进仓库、不进发布包。
- 客户端只接受 HTTPS 线路（本机 `127.0.0.1` 自测需显式设置 `TELA_UPDATE_TEST=1`），并校验清单签名、包大小、SHA-256、包内每个文件的哈希与路径白名单。
- 仓库不存放任何用户数据、账号、模型权重或私钥。
