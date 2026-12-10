#!/bin/zsh
# Finder entry point. Keep the service in the background and reuse it if running.
cd "${0:A:h}"
if [[ ! -x .venv/bin/python ]]; then
  print '首次使用请先按 README 安装依赖：python3 -m venv .venv && .venv/bin/pip install -e .'
  read '?按回车关闭…'
  exit 1
fi
if ! curl -fsS --max-time 2 http://127.0.0.1:8765/api/status >/dev/null 2>&1; then
  mkdir -p outputs/tmp
  nohup .venv/bin/python -m walker.lab --port 8765 > outputs/tmp/lab_server.log 2>&1 </dev/null &!
  for attempt in {1..30}; do
    if curl -fsS --max-time 1 http://127.0.0.1:8765/api/status >/dev/null 2>&1; then break; fi
    /bin/sleep 0.25
  done
fi
open http://127.0.0.1:8765/
print '实验室已打开。此终端窗口可以关闭。'
