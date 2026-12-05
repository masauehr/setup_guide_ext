"""core.py の単体テスト（ネットワーク不要）。

    python3 -m unittest discover -s tests
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "proxy"))
import core  # noqa: E402


class MaskPiiTest(unittest.TestCase):
    def test_電話番号を伏せる(self):
        self.assertEqual(core.mask_pii("連絡先 090-0000-0000 です"), "連絡先 〔電話番号〕 です")
        self.assertEqual(core.mask_pii("03-0000-0000"), "〔電話番号〕")

    def test_メールを伏せる(self):
        self.assertEqual(core.mask_pii("example@example.com へ"), "〔メール〕 へ")

    def test_郵便番号と12桁番号を伏せる(self):
        self.assertEqual(core.mask_pii("〒000-0000"), "〒〔郵便番号〕")
        self.assertEqual(core.mask_pii("番号 000000000000"), "番号 〔12桁の番号〕")

    def test_普通の文は変えない(self):
        self.assertEqual(core.mask_pii("11月4日(水) 10:00 に予約"), "11月4日(水) 10:00 に予約")


class MaskSecretTest(unittest.TestCase):
    def test_GitHubトークンを伏せる(self):
        self.assertEqual(core.mask_pii("token ghp_" + "a" * 36 + " です"), "token 〔秘密情報〕 です")
        self.assertEqual(core.mask_pii("github_pat_" + "A1_" * 10), "〔秘密情報〕")

    def test_Renderのキーを伏せる(self):
        self.assertEqual(core.mask_pii("rnd_" + "x" * 24), "〔秘密情報〕")

    def test_Supabaseのキーを伏せる(self):
        self.assertEqual(core.mask_pii("sb_secret_" + "x" * 24), "〔秘密情報〕")
        jwt = "eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoic2VydmljZV9yb2xlIn0.c2lnbmF0dXJlMTIz"
        self.assertEqual(core.mask_pii("service_role " + jwt), "service_role 〔秘密情報〕")

    def test_環境変数の値を伏せて名前は残す(self):
        self.assertEqual(core.mask_pii("DATABASE_PASSWORD=hunter2hunter2"), "DATABASE_PASSWORD=〔秘密情報〕")
        self.assertEqual(core.mask_pii("API_KEY: abcdef123456"), "API_KEY: 〔秘密情報〕")

    def test_接続URLのパスワードを伏せる(self):
        self.assertEqual(core.mask_pii("postgres://user:pa55word@db.example.com/app"),
                         "postgres://user:〔秘密情報〕@db.example.com/app")

    def test_AWSキーと長い16進数を伏せる(self):
        self.assertEqual(core.mask_pii("AKIA" + "A" * 16), "〔秘密情報〕")
        self.assertEqual(core.mask_pii("sha " + "a1" * 20), "sha 〔秘密情報〕")

    def test_SlackのWebhookとトークンを伏せる(self):
        # 秘密情報の検知に引っかからないよう、分けて組み立てる
        url = "https://hooks.slack.com/" + "services/T000/B000/" + "x" * 24
        self.assertEqual(core.mask_pii("URL " + url + " です"), "URL 〔秘密情報〕 です")
        self.assertEqual(core.mask_pii(url.replace("https://", "")), "〔秘密情報〕")
        self.assertEqual(core.mask_pii("xapp-" + "1-A000-000-abc"), "〔秘密情報〕")

    def test_普通の設定名は変えない(self):
        self.assertEqual(core.mask_pii("Settings > Environment Variables"), "Settings > Environment Variables")
        self.assertEqual(core.mask_pii("Add secret"), "Add secret")


class PromptTest(unittest.TestCase):
    PAGE = {
        "title": "お客様情報の入力",
        "headings": ["お客様情報の入力"],
        "text": "電話は 090-0000-0000",
        "elements": [
            {"id": "e1", "kind": "入力欄", "label": "氏名（必須）", "required": True, "filled": False},
            {"id": "e2", "kind": "ボタン", "label": "確認画面へ", "area": "本文"},
            {"id": "e3", "kind": "ボタン", "label": "予約する", "context": "転入届 他の市区町村から"},
        ],
    }

    def test_ポップアップがあると最優先で伝える(self):
        page = dict(self.PAGE, modal={"title": "Make repo public", "text": "The code will be visible to everyone."})
        text = core.build_user_text(page)
        self.assertIn("開いているポップアップ（最優先）", text)
        self.assertIn("The code will be visible to everyone.", text)
        self.assertLess(text.index("開いているポップアップ"), text.index("本文(抜粋)"))

    def test_ポップアップがなければ節を出さない(self):
        self.assertNotIn("開いているポップアップ", core.build_user_text(self.PAGE))

    def test_要素の行にフラグが付く(self):
        line = core.format_element(self.PAGE["elements"][0])
        self.assertIn("必須", line)
        self.assertIn("未入力", line)

    def test_文脈が付く(self):
        self.assertIn("転入届", core.format_element(self.PAGE["elements"][2]))

    def test_本文は伏せて組み立てる(self):
        text = core.build_user_text(self.PAGE, goal="転入届の予約")
        self.assertNotIn("090-0000-0000", text)
        self.assertIn("転入届の予約", text)
        self.assertIn("e2", text)

    def test_文字のない要素とふさがれた要素を示す(self):
        line = core.format_element({"id": "e9", "kind": "ボタン", "label": "", "covered": True})
        self.assertIn("アイコン", line)
        self.assertIn("ふさがれている", line)

    def test_やりたいこと未入力でも組み立てられる(self):
        self.assertIn("未入力", core.build_user_text(self.PAGE))


class MockTest(unittest.TestCase):
    def test_モックは目的の語に当たる要素を返す(self):
        page = {"elements": [
            {"id": "e1", "kind": "リンク", "label": "ホーム"},
            {"id": "e2", "kind": "ボタン", "label": "予約する", "context": "転入届"},
        ]}
        r = core.ask_guide(page, goal="転入届の予約", mock=True)
        self.assertEqual(r["target_id"], "e2")

    def test_要素がなければ判断しない(self):
        r = core.ask_guide({"elements": []}, goal="", mock=True)
        self.assertIsNone(r["target_id"])
        self.assertTrue(r["ask_human"])


if __name__ == "__main__":
    unittest.main()
