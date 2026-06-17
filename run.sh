#!/bin/bash

# ==========================================
# 童言稚语播放器 - 启动脚本
# Tongyan Player Launcher
# ==========================================

echo "=========================================="
echo "   童言稚语播放器 - 启动脚本"
echo "   Tongyan Player Launcher"
echo "=========================================="
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "[错误] 未检测到Python，请先安装Python 3.8+"
    echo "[Error] Python not found. Please install Python 3.8+ first."
    exit 1
fi

# 确定Python命令
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

echo "[1/3] 检查Python环境... 通过 ($($PYTHON_CMD --version))"
echo ""

# 检查并安装依赖
echo "[2/3] 检查依赖..."
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    $PYTHON_CMD -m venv venv
fi

source venv/bin/activate

pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[错误] 依赖安装失败"
    exit 1
fi

echo "[2/3] 依赖检查完成"
echo ""

# 创建必要的目录
echo "[3/3] 初始化目录..."
mkdir -p assets/images
mkdir -p assets/audio
mkdir -p assets/data
mkdir -p uploads

echo "[3/3] 目录初始化完成"
echo ""

# 启动应用
echo "=========================================="
echo "   正在启动童言稚语播放器..."
echo "   请在浏览器中访问: http://localhost:8501"
echo "=========================================="
echo ""

streamlit run app.py
