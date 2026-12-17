"""Check one timeline from a UTF-8 file or stdin."""
import argparse
import re
import sys
from pathlib import Path

HEADER = re.compile(r"镜头\s*([^（）\s]+)（([1-9]\d*)秒）")
FIELDS = (("景别/运镜：", 35), ("画面内容：", 30), ("声音：", 30))


def check(text, seconds=None, complex_shots=(), durations=None):
    body = text.split("【时间轴】", 1)[-1].split("【保持一致】", 1)[0]
    errors, lengths = [], []
    seen = set()
    actual = []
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
            shot = match[1]
            if shot in seen:
                errors.append(f"镜头{shot}编号重复，请核对原分镜")
            seen.add(shot)
            actual.append(int(match[2]))
            total += actual[-1]
            field = 0
            continue
        if field is None or field >= len(FIELDS):
            errors.append(f"第{no}行应单独写镜号和时长，如镜头1（4秒）")
            continue
        label, limit = FIELDS[field]
        if not line.startswith(label):
            errors.append(f"第{no}行应写{label}" if field < 2 else f"第{no}行只可写声音或新镜头")
            continue
        content = line[len(label):]
        if field == 1 and shot in complex_shots:
            limit = 60
        if field == 2:
            # Only dialogue enclosed in Seedance braces is exempt.
            content = re.sub(r"\{[^{}]+\}", "词", content)
            if "{" in content or "}" in content:
                errors.append(f"第{no}行台词括号缺失或为空")
            if any(tag in content for tag in ("画面内容：", "景别/运镜：")):
                errors.append(f"第{no}行声音栏混入画面字段")
        size = sum(c.isalnum() for c in content)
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
    if durations is not None and list(durations) != actual:
        errors.append(f"逐镜时长{actual}与指定的{list(durations)}不符")
    return errors, lengths, total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path)
    parser.add_argument("--seconds", type=int)
    parser.add_argument("--complex", dest="complex_shots", action="append", default=[], help="可重复指定复杂镜头的原镜号，保留前导零")
    parser.add_argument("--durations", type=int, nargs="+", help="按分镜顺序填写各镜秒数")
    args = parser.parse_args()
    data = args.path.read_bytes() if args.path else sys.stdin.buffer.read()
    errors, lengths, total = check(data.decode("utf-8-sig"), args.seconds, args.complex_shots, args.durations)
    print("\n".join(errors) if errors else f"{len(lengths)}镜，{total}秒，画面内容字数 {lengths}")
    sys.exit(bool(errors))
