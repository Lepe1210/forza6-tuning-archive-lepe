import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_festival_page import parse_weekly, render


def weekly(*rows, season_header="seasontitle"):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow([season_header, "manufacturer", "carName", "className", "shareCode", "eventGroup", "summary", "concept"])
    writer.writerows(rows)
    return buffer.getvalue()


class WeeklyPageTests(unittest.TestCase):
    def test_static_content_groups_and_escapes_sheet_values(self):
        page = render(weekly(
            ("11월 4주차 시즌 페스티벌", "Honda", "Integra", "B600", "987654321", "메인 3", "가속이 좋아요", ""),
            ("11월 4주차 시즌 페스티벌", "Chevrolet", "Corvette", "A700", "123 456 789", "도전", "1 < 2", "코너에 강함"),
            ("11월 4주차 시즌 페스티벌", "", "Car", "", "<script>bad</script>", "extra", "", ""),
        ))
        body = page.split("<main", 1)[1].split("</main>", 1)[0]
        self.assertIn("11월 4주차 시즌 페스티벌", body)
        self.assertIn("Chevrolet Corvette", body)
        self.assertIn("123 456 789", body)
        self.assertIn("1 &lt; 2", body)
        self.assertIn("코너에 강함", body)
        self.assertIn("미분류", body)
        self.assertNotIn("<script>", body)
        self.assertLess(body.index(">도전</h2>"), body.index(">메인3</h2>"))

    def test_rerender_replaces_old_season_with_empty_published_state(self):
        old = render(weekly(("지난 추천", "", "Old car", "", "", "", "", "")))
        new = render(weekly(("새 주차", "", "", "", "", "", "", "")))
        self.assertIn("Old car", old)
        self.assertNotIn("Old car", new)
        self.assertIn("새 주차", new)
        self.assertIn("게시된 페스티벌 추천이 없습니다.", new)

    def test_missing_mixed_and_truncated_data_cannot_overwrite_page(self):
        one = ("지난 주차", "", "One", "", "", "", "", "")
        two = ("새 주차", "", "Two", "", "", "", "", "")
        for source in ("<html>Unpublished</html>", weekly(one, two), weekly() + "too,short\n"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_weekly(source)

    def test_supports_event_title_alternate(self):
        label, groups = parse_weekly(weekly(
            ("주차", "", "Car", "", "", "메인1", "", ""),
            season_header="eventTitle",
        ))
        self.assertEqual(label, "주차")
        self.assertEqual(len(groups["메인1"]), 1)
