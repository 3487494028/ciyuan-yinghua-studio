# 次元映画 Studio · 应用更新桥接仓库

本仓库是 **次元映画 Studio（Windows 本地 AI 视频工作台）** 的官方更新桥接与发布说明仓库：
应用会定时/手动读取仓库根目录的签名清单 `update.json`，拿到新版本号、更新说明与**国内加速下载线路**后完成更新。

- 应用项目：`h3-tela-studio`（内部版本号三段式，如 `2.8.0` = `v3.6.0`）
- 当前线上版本：**v3.6.0（2.8.0）**，最低可在线升级版本 **2.7.1（v3.5.1）**
- 更新清单位置：`update.json`（RSA-2048 + SHA-256 签名，客户端用内置公钥 `bridge/update-trust.json` 验签）
- 国内加速线路（更新源清单，已实测 2026-12-26 可用）：
  - `https://gh-proxy.com/https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
  - `https://ghproxy.net/https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
  - `https://fastly.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json`
  - `https://gcore.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json`
  - GitHub 直连（备用）：`https://raw.githubusercontent.com/3487494028/ciyuan-yinghua-studio/main/update.json`
- v3.6.0 增量更新包：`update-v3.6.0.zip`（4.3 MB，17 个文件，仅替换程序文件；SHA-256 `4cd40e50f9945067a98d92d0665bc6b4c9e7906d2cc4dcba4d951d1a6858a699`）
  - 国内直链：`https://qu.ax/x/lgZIH.zip`（永久有效；下载请求需带 `Referer: https://qu.ax/lgZIH`，应用已内置）
  - 备用地址：`https://github.com/3487494028/ciyuan-yinghua-studio/releases/download/v3.6.0/update-v3.6.0.zip`（同步上传 GitHub Release 后可用）

## 目录结构

```
update.json                      # 当前线上版本清单（已签名，应用读这个）
bridge/update-sources.json       # 应用内置的多线路更新源（国内加速优先）
bridge/update-trust.json         # 应用内置的验签公钥（modulus / exponent）
releases/v3.6.0/release.json     # v3.6.0 元数据（版本、日期、更新包大小/SHA256、下载线路）
releases/v3.6.0/notes.md         # v3.6.0 更新说明
releases/v3.5.1/release.json     # v3.5.1 基线元数据
releases/v3.5.1/notes.md         # v3.5.1 基线说明
tools/publish_update.py          # 发布工具：pack（打增量包）/ release（签清单）/ verify（验签）
docs/UPDATE_GUIDE.md             # 每次发版如何生成更新包、签清单、更新仓库
```

## 使用方式（用户侧）

1. 使用 v3.6.0 及以上版本，或已打补丁的 v3.5.1（2.7.1）。
2. 点击界面左下角/页脚的 **「更新检查」**，或等待应用启动后自动检查。
3. 有新版本时，应用显示版本说明与可用下载线路，按顺序自动回退线路下载、断点续传；
   下载完成后校验清单签名、整包 SHA-256 与包内每个文件哈希，然后一键安装并重启。
4. 安装时自动备份旧文件，失败回滚；不触碰模型、素材、历史作品、缓存和设置。

> v3.5.1 旧包内置更新源为空且启动器不支持安装器，如无法检查更新，请从仓库 release notes 获取
> 完整包 v3.6.0；或使用仓库中 `bridge/` 的 `update-sources.json` / `update-trust.json` 与最新 `updater.py`。

## 发布者：每次更新如何发到本仓库

详见 [`docs/UPDATE_GUIDE.md`](docs/UPDATE_GUIDE.md)。简要流程：

1. 用 `tools/publish_update.py pack` 对比新旧纯净包目录，生成带签名 `manifest.json` 的增量更新 zip（只含变化的程序文件）。
2. 把增量 zip 上传到可直链访问的 HTTPS 托管（目前用 qu.ax 永久直链；GitHub Releases 可作备用镜像）。
3. 用 `tools/publish_update.py release` 生成新的 `update.json`、`releases/<版本>/release.json` 与 `notes.md`。
4. 把 `update.json`、`releases/<版本>/`、`bridge/` 提交到本仓库 `main` 分支。
5. 应用在下一次检查更新时即可收到新版本信息并下载、验签、安装。

## 安全

- 清单使用 **RSASSA-PKCS1-v1_5 + SHA-256** 签名；私钥只保存在发布者本机 `F:\llama\tela-studio\_publish\`，不进仓库、不进发布包。
- 客户端只接受 HTTPS 线路（本机 `127.0.0.1` 自测需显式设置 `TELA_UPDATE_TEST=1`），并校验清单签名、包大小、SHA-256、包内每个参与更新的文件哈希与路径白名单。
- 仓库内不存放任何用户数据、账号、模型权重或私钥。

## 说明

- `update.json` 的内容结构：`{"manifest": "<base64 清单 JSON>", "signature": "<base64 RSA 签名>"}`。
- 更新包格式：zip 内 `manifest.json`（同样格式的签名信封）+ `payload/<相对路径>` 文件；
  客户端会逐文件校验大小与 SHA-256，路径白名单之外的任何文件都会被拒绝。
- 参考来源：更新器思路参考 tela / 花果山画布客户端的签名增量更新设计，本仓库仅承载「次元映画 Studio」的发布桥接。
