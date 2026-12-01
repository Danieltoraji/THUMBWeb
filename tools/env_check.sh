#!/usr/bin/env bash
# THUMBWeb 环境自检 —— 阶段 1 的可重复版本
#
# 用法:
#   bash tools/env_check.sh              # 用默认代理端口 7897
#   bash tools/env_check.sh 7890         # 换端口
#   THUMB_PROXY=http://127.0.0.1:7890 bash tools/env_check.sh
#
# 输出带 [OK] / [WARN] / [FAIL] 前缀；有 FAIL 时退出码为 1。
# 背景：本机直连 web.archive.org 被 DNS 污染，必须经本地代理；详见
# HistoricalRecord/phase1_env/report.md。

set -u

PORT="${1:-${THUMB_PROXY_PORT:-7897}}"
PROXY="http://127.0.0.1:${PORT}"
WORKDIR="$(cd "$(dirname "$0")/.." && pwd)"
NODE="D:/DeepSeek Harness/home/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node.exe"
PNPM="D:/DeepSeek Harness/home/dsh-runtimes/dsh-primary-runtime/dependencies/pnpm/bin/pnpm.mjs"
PY="D:/DeepSeek Harness/home/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"

fails=0
ok()   { echo "[OK]   $*"; }
warn() { echo "[WARN] $*"; }
fail() { echo "[FAIL] $*"; fails=$((fails + 1)); }
sec()  { echo; echo "== $* =="; }

sec "工作目录"
cd "$WORKDIR" || { echo "无法进入 $WORKDIR"; exit 1; }
if touch .env_check.tmp 2>/dev/null && rm -f .env_check.tmp; then ok "可写: $WORKDIR"; else fail "不可写: $WORKDIR"; fi

sec "代理"
if (echo > "/dev/tcp/127.0.0.1/$PORT") >/dev/null 2>&1; then
  ok "127.0.0.1:$PORT 端口开放"
else
  fail "127.0.0.1:$PORT 端口关闭 —— 请启动代理软件（Clash 等），或用参数指定正确端口"
fi

sec "Wayback Machine（经代理）"
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 30 -x "$PROXY" https://web.archive.org/ 2>/dev/null)
[ "$code" = "200" ] && ok "web.archive.org → $code" || fail "web.archive.org → $code（经代理仍失败）"

cdx=$(curl -s --max-time 45 -x "$PROXY" \
  "https://web.archive.org/cdx/search/cdx?url=thumb.org.cn&output=json&limit=1" 2>/dev/null | head -c 200)
case "$cdx" in
  *"200"*|*"timestamp"*|*"]"*) ok "CDX API 可用" ;;
  *) fail "CDX API 无响应: ${cdx:-<empty>}" ;;
esac

sec "直连（预期失败，仅作对照）"
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 12 https://web.archive.org/ 2>/dev/null)
if [ "$code" = "000" ]; then
  warn "直连 web.archive.org 仍不通（符合预期，DNS 污染）"
else
  warn "直连 web.archive.org 返回 $code —— 网络环境可能变了，考虑简化代理依赖"
fi

sec "工具链"
if [ -x "$NODE" ]; then ok "node $("$NODE" -v)"; else fail "缺少 node: $NODE"; fi
if [ -f "$PNPM" ]; then ok "pnpm $("$NODE" "$PNPM" -v 2>/dev/null)"; else fail "缺少 pnpm: $PNPM"; fi
if [ -x "$PY" ]; then ok "$("$PY" -V 2>&1)"; else fail "缺少 python: $PY"; fi
gv=$(git --version 2>/dev/null) && ok "$gv" || fail "缺少 git"
if [ -f "$EDGE" ]; then ok "Edge 存在"; else fail "缺少 Edge"; fi
[ -d "$WORKDIR/.git" ] && ok "git 仓库已初始化" || warn "工作目录不是 git 仓库"

sec "磁盘"
LC_ALL=C df -h /f 2>/dev/null | tail -1 | awk '{print "  /f  used="$3" avail="$4" ("$5")"}'

sec "结论"
if [ "$fails" -eq 0 ]; then
  echo "全部通过（0 个 FAIL）。可以开始抓取/开发。"
  exit 0
else
  echo "$fails 项失败，先修环境再继续。"
  exit 1
fi
