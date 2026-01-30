#!/bin/bash
# 杂志风长图生成器 - Web UI 启动脚本

cd "$(dirname "$0")"

# 激活虚拟环境
source venv/bin/activate

# 启动 Streamlit Web UI
streamlit run app.py
