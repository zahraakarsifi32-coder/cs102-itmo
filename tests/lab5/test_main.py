
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.lab5 import main


class TestOrders(unittest.TestCase):

    def test_count_products(self):
        self.assertEqual(
            main.count_products("Сыр, Молоко, Сыр"),
            "Сыр x2, Молоко"
        )

    def test_valid_phone(self):
        self.assertIsNotNone(
            re.fullmatch(main.PHONE_PATTERN, "+7-921-456-78-90")
        )

    def test_invalid_phone(self):
        self.assertIsNone(
            re.fullmatch(main.PHONE_PATTERN, "+7-921-456")
        )
        self.assertIsNone(
            re.fullmatch(main.PHONE_PATTERN, "")
        )

    def test_country_sorting(self):
        countries = ["Франция", "Италия", "Россия"]
        self.assertEqual(
            sorted(countries, key=main.country_key),
            ["Россия", "Италия", "Франция"]
        )

    def test_priority_sorting(self):
        self.assertEqual(
            sorted(["LOW", "MAX", "MIDDLE"], key=main.PRIORITY.get),
            ["MAX", "MIDDLE", "LOW"]
        )

    def test_process_orders(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "orders.txt").write_text(
                "12345;Сыр, Сыр;Иван Иванов;Россия. Москва. Москва. Арбат;+7-921-456-78-90;MAX\n"
                "12346;Хлеб;Анна Петрова;;123;LOW\n",
                encoding="utf-8"
            )

            with patch.object(main, "FOLDER", path):
                main.main()

            valid = (path / "order_country.txt").read_text(
                encoding="utf-8"
            )
            errors = (path / "non_valid_orders.txt").read_text(
                encoding="utf-8"
            )

            self.assertEqual(valid.splitlines(), [
                "12345;Сыр x2;Иван Иванов;Москва. Москва. Арбат;+7-921-456-78-90;MAX"
            ])
            self.assertEqual(errors.splitlines(), [
                "12346;2;123",
                "12346;1;no data"
            ])


if __name__ == "__main__":
    unittest.main()
