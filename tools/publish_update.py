# -*- coding: utf-8 -*-
"""次元映画 Studio · 更新桥接发布工具（纯标准库）。

用途：
  1. 生成签名后的 update.json（应用检查更新时读取的版本清单）
  2. 供 `python tools/publish_update.py release ...` 一键生成某个新版本的：
       update.json
       releases/<display>/release.json
       releases/<display>/notes.md
  3. 生成/校验 manifest 签名，不包含任何私钥。

私钥只保存在发布者本机（默认 F:\\llama\\tela-studio\\_publish\\update-signing-key.json），
绝不提交进仓库，也绝不进入发布包。

用法示例（发布 2.8.0 / v3.6.0）：
  python tools/publish_update.py release ^
    --version 2.8.0 --display v3.6.0 --minimum 2.7.1 ^
    --date 2026-12-28 --notes-file notes.md ^
    --package "D:\\tela_release_build\\次元映画_v3.6.0_纯净开源版.zip" ^
    --mirror "国内加速 gh-proxy|https://gh-proxy.com/https://github.com/3487494028/ciyuan-yinghua-studio/releases/download/v3.6.0/update.zip" ^
    --out .
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import sys
from pathlib import Path

PRODUCT = "h3-tela-studio"
OWNER = "3487494028"
REPO = "ciyuan-yinghua-studio"
BRANCH = "main"
RAW_BASE = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{BRANCH}"
GH_BASE = f"https://github.com/{OWNER}/{REPO}"

# 实测可用（2026-12-26 于国内网络）：国内直连 GitHub Raw 会 TLS 失败，故国内加速放最前。
FEED_SOURCES = [
    {"id": "ghproxy", "name": "国内加速 gh-proxy", "url": f"https://gh-proxy.com/{RAW_BASE}/update.json"},
    {"id": "ghproxynet", "name": "国内加速 ghproxy.net", "url": f"https://ghproxy.net/{RAW_BASE}/update.json"},
    {"id": "jsd-fastly", "name": "国内加速 jsDelivr Fastly", "url": f"https://fastly.jsdelivr.net/gh/{OWNER}/{REPO}@{BRANCH}/update.json"},
    {"id": "jsd-gcore", "name": "国内加速 jsDelivr Gcore", "url": f"https://gcore.jsdelivr.net/gh/{OWNER}/{REPO}@{BRANCH}/update.json"},
    {"id": "github-raw", "name": "GitHub Raw（直连）", "url": f"{RAW_BASE}/update.json"},
]

_DI = bytes.fromhex("3031300d060960864801650304020105000420")


def b64e(b: bytes) -> str:
    return base64.b64encode(b).decode()


def b64d(s: str) -> bytes:
    return base64.b64decode(s)


def vparse(v: str):
    import re
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", str(v or ""))
    if not m:
        raise ValueError("版本号必须为三段数字：%r" % (v,))
    return tuple(int(x) for x in m.groups())


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def load_key(path: Path):
    k = json.loads(Path(path).read_text(encoding="utf-8"))
    return int(k["n"]), int(k["d"]), int(k["e"])


def sign_bytes(data: bytes, n: int, d: int) -> bytes:
    k = (n.bit_length() + 7) // 8
    em = b"\x00\x01" + b"\xff" * (k - 3 - len(_DI) - 32) + b"\x00" + _DI + hashlib.sha256(data).digest()
    m = int.from_bytes(em, "big")
    if m >= n:
        raise ValueError("RSA modulus too small")
    sig = pow(m, d, n)
    return sig.to_bytes(k, "big")


def verify_bytes(data: bytes, sig: bytes, n: int, e: int) -> bool:
    k = (n.bit_length() + 7) // 8
    if len(sig) != k:
        return False
    em = pow(int.from_bytes(sig, "big"), e, n).to_bytes(k, "big")
    want = b"\x00\x01" + b"\xff" * (k - 3 - len(_DI) - 32) + b"\x00" + _DI + hashlib.sha256(data).digest()
    return em == want


def make_envelope(plan: dict, n: int, d: int, e: int) -> dict:
    data = json.dumps(plan, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig = sign_bytes(data, n, d)
    assert verify_bytes(data, sig, n, e)
    return {"manifest": b64e(data), "signature": b64e(sig)}


def trust_from_key(n: int, e: int) -> dict:
    def b64(nn):
        return b64e(nn.to_bytes((nn.bit_length() + 7) // 8, "big"))
    return {"modulus": b64(n), "exponent": b64(e)}


def default_key_path() -> Path:
    env = os.environ.get("CIYUAN_UPDATE_KEY")
    if env:
        return Path(env)
    return Path(r"F:\llama\tela-studio\_publish\update-signing-key.json")


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def _parse_mirrors(specs):
    mirrors = []
    for spec in specs or []:
        name, sep, url = spec.partition("|")
        if not sep:
            url, name = spec, ""
        if not url.startswith("https://"):
            raise SystemExit("镜像地址必须是 HTTPS：" + url)
        mirrors.append({"id": f"m{len(mirrors)+1}", "name": name or f"线路 {len(mirrors)+1}", "url": url})
    return mirrors


def cmd_release(args):
    n, d, e = load_key(Path(args.key or default_key_path()))
    out = Path(args.out).resolve()
    version = args.version
    vparse(version)
    if args.minimum:
        vparse(args.minimum)
    notes = Path(args.notes_file).read_text(encoding="utf-8").strip() if args.notes_file else ""
    plan = {
        "product": PRODUCT, "version": version, "displayVersion": args.display,
        "date": args.date, "notes": notes, "minimumVersion": args.minimum or "1.0.0",
        "channel": args.channel or "stable", "repo": f"{OWNER}/{REPO}",
    }
    release_meta = {
        "version": version, "displayVersion": args.display, "date": args.date,
        "channel": args.channel or "stable", "repo": f"{OWNER}/{REPO}",
        "feed": {"githubRaw": f"{RAW_BASE}/update.json", "domestic": [s["url"] for s in FEED_SOURCES if s["id"] != "github-raw"]},
    }
    if args.package:
        pkg = Path(args.package)
        size, digest = pkg.stat().st_size, sha256_file(pkg)
        plan["package"] = {"name": pkg.name, "size": size, "sha256": digest}
        release_meta["package"] = {"name": pkg.name, "size": size, "sha256": digest,
                                   "url": f"{GH_BASE}/releases/download/{args.display}/{pkg.name}"}

    if args.update_zip:
        uz = Path(args.update_zip)
        plan["size"], plan["sha256"] = uz.stat().st_size, sha256_file(uz)
        plan["mirrors"] = _parse_mirrors(args.mirror)
        if not plan["mirrors"]:
            raise SystemExit("使用 --update-zip 时必须至少给一条 --mirror 名称|URL")
        release_meta["update"] = {"name": uz.name, "size": plan["size"], "sha256": plan["sha256"], "mirrors": plan["mirrors"]}
    elif args.package:
        plan["size"], plan["sha256"] = plan["package"]["size"], plan["package"]["sha256"]
        plan["mirrors"] = _parse_mirrors(args.mirror)
        if not plan["mirrors"]:
            asset_url = f"{GH_BASE}/releases/download/{args.display}/{Path(args.package).name}"
            plan["mirrors"] = [
                {"id": "ghproxy", "name": "国内加速 gh-proxy", "url": f"https://gh-proxy.com/{asset_url}"},
                {"id": "ghproxynet", "name": "国内加速 ghproxy.net", "url": f"https://ghproxy.net/{asset_url}"},
                {"id": "github", "name": "GitHub 直连", "url": asset_url},
            ]

    write_json(out / "update.json", make_envelope(plan, n, d, e))
    disp = args.display or ("v" + version)
    write_json(out / "releases" / disp / "release.json", {**release_meta, "manifest": plan})
    if notes:
        nd = out / "releases" / disp / "notes.md"
        nd.parent.mkdir(parents=True, exist_ok=True)
        nd.write_text(notes + "\n", encoding="utf-8", newline="\n")
    write_json(out / "bridge" / "update-trust.json", trust_from_key(n, e))
    write_json(out / "bridge" / "update-sources.json", {"sources": FEED_SOURCES})
    print("signed update.json ->", out / "update.json")
    print("version", version, "display", disp, "keys", sorted(plan.keys()))
    return 0


def cmd_verify(args):
    env = json.loads(Path(args.file).read_text(encoding="utf-8"))
    data, sig = b64d(env["manifest"]), b64d(env["signature"])
    trust = json.loads(Path(args.trust).read_text(encoding="utf-8"))
    n = int.from_bytes(b64d(trust["modulus"]), "big")
    e = int.from_bytes(b64d(trust["exponent"]), "big")
    ok = verify_bytes(data, sig, n, e)
    print("SIGNATURE", "OK" if ok else "INVALID")
    print(data.decode("utf-8"))
    return 0 if ok else 2


def cmd_baseline(args):
    n, d, e = load_key(Path(args.key or default_key_path()))
    out = Path(args.out).resolve()
    notes = Path(args.notes_file).read_text(encoding="utf-8").strip() if args.notes_file else ""
    plan = {
        "product": PRODUCT, "version": "2.7.1", "displayVersion": "v3.5.1",
        "date": args.date, "notes": notes, "minimumVersion": "2.7.1",
        "channel": "stable", "repo": f"{OWNER}/{REPO}", "bootstrap": True,
        "message": "v3.5.1 是应用桥接基线版本；后续新版本将通过本仓库与国内加速线路推送。",
    }
    mirrors = []
    if args.package:
        pkg = Path(args.package)
        size, digest = pkg.stat().st_size, sha256_file(pkg)
        plan["package"] = {"name": pkg.name, "size": size, "sha256": digest}
        asset_url = f"{GH_BASE}/releases/download/v3.5.1/{pkg.name}"
        mirrors = [
            {"id": "ghproxy", "name": "国内加速 gh-proxy", "url": f"https://gh-proxy.com/{asset_url}"},
            {"id": "ghproxynet", "name": "国内加速 ghproxy.net", "url": f"https://ghproxy.net/{asset_url}"},
            {"id": "github", "name": "GitHub 直连", "url": asset_url},
        ]
    write_json(out / "update.json", make_envelope(plan, n, d, e))
    write_json(out / "releases" / "v3.5.1" / "release.json", {
        "version": "2.7.1", "displayVersion": "v3.5.1", "date": args.date, "channel": "stable",
        "repo": f"{OWNER}/{REPO}",
        "feed": {"githubRaw": f"{RAW_BASE}/update.json", "domestic": [s["url"] for s in FEED_SOURCES if s["id"] != "github-raw"]},
        "package": plan.get("package"), "mirrors": mirrors,
    })
    if notes:
        (out / "releases" / "v3.5.1").mkdir(parents=True, exist_ok=True)
        (out / "releases" / "v3.5.1" / "notes.md").write_text(notes + "\n", encoding="utf-8", newline="\n")
    write_json(out / "bridge" / "update-trust.json", trust_from_key(n, e))
    write_json(out / "bridge" / "update-sources.json", {"sources": FEED_SOURCES})
    print("baseline signed ->", out / "update.json")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("release")
    r.add_argument("--version", required=True)
    r.add_argument("--display", default="")
    r.add_argument("--minimum", default="1.0.0")
    r.add_argument("--date", default="")
    r.add_argument("--channel", default="stable")
    r.add_argument("--notes-file", default="")
    r.add_argument("--package", default="")
    r.add_argument("--update-zip", default="")
    r.add_argument("--mirror", action="append", default=[])
    r.add_argument("--key", default="")
    r.add_argument("--out", default=".")
    r.set_defaults(func=cmd_release)
    b = sub.add_parser("baseline")
    b.add_argument("--date", default="2026-12-26")
    b.add_argument("--notes-file", default="")
    b.add_argument("--package", default="")
    b.add_argument("--key", default="")
    b.add_argument("--out", default=".")
    b.set_defaults(func=cmd_baseline)
    v = sub.add_parser("verify")
    v.add_argument("file")
    v.add_argument("--trust", default="bridge/update-trust.json")
    v.set_defaults(func=cmd_verify)
    args = ap.parse_args(argv)
    if getattr(args, "date", None) == "":
        import datetime
        args.date = datetime.date.today().isoformat()
    if hasattr(args, "display") and args.display == "":
        args.display = "v" + args.version
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
