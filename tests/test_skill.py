"""公共案例的固定回归和合成 VOFA 边界，不使用任何实际采集数据。"""
from pathlib import Path
import re
import struct
import sys
import unittest

# 直接导入待安装的版本。
SKILL = Path(__file__).resolve().parents[1] / "motor"
sys.path.insert(0, str(SKILL / "scripts"))
import find_case
import vofa

# 检索只测候选顺序，不代表诊断准确率。
QUERIES = {
    "电机转快之后d轴电流偏大": "FOC-007",
    "V/F开环跟踪": "VF-001",
    "VOFA解帧后少一帧": "DATA-003",
    "电流正峰很大": "FOC-009",
    "CAN总线收不到帧": "COMM-002",
    "云台转速只有目标的一半": "FOC-001",
    "编码器速度为0": "ENC-002",
    "电机跑得快的时候Id特别大": "FOC-007",
    "电流环限幅12": "FOC-005",
    "ADC和PWM频率不一样": "ADC-002",
    "ADC规则组卡死": "ADC-004",
    "预驱动发烫": "HW-001",
    "MOS发烫": "HW-002",
    "VOFA串口乱码": "COMM-001",
    "两个推进器，一个复位另一个也停": "SYS-002",
    "推进器 一个发了复位请求": "SYS-002",
    "两台电机互相干扰": "SYS-001",
    "反向过零会卡顿": "SPD-002",
    "速度环一启动就很慢": "SPD-001",
    "低速测速周期波动": "SPD-003",
    "改了转矩常数 Kt 后速度环零速抖动": "SPD-005",
    "切换到闭环停一下": "FOC-006",
    "电机到位很好但跟不上轨迹": "POS-001",
}


class SkillTests(unittest.TestCase):
    """公开模式固定检索，不打开使用者本地数据库。"""

    def setUp(self):
        self.catalog = find_case.cards(public=True)

    def test_queries(self):
        """首选案例需要符合固定样例。"""
        for question, key in QUERIES.items():
            with self.subTest(question=question):
                self.assertEqual(find_case.search(question, self.catalog)[:1], [key])

    def test_catalog(self):
        """检查唯一编号和所有案例的精确回查。"""
        blocks = find_case.FILE.read_text(encoding="utf-8").split("\n## ")[1:]
        cards = self.catalog
        self.assertEqual(len(blocks), len(cards))
        self.assertEqual(len(cards), 44)
        for key in cards:
            self.assertEqual(find_case.search(key.lower(), self.catalog), [key])
            self.assertIn("](", cards[key])

    def test_specific(self):
        """只有 PWM 一个公共术语时，不混入高速电流故障。"""
        found = find_case.search("ADC 回调次数只有 PWM 一半", self.catalog)
        self.assertEqual(set(found), {"ADC-002", "FOC-001"})

    def test_no_evidence(self):
        """无足够证据时返回空集。"""
        for query in ["", "FOC-999", "电机异常", "我想知道历史记录", "咖啡配方"]:
            self.assertFalse(find_case.search(query, self.catalog))

    def test_embedded_marker(self):
        """负零及下一个浮点量跨字段构成伪帧尾，不能丢掉载荷。"""
        row = bytes.fromhex("00 00 00 80 7f e2 e2 3b") + vofa.TAIL
        data = struct.pack("<ff", 1, 2) + vofa.TAIL + row*2
        groups = vofa.chains(data, 2)
        self.assertEqual(len(vofa.marks(data)), 5)
        # 若伪标记也连续，必须以冲突方式失败，禁止混合两条链。
        with self.assertRaises(ValueError):
            list(vofa.decoded(data, 2, groups))
        safe = data[:24] + data[:12]
        groups = vofa.chains(safe, 2)
        self.assertEqual(groups, [(0, 3)])
        self.assertEqual(len(list(vofa.decoded(safe, 2, groups))), 3)

    def test_frame_integrity(self):
        """无帧尾、边界不完整、字段非有限、尾部被改写均不可静默通过。"""
        frame = struct.pack("<f", 0.25) + vofa.TAIL
        broken = struct.pack("<f", float("nan")) + vofa.TAIL
        self.assertEqual(vofa.chains(frame, 1), [])
        self.assertEqual(vofa.chains(b"", 1), [])
        for stream in [frame + broken, frame[:-1], frame[:-1]+b"x"]:
            with self.assertRaises(ValueError):
                list(vofa.decoded(stream, 1, [(0, len(stream)//8 or 1)]))

    def test_links(self):
        """证据链接仅引用已知公开源或技能内可读文件。"""
        public = ("52debugder/FOC/", "52debugder/HighPower-ESC/",
                  "52debugder/MyBlog/", "yul78/STM32H723ZGT6_ROV/")
        for doc in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith("https://github.com/"):
                    self.assertTrue(link[19:].startswith(public), link)
                else:
                    target = (doc.parent / link).resolve()
                    self.assertTrue(target.is_relative_to(SKILL) and target.is_file(), link)


if __name__ == "__main__":
    unittest.main(verbosity=2)

