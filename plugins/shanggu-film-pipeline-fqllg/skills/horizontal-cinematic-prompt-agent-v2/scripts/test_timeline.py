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

    def test_length_and_dialogue(self):
        shot = "镜头032（7秒）\n景别/运镜：固定。\n画面内容："
        self.assertFalse(check(shot + "字"*30)[0])
        self.assertTrue(check(shot + "字"*31)[0])
        self.assertFalse(check(shot + "字"*60, complex_shots=["032"])[0])
        self.assertTrue(check(shot + "字"*61, complex_shots=["032"])[0])
        line = shot + "他愣了。\n声音："
        self.assertTrue(check(line + "他抬头。"*20)[0])
        self.assertFalse(check(line + "画外音：{" + "字"*40 + "}")[0])
        self.assertTrue(check(line + "画外音：{没说完")[0])
        self.assertTrue(check(line + "画面内容：他走了。")[0])

    def test_order_and_ids(self):
        a = "镜头1（4秒）\n景别/运镜：固定。\n画面内容：他愣了。\n"
        b = a.replace("镜头1（4秒）", "镜头2（3秒）")
        self.assertTrue(check(a+a)[0])
        self.assertTrue(check(a+b, 7, durations=[3,4])[0])
        self.assertFalse(check(a+b, 7, durations=[4,3])[0])

    def test_continuity(self):
        body = "【时间轴】\n"
        for i, duration in enumerate([4, 2, 2, 3, 6], 1):
            body += f"镜头{i}（{duration}秒）\n景别/运镜：侧拍。\n画面内容：她抬头。\n"
            if i == 2:
                body += "声音：画外音：{原文不截断。}\n"
        self.assertEqual(check(body + "【保持一致】\n服装不变。", 17), ([], [3]*5, 17))
