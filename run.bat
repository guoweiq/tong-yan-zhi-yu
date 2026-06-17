@echo off
chcp 65001 >nul
echo ==========================================
echo    童言稚语播放器 - 启动脚本
echo    Tongyan Player Launcher
echo ==========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    echo [Error] Python not found. Please install Python 3.8+ first.
    pause
    exit /b 1
)

echo [1/3] 检查Python环境... 通过
echo.

REM 检查并安装依赖
echo [2/3] 检查依赖...
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

call venv\Scripts\activate.bat

pip install -q -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

echo [2/3] 依赖检查完成
echo.

REM 创建必要的目录
echo [3/3] 初始化目录...
if not exist "assets\images" mkdir assets\images
if not exist "assets\audio" mkdir assets\audio
if not exist "assets\data" mkdir assets\data
if not exist "uploads" mkdir uploads

echo [3/3] 目录初始化完成
echo.

REM 启动应用
echo ==========================================
echo    正在启动童言稚语播放器...
echo    请在浏览器中访问: http://localhost:8501
echo ==========================================
echo.

streamlit run app.py

pause
