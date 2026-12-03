"""固定打包脚本：只使用 assets/app.ico，不做任何图标生成/修改/替换。

用法：python build.py
产物：dist/敏感标签识别脱敏工具.exe
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ICON = os.path.join(ROOT, "assets", "app.ico")
HTML = "regex-address-mask-tool.html"
APP = "app.py"
NAME = "敏感标签识别脱敏工具"

if not os.path.isfile(ICON):
    raise SystemExit("缺少固定图标：%s" % ICON)
if not os.path.isfile(os.path.join(ROOT, HTML)):
    raise SystemExit("缺少页面文件：%s" % HTML)

cmd = [
    sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile",
    "--noconsole", "--name", NAME,
    "--icon", "assets/app.ico",
    "--add-data", HTML + ";.",
    APP,
]
print("使用固定图标：", ICON)
print("打包命令：", " ".join(cmd))
result = subprocess.run(cmd, cwd=ROOT)
if result.returncode != 0:
    raise SystemExit("打包失败，返回码 %d" % result.returncode)

exe = os.path.join(ROOT, "dist", NAME + ".exe")
print("打包完成：", exe, os.path.getsize(exe), "bytes")
