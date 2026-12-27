# 应用桥接发版指南（发布者看）

## 一、准备

1. 私钥保存在发布者本机：`F:\llama\tela-studio\_publish\update-signing-key.json`（**不要上传、不要打包、不要外发**）。
2. 应用内置公钥在 `webui/update-trust.json`，更新源在 `webui/update-sources.json`，本仓库 `bridge/` 下保留同样两份做备份。
3. 仓库：`3487494028/ciyuan-yinghua-studio`（public），默认分支 `main`。

## 二、发布步骤

### 1) 生成更新包

更新包是一个 zip，结构如下：

```
manifest.json                    # {"manifest":"<base64 清单>","signature":"<base64 签名>"}
payload/webui/server.py          # 本次有变化的程序文件
payload/webui/static/app.js
payload/webui/static/app.css
payload/webui/static/index.html
...
```

- 路径必须在客户端白名单内（`webui/*.py`、`webui/static/*`、`desktop/lib/*`、`python/*`、`bin/*`、`presets/`、`assets/` 等）。
- 客户端不替换 `webui/data`、`webui/inputs`、`webui/outputs`、`webui/cache`、`models`。
- `webui/version.json` 由安装器在替换完成后写入版本号，不需要放进 payload。
- 增量更新包只包含变化的程序文件；完整包用于首次安装。

### 2) 生成签名清单

```powershell
cd <本仓库目录>
F:\llama\tela-studio\python\python.exe -X utf8 tools\publish_update.py release `
  --version 3.0.3 --display v3.9.3 --minimum 3.0.0 `
  --date 2026-12-28 --notes-file notes.md `
  --update-zip "D:\tela_release_build\次元映画_v3.9.3_纯净开源版\update-v3.9.3.zip" `
  --mirror "qu.ax 永久直链|https://qu.ax/x/x5jyU.zip|https://qu.ax/x5jyU" `
  --out .
```

生成/更新：

- `update.json`（应用读的签名清单）
- `releases/v3.9.3/release.json`
- `releases/v3.9.3/notes.md`
- `bridge/update-trust.json`、`bridge/update-sources.json`

> 没给 `--update-zip` 时，脚本默认把 `--package` 整包当作更新包，并自动生成 `gh-proxy.com` / `ghproxy.net` / GitHub 直连三条国内加速镜像。
> GitHub Release 单个资产上限 2 GiB，客户端单包上限 6 GiB。

### 3) 上传更新包并提交仓库

1. 把增量 zip 上传到 HTTPS 直链托管（当前使用 qu.ax 永久直链，下载需带对应 `Referer`）。
2. 把 `update.json`、`releases/<版本>/`、`README.md` 提交到 `main` 分支。
3. 若走 jsDelivr 线路，提交后访问 `https://purge.jsdelivr.net/gh/3487494028/ciyuan-yinghua-studio@main/update.json` 刷新缓存（gh-proxy / ghproxy.net 实时回源）。

### 4) 自测

```powershell
# 校验签名
F:\llama\tela-studio\python\python.exe -X utf8 tools\publish_update.py verify update.json --trust bridge\update-trust.json

# 本机用 TELA_UPDATE_TEST=1 配合本地静态服务器测试检查/下载/安装
```

## 三、客户端行为

- 启动后自动静默检查一次；页脚「更新检查」可手动检查并打开更新面板。
- 并行请求 `update-sources.json` 中的线路：国内加速 gh-proxy → ghproxy.net → jsDelivr Fastly → jsDelivr Gcore → GitHub Raw 直连；跳过不高于当前版本的缓存清单，采用合法签名的新版本清单。
- 发现新版本后显示版本号、发布日期、更新说明；下载按 `mirrors` 顺序回退，支持 `headers.Referer`、断点续传；校验 SHA-256 与包内每个文件哈希。
- 安装由 `webui/update_installer.py` 在后台等待旧进程退出，备份后逐个替换文件，失败自动回滚，成功后重启 `次元映画.exe`。
- 正在生成或排队时拒绝安装，避免打断任务。

## 四、注意事项

- 国内直连 `raw.githubusercontent.com` 可能 TLS 握手失败，国内加速线路放在前面，直连兜底。
- 保持仓库为 public；仓库只含清单、说明与脚本，不含私钥、用户数据或模型权重。
- 私钥仅保存在发布者本机；若疑似泄露，需要让客户端手动更新到包含新公钥的版本后再更换密钥。
