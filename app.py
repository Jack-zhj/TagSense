"""原生窗口启动器：把单文件 HTML 工具包装成无地址栏的 Windows exe。"""
import os
import sys
import webview

APP_TITLE = "敏感标签识别与脱敏工具"


def resource_path(relative):
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative)


class Api:
    """暴露给页面 JS 的本地文件保存接口，保证导出编码正确。"""

    def save_text(self, name, text, encoding="utf-8-sig"):
        try:
            enc_map = {
                "utf8bom": "utf-8-sig",
                "utf8": "utf-8",
                "gb18030": "gb18030",
            }
            enc = enc_map.get(encoding, "utf-8-sig")
            window = webview.windows[0] if webview.windows else None
            path = None
            if window is not None:
                path = window.create_file_dialog(
                    webview.SAVE_DIALOG,
                    save_filename=name or "脱敏文件.txt",
                    file_types=("所有文件 (*.*)",),
                )
            if isinstance(path, (list, tuple)):
                path = path[0] if path else None
            if not path:
                return {"ok": False, "path": ""}
            with open(path, "w", encoding=enc, newline="") as fh:
                fh.write(text if isinstance(text, str) else str(text))
            return {"ok": True, "path": path}
        except Exception as exc:
            return {"ok": False, "path": "", "error": str(exc)}


def main():
    html_path = resource_path("regex-address-mask-tool.html")
    if not os.path.exists(html_path):
        raise FileNotFoundError(html_path)
    webview.create_window(
        APP_TITLE,
        "file:///" + html_path.replace("\\", "/"),
        js_api=Api(),
        width=1280,
        height=860,
        min_size=(960, 640),
        resizable=True,
        text_select=True,
    )
    webview.start()


if __name__ == "__main__":
    main()
