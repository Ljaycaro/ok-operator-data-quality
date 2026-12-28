"""Run from the project root with: python -m unittest"""

import unittest

from src.cleaning import (clean_phone, clean_pobox, clean_state, clean_text, clean_zip,
                          make_name_key, parse_street, split_person_name, tag_entity)


class TestCleaning(unittest.TestCase):
    def test_text(self):
        self.assertEqual(clean_text("  Acme   Oil "), "ACME OIL")
        self.assertIsNone(clean_text(float("nan")))

    def test_state(self):
        self.assertEqual(clean_state("ok"), "OK")
        self.assertIsNone(clean_state("ZZ"))

    def test_zip(self):
        self.assertEqual(clean_zip("73102-1234", "OK"), "73102")
        self.assertEqual(clean_zip("731021234", "OK"), "73102")
        self.assertEqual(clean_zip("7030", "NJ"), "07030")
        self.assertIsNone(clean_zip("7310", "OK"))
        self.assertIsNone(clean_zip("T2P 3N8", "AB"))

    def test_phone(self):
        self.assertEqual(clean_phone("(405) 555-1234"), "4055551234")
        self.assertEqual(clean_phone("4055551234 ext102"), "4055551234")
        self.assertIsNone(clean_phone("(918) 000-0000"))
        self.assertIsNone(clean_phone("5551234"))

    def test_pobox(self):
        self.assertEqual(clean_pobox("P.O. Box 12"), "PO BOX 12")
        self.assertIsNone(clean_pobox("Suite 200"))

    def test_name_key(self):
        self.assertEqual(make_name_key("Acme Oil & Gas Company, L.L.C."),
                         make_name_key("ACME OIL AND GAS CO LLC"))


class TestParsing(unittest.TestCase):
    def test_street(self):
        parts = parse_street("6402-B N EXAMPLE AVE STE 200")
        self.assertEqual(parts["street_number"], "6402-B")
        self.assertEqual(parts["street_direction"], "N")
        self.assertEqual(parts["street_name"], "EXAMPLE AVE")
        self.assertEqual(parts["unit"], "STE 200")

    def test_rural(self):
        self.assertEqual(parse_street("RR2 BOX 10")["address_type"], "rural route")

    def test_person(self):
        parts = split_person_name("DOE JR JOHN Q & JANE")
        self.assertEqual((parts["last_name"], parts["first_name"], parts["middle_name"],
                          parts["name_suffix"], parts["is_joint"]),
                         ("DOE", "JOHN", "Q", "JR", True))


class TestTagging(unittest.TestCase):
    def test_rule_order(self):
        examples = {
            "ACME ENERGY LLC": "company",
            "ACME TRUST INC": "company",
            "FIRST EXAMPLE BANK & TRUST": "company",
            "EXAMPLE REAL ESTATE INC": "company",
            "DOE JANE FAMILY TRUST": "trust",
            "DOE JOHN ESTATE OF": "estate",
            "EXAMPLE PUBLIC WORKS AUTHORITY": "government",
            "DOE JOHN DBA DOE OIL COMPANY": "individual",
            "DOE JOHN Q": "individual",
        }
        for name, expected in examples.items():
            with self.subTest(name=name):
                self.assertEqual(tag_entity(name)[0], expected)


if __name__ == "__main__":
    unittest.main()
