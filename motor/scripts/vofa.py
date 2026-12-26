"""只读检查 VOFA JustFloat 的帧宽、连续性和伪帧尾，无信号猜测。"""
import argparse
from collections import Counter
import hashlib
import math
from pathlib import Path
import re
import struct

TAIL = bytes.fromhex("00 00 80 7f")


def marks(data):
    """从解码后的字节流找候选标记，位置从 0 起。"""
    return [m.start() for m in re.finditer(re.escape(TAIL), data)]


def widths(ends):
    """只列出相邻尾标记间距的统计，不从间距直接断定通道布局。"""
    return Counter(b-a for a, b in zip(ends, ends[1:]))


def chains(data, channels):
    """相同余数的标记按固定帧长组链。孤立标记不作为完整帧。"""
    size = (channels+1)*4
    if channels < 1 or size > len(data):
        return []
    offsets = set(marks(data))
    groups = []
    for start in sorted(offsets):
        if start-size in offsets or start+size not in offsets:
            continue
        end = start
        while end+size in offsets:
            end += size
        # 已确认终点标记序列，仅在文件头也有完整载荷时纳入首帧。
        first = start+4
        if first >= size and first < 2*size:
            first -= size
        groups.append((first, (end+4-first)//size))
    return groups


def decoded(data, channels, groups):
    """给出帧起点与浮点数组，有冲突、坏边界或非有限值时禁止混合。"""
    fmt = struct.Struct(f"<{channels}f")
    size = fmt.size + len(TAIL)
    previous = 0
    for start, count in groups:
        if start < previous or count < 1 or start + count*size > len(data):
            raise ValueError("候选段冲突或越界，需人工核查")
        for i in range(count):
            pos = start+i*size
            end = pos+fmt.size
            if data[end:end+4] != TAIL:
                raise ValueError(f"帧尾异常，偏移 {pos}")
            row = fmt.unpack_from(data, pos)
            if not all(map(math.isfinite, row)):
                raise ValueError(f"非有限字段，偏移 {pos}")
            yield pos, row
        previous = start+count*size


def inspect(data, channels):
    """只作结构检查，不跨缺口合并统计。"""
    ends = marks(data)
    counts = widths(ends)
    print("解码字节数", len(data), "候选尾标记", len(ends))
    print("常见间距与次数", counts.most_common(5))
    if not channels:
        print("未提供发送端通道数，停止在帧结构候选。")
        return
    groups = chains(data, channels)
    if not groups:
        raise ValueError("找不到给定通道数的连续帧尾，需复核协议或通道表")
    size = 4*(channels+1)
    print("候选段 (起始字节, 帧数)", groups[:10], "总段数", len(groups))
    valid = 0
    for _ in decoded(data, channels, groups):
        valid += 1
    # 内部标记只作为可疑点，不能自动推断残缺、丢帧或校验成功。
    occupied = {start+i*size+size-4 for start, n in groups for i in range(n)}
    extra = [end for end in ends if end not in occupied]
    print("定长候选帧数", valid, "段外或载荷内标记数", len(extra))
    print("额外标记偏移", extra[:10], "未覆盖字节数", len(data)-valid*size)
    print("仍需核对模式、采集固件、物理单位、损坏边界和快照一致性。")


def main():
    """显式区分二进制和十六进制文本，不读取设备。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--format", required=True, choices=["bin", "hex"])
    parser.add_argument("--channels", type=int)
    args = parser.parse_args()
    if not args.file.is_file():
        parser.error("只能读取本地普通文件")
    if args.channels is not None and args.channels < 1:
        parser.error("通道数必须为正整数")
    raw = args.file.read_bytes()
    print("原文件 SHA-256", hashlib.sha256(raw).hexdigest())
    try:
        data = raw if args.format == "bin" else bytes.fromhex(raw.decode("utf-8-sig"))
        inspect(data, args.channels)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

