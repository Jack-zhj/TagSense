"""一次性图标生成脚本（固定资源已生成，平时不要运行）。

图标已固定为 assets/app.ico，打包脚本只读取该文件，不会再生成或替换。
只有确认要重新设计图标时，先手动删除 assets/app.ico 再运行本脚本。

注意：Pillow 保存 ICO 时各尺寸可能写成 PNG 数据，Windows 资源管理器
不识别 PNG 条目会显示默认图标，因此这里手工组装标准 BMP/DIB 格式 ICO。
"""
import os
import struct
from PIL import Image, ImageDraw, ImageFont

S = 512  # 超采样分辨率，缩小后边缘更平滑


def font(size):
    for path in (
        "C:/Windows/Fonts/seguisb.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/msyhbd.ttc",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


# 1) 蓝色渐变圆角底
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle((22, 22, S - 22, S - 22), radius=104, fill=255)
bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(bg)
for y in range(22, S - 22):
    t = (y - 22) / (S - 44)
    bd.line(
        [(22, y), (S - 22, y)],
        fill=(int(41 - 15 * t), int(110 - 48 * t), int(246 - 90 * t), 255),
    )
img = Image.composite(bg, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask)
d = ImageDraw.Draw(img)

# 2) 盾牌（先画半透明阴影，再画白色主体）
shadow = [(152, 126), (360, 126), (400, 164), (400, 274), (256, 428), (112, 274), (112, 164)]
d.polygon([(x + 8, y + 10) for x, y in shadow], fill=(8, 32, 92, 90))
shield = [(152, 116), (360, 116), (392, 150), (392, 266), (256, 420), (120, 266), (120, 150)]
d.polygon(shield, fill=(255, 255, 255, 255))
# 顶部两角圆润化
d.ellipse((120, 116, 160, 156), fill=(255, 255, 255, 255))
d.ellipse((352, 116, 392, 156), fill=(255, 255, 255, 255))
# 底部尖角轻微圆润
d.ellipse((245, 407, 267, 429), fill=(255, 255, 255, 255))

# 3) 盾牌内：两行"标签文本" + 一行脱敏星号
blue = (37, 99, 235, 255)
d.rounded_rectangle((180, 178, 332, 196), radius=9, fill=blue)
d.rounded_rectangle((180, 214, 296, 232), radius=9, fill=blue)
d.text((256, 290), "****", font=font(104), fill=blue, anchor="mm")

# 4) 手工组装 BMP/DIB 格式 ICO（Windows 资源管理器兼容）
def dib_payload(im, size):
    """生成单个图标条目：BITMAPINFOHEADER + BGRA 像素（自下而上）+ AND 掩码。"""
    im = im.convert("RGBA").resize((size, size), Image.LANCZOS)
    px = im.load()
    header = struct.pack(
        "<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0
    )
    xor = bytearray()
    for y in range(size - 1, -1, -1):
        for x in range(size):
            r, g, b, a = px[x, y]
            xor += bytes((b, g, r, a))
    stride = ((size + 31) // 32) * 4  # AND 掩码每行按 4 字节对齐
    mask = bytes(stride * size)
    return header + bytes(xor) + mask


def write_ico(image, path, sizes):
    payloads = [(s, dib_payload(image, s)) for s in sizes]
    out = bytearray(struct.pack("<HHH", 0, 1, len(payloads)))
    offset = 6 + 16 * len(payloads)
    for s, data in payloads:
        w = 0 if s == 256 else s
        out += struct.pack("<BBBBHHII", w, w, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    for _, data in payloads:
        out += data
    with open(path, "wb") as fh:
        fh.write(out)


TARGET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "app.ico")
if os.path.exists(TARGET):
    raise SystemExit("图标已固定：%s 已存在，未做任何修改。如需重做请先手动删除该文件。" % TARGET)

os.makedirs(os.path.dirname(TARGET), exist_ok=True)
base = img.resize((256, 256), Image.LANCZOS)
write_ico(img, TARGET, [16, 24, 32, 48, 64, 128, 256])
base.save("app_icon_preview.png")

# 自检：每个条目的数据头应为 BITMAPINFOHEADER（40 = 0x28）
raw = open(TARGET, "rb").read()
count = struct.unpack("<H", raw[4:6])[0]
entries = [struct.unpack("<BBBBHHII", raw[6 + 16 * i : 22 + 16 * i]) for i in range(count)]
print("generated app.ico with", count, "BMP/DIB entries")
print("entry headers:", [raw[e[7] : e[7] + 4].hex() for e in entries])
