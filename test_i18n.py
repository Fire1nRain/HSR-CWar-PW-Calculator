"""Tests for i18n.py. Run with: python -m unittest"""

import unittest

import i18n


class TranslationTest(unittest.TestCase):
    def tearDown(self):
        i18n.set_language("zh")

    def test_every_key_has_both_languages(self):
        for key, texts in i18n._STRINGS.items():
            self.assertEqual(len(texts), len(i18n.LANGUAGES), key)
            for text in texts:
                self.assertTrue(text.strip(), key)

    def test_formatting_per_language(self):
        i18n.set_language("zh")
        self.assertEqual(i18n.tr("stage", stage="1-1"), "关卡：1-1")
        i18n.set_language("en")
        self.assertEqual(i18n.tr("stage", stage="1-1"), "Stage: 1-1")

    def test_toggle_switches_back_and_forth(self):
        i18n.set_language("zh")
        self.assertEqual(i18n.toggle_language(), "en")
        self.assertEqual(i18n.get_language(), "en")
        self.assertEqual(i18n.toggle_language(), "zh")

    def test_unknown_language_is_rejected(self):
        with self.assertRaises(ValueError):
            i18n.set_language("fr")

    def test_suggestions_follow_the_language(self):
        chinese = ("中文建议",)
        i18n.set_language("zh")
        self.assertIs(i18n.suggestions(chinese), chinese)
        i18n.set_language("en")
        english = i18n.suggestions(chinese)
        self.assertIsNot(english, chinese)
        self.assertTrue(all(tip.strip() for tip in english))


if __name__ == "__main__":
    unittest.main()
