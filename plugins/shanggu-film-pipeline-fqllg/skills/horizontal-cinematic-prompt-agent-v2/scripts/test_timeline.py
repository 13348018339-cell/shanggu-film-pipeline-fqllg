import unittest
from check_timeline import check


class TimelineTest(unittest.TestCase):
    def test_short_shots(self):
        shot = "镜头032（7秒）\n景别/运镜：固定特写。\n画面内容：他愣了。"
        self.assertEqual(check(shot, 7), ([], [3], 7))
        self.assertTrue(check(shot, 8)[0])
        self.assertTrue(check(shot.replace("他愣了", "他愣了"*21))[0])
        self.assertTrue(check(shot.replace("固定特写", "侧拍"*18))[0])
        self.assertTrue(check(shot.split("画面内容")[0])[0])
        self.assertTrue(check("0—4秒｜35mm双人中景。她伸手去拉门。")[0])

    def test_continuity(self):
        body = "【时间轴】\n"
        for i, duration in enumerate([4, 2, 2, 3, 6], 1):
            body += f"镜头{i}（{duration}秒）\n景别/运镜：侧拍。\n画面内容：她抬头。\n"
            if i == 2:
                body += "声音：画外音：{原文不截断。}\n"
        self.assertEqual(check(body + "【保持一致】\n服装不变。", 17), ([], [3]*5, 17))
