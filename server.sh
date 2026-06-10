#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

export PYTHONPATH="$PROJECT_ROOT:${PYTHONPATH:-}"
mkdir -p log

if [ -f ".env" ]; then
  set -a
  . ".env"
  set +a
fi

# 拒识服务
cd "$PROJECT_ROOT/train"
nohup python reject_infer.py > ../log/reject.log 2>&1 &
echo "启动拒识服务.."
sleep 5s

# 意图召回服务
nohup python intent_infer.py > ../log/intent.log 2>&1 &
echo "启动意图识别服务.."
sleep 5s

# 大模型nlu服务
cd "$PROJECT_ROOT/function_call"
nohup python chatnlu_infer.py > ../log/nlu.log 2>&1 &
echo "启动NLU服务.."
sleep 5s

# 入口服务 
cd "$PROJECT_ROOT"
nohup python start.py > ./log/start.log 2>&1 &
echo "启动入口服务.."
sleep 5s

echo "done"
