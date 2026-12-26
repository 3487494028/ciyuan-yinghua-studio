# 应用桥接发版指南（发布者看）

## 一、一次性准备

1. 私钥已在本机生成：`F:\llama\tela-studio\_publish\update-signing-key.json`（**不要上传、不要打包、不要外发**；丢了就没法再给旧客户端推签名更新）。
2. 应用内置公钥在 `webui/update-trust.json`，更新源在 `webui/update-sources.json`，本仓库 `bridge/` 下保留同样两份做备份。
3. 仓库：`3487494028/ciyuan-yinghua-studio`（public），默认分支 `main`。

## 二、每次发布新版本的步骤

### 1) 准备更新包

更新包是一个 zip，结构如下：

```
manifest.json                    # {"manifest":"<base64 清单>","signature":"<base64 签名>"}
payload/webui/server.py          # 只需要放本次有变化的文件
payload/webui/static/app.js
payload/webui/static/app.css
payload/webui/static/index.html
...
```

- 路径必须在客户端白名单内（`webui/*.py`、`webui/static/*`、`desktop/lib/*`、`python/*`、`bin/*`、`presets/*`、`assets/*` 等）。
- 客户端不替换 `webui/data`、`webui/inputs`、`webui/outputs`、`webui/cache`、`models`。
- `version.json` 由安装器在替换完成后写入新版本号，不需要放进 payload。
- 小版本优先用**增量更新包**（只含变化文件，几百 KB～几 MB，便于国内加速线路分发）；大版本或首次升级也可以用完整包。

### 2) 生成签名清单

```powershell
cd <本仓库目录>
F:\llama\tela-studio\python\python.exe -X utf8 tools\publish_update.py release `
  --version 2.8.0 --display v3.6.0 --minimum 2.7.1 `
  --date 2026-12-28 --notes-file notes.md `
  --update-zip "D:\tela_release_build\update_v3.6.0.zip" `
  --package "D:\tela_release_build\次元映画_v3.6.0_纯净开源版.zip" `
  --mirror "国内加速 gh-proxy|https://gh-proxy.com/https://github.com/3487494028/ciyuan-yinghua-studio/releases/download/v3.6.0/update_v3.6.0.zip" `
  --mirror "国内加速 ghproxy.net|https://ghproxy.net/https://github.com/3487494028/ciyuan-yinghua-studio/releases/download/v3.6.0/update_v3.6.0.zip" `
  --mirror "GitHub 直连|https://github.com/3487494028/ciyuan-yinghua-studio/releases/download/v3.6.0/update_v3.6.0.zip" `
  --out .
```

生成/更新：

- `update.json`（应用读的签名清单）
- `releases/v3.6.0/release.json`
- `releases/v3.6.0/notes.md`
- `bridge/update-trust.json`、`bridge/update-sources.json`

> 没给 `--update-zip` 时，脚本默认把 `--package` 整包当作更新包，并自动生成 `gh-proxy.com` / `ghproxy.net` / GitHub 直连 三条国内加速镜像（适用于 GitHub Releases 资产）。
> 注意：GitHub Release 单个资产上限 2 GiB，客户端单包上限 6 GiB。

### 3) 上传更新包与提交仓库

1. 把 `update_*.zip`（或完整包）上传到 GitHub Releases：tag 用 `--display`（如 `v3.6.0`）。
2. 把 `update.json`、`releases/<版本>/` 提交到 `main` 分支。
3. 若走 jsDelivr 线路，提交后访问 `https://purge.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json` 刷新缓存（gh-proxy / ghproxy.net 实时回源，无需刷新）。

### 4) 本地自测

```powershell
# 1) 校验签名
F:\llama\tela-studio\python\python.exe -X utf8 tools\publish_update.py verify update.json --trust bridge\update-trust.json

# 2) 本机起一个静态服务器模拟 GitHub Raw，配合 TELA_UPDATE_TEST=1 测试检查/下载/安装
```

## 三、客户端行为

- 启动后自动静默检查一次（失败不打扰）；页脚「更新检查」可手动检查并打开更新面板。
- 检查按 `update-sources.json` 顺序：国内加速 gh-proxy → ghproxy.net → jsDelivr Fastly → jsDelivr Gcore → GitHub Raw 直连。
- 发现新版本后：显示版本号、发布日期、更新说明；下载时按清单 `mirrors` 顺序尝试，支持断点续传与线路回退；校验 SHA-256 与包内每个文件的哈希；全部通过才算就绪。
- 安装：由 `webui/update_installer.py` 在后台等待旧进程退出，备份后逐个替换文件，失败自动回滚，成功后重启 `次元映画.exe`。
- 正在生成或排队时拒绝安装，避免打断任务。

## 四、常见问题

- **国内直连 GitHub Raw 失败**：本机实测 `raw.githubusercontent.com` TLS 握手失败，因此国内加速线路必须放前面，直连只做兜底。
- **私有仓库**：匿名客户端无法读私有仓库 raw，请保持本仓库为 public（仓库里只有清单、说明和脚本，没有私钥和用户数据）。
- **私钥安全**：若私钥疑似泄露，只能让老客户端先手动更新一次带新公钥的版本，再换新密钥。
