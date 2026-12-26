"""按案例编号或中文症状查历史证据，只读本地案例。"""
import argparse
from collections import Counter
import math
from pathlib import Path
import re
import unicodedata

import storage

FILE = Path(__file__).resolve().parents[1] / "references" / "cases.md"


def tokens(text):
    """中文取连续双字和三字，英文按术语保留，避免把 Id 匹配到 idle。"""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"转不快|转不上去|速度上不去", "转速上不去", text)
    text = re.sub(r"发烫|烫手", "发热", text)
    text = re.sub(r"抖震|振动|震动", "抖动", text)
    text = re.sub(r"高转速|高速时|跑得快|转得快|转速太?高|转快", "高速", text)
    text = text.replace("频率不一样", "频率不一致")
    text = re.sub(r"(?:d\s*轴|直轴)(?:电流)?", " id ", text)
    text = re.sub(r"(?:q\s*轴|交轴)(?:电流)?", " iq ", text)
    text = re.sub(r"速度为0|测速为0|速度是0", "速度为零", text)
    text = re.sub(r"跟不上速度|速度跟不上", "转速上不去", text)
    text = re.sub(r"复位|重置", "重启", text)
    text = re.sub(r"两台电机|两个推进器|两个电机", "双电机", text)
    text = re.sub(r"启动.{0,4}慢|起动.{0,4}慢|起步.{0,4}慢", "起步延迟", text)
    text = re.sub(r"位置环跟不上|位置跟不上", "位置环滞后", text)
    text = re.sub(r"正向id", "正id", text)
    text = re.sub(r"收不到报文|收不到数据帧", "收不到帧", text)
    words = set(re.findall(r"[a-z0-9]+", text))
    for segment in re.findall(r"[\u3400-\u9fff]+", text):
        for n in (2, 3):
            words.update(segment[i:i+n] for i in range(len(segment)-n+1))
    return words


def cards(project=None, public=False):
    """公共题库、可选的本地原始案例和个人记录。交接不参与跨项目检索。"""
    catalog = {}
    local = storage.LEGACY / "references" / "cases.md"
    sources = [FILE]
    if not public and local.is_file():
        sources.append(local)
    for path in sources:
        blocks = path.read_text(encoding="utf-8").split("\n## ")[1:]
        for block in blocks:
            note = "\n- 来源层　本机历史归档" if path == local else ""
            catalog[block.split()[0]] = block.strip() + note
    if not public:
        area = storage.project_key(project) if project else None
        for row in storage.read(area):
            catalog[f"NOTE-{row[0]:04d}"] = storage.render(row)
    return catalog


def search(query, catalog=None):
    """按症状与平台排序。明确编号时禁止模糊替换。"""
    if catalog is None:
        catalog = cards()
    code = query.upper().strip()
    if re.fullmatch(r"[A-Z]+-\d+", code):
        if code not in catalog:
            return []
        # 查询旧编号时同时提示明确引用它的本地补充，防止遗漏更正。
        ref = re.compile(r"(?<![A-Z0-9-])" + code + r"(?![A-Z0-9-])", re.I)
        related = [key for key, card in catalog.items()
                   if key.startswith("NOTE-") and key != code
                   and any(ref.search(s) for s in card.splitlines() if s.startswith("- 来源　"))]
        return [code, *related]
    keys = tokens(query)
    features = {}
    counts = Counter()
    for key, block in catalog.items():
        title, scope, tags = [s for s in block.splitlines() if s][:3]
        labels = [s.split("　", 1)[1] for s in (scope, tags)]
        terms = tokens(" ".join([title[len(key):], *labels]))
        features[key] = terms
        counts.update(terms)

    # 低频词权重较高。无词项交集时不返回无关候选。
    scores = {}
    weak = {"电机", "速度", "转速", "目标", "异常", "故障", "波动", "影响", "记录", "历史"}
    single = set()
    for code, terms in features.items():
        overlap = keys & terms
        if overlap - weak:
            if len(overlap - weak) == 1 and overlap - weak <= {"pwm", "adc", "电流", "频率"}:
                single.add(code)
            scores[code] = sum(
                math.log(1 + len(catalog)/counts[t]) for t in sorted(overlap)
            )
    # 有更具体的匹配时，移除仅共享一个宽泛术语的候选。
    if set(scores) - single:
        for code in single:
            del scores[code]
    return sorted(scores, key=lambda k: (-scores[k], k))


def main():
    """返回候选及证据，绝不按得分判断根因。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top", type=int, default=3, choices=range(1, 11))
    parser.add_argument("--project", help="加入对应项目的私有卡片")
    parser.add_argument("--public", action="store_true", help="只查内置题库")
    args = parser.parse_args()
    catalog = cards(args.project, args.public)
    selected = search(args.query, catalog)[:args.top]
    if not selected:
        print("暂无匹配，按当前工程重新建假设。")
        return
    print("候选案例，适用性及根因需本机证据复核。")
    for code in selected:
        print("\n" + catalog[code])


if __name__ == "__main__":
    main()

