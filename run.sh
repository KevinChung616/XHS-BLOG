#!/bin/bash
# 杂志风长图生成器 - 启动脚本

cd "$(dirname "$0")"

# 激活虚拟环境
source venv/bin/activate

# 运行交互式程序
python3 generate_interactive.py
