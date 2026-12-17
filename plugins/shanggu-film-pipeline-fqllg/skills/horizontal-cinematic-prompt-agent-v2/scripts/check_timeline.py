"""Check one timeline from a UTF-8 file or stdin."""
import argparse
import re
import sys
from pathlib import Path

HEADER = re.compile(r"镜头\s*([^（）\s]+)（([1-9]\d*)秒）")
FIELDS = (("景别/运镜：", 35), ("画面内容：", 60), ("声音：", None))


def check(text, seconds=None):
    body = text.split("【时间轴】", 1)[-1].split("【保持一致】", 1)[0]
    errors, lengths = [], []
    total = 0
    field = None
    for no, raw in enumerate(body.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(chr(96)*3):
            continue
        match = HEADER.fullmatch(line)
        if match:
            if field is not None and field < 2:
                errors.append(f"第{no}行前的镜头缺少{FIELDS[field][0]}")
            total += int(match[2])
            field = 0
            continue
        if field is None or field >= len(FIELDS):
            errors.append(f"第{no}行应单独写镜号和时长，如镜头1（4秒）")
            continue
        label, limit = FIELDS[field]
        if not line.startswith(label):
            errors.append(f"第{no}行应写{label}" if field < 2 else f"第{no}行只可写声音或新镜头")
            continue
        size = sum(c.isalnum() for c in line[len(label):])
        if not size:
            errors.append(f"第{no}行{label}内容为空")
        elif limit and size > limit:
            errors.append(f"第{no}行{label}{size}字，最多{limit}字")
        if field == 1:
            lengths.append(size)
        field += 1
    if field is None:
        errors.append("缺少镜头")
    elif field < 2:
        errors.append(f"末镜缺少{FIELDS[field][0]}")
    if seconds is not None and total != seconds:
        errors.append(f"时长合计{total}秒，应为{seconds}秒")
    return errors, lengths, total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path)
    parser.add_argument("--seconds", type=int)
    args = parser.parse_args()
    data = args.path.read_bytes() if args.path else sys.stdin.buffer.read()
    errors, lengths, total = check(data.decode("utf-8-sig"), args.seconds)
    print("\n".join(errors) if errors else f"{len(lengths)}镜，{total}秒，画面内容字数 {lengths}")
    sys.exit(bool(errors))
