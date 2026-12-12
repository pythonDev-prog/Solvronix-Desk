"""All Apps page and its cards render in the session language (Arabic)."""

from pathlib import Path
import csv
import unittest


ROOT = Path(__file__).resolve().parents[1]
MODULE_CARDS = ROOT / "solvronix_desk" / "public" / "js" / "module_cards.js"
ALL_APPS = (
    ROOT
    / "solvronix_desk"
    / "solvronix_desk"
    / "page"
    / "all_apps"
    / "all_apps.js"
)
AR_CSV = ROOT / "solvronix_desk" / "translations" / "ar.csv"


def _ar_catalog():
    with AR_CSV.open(encoding="utf-8", newline="") as fh:
        return {row[0]: row[1] for row in csv.reader(fh) if len(row) >= 2}


class AllAppsTranslationTest(unittest.TestCase):
    def test_cards_prefer_server_localized_label(self):
        js = MODULE_CARDS.read_text(encoding="utf-8")
        self.assertIn("page.label", js)
        self.assertIn("customTitle !== rawTitle", js)

    def test_descriptions_skeletons_and_grid_strings_are_translated(self):
        js = MODULE_CARDS.read_text(encoding="utf-8")
        self.assertIn("__(cfg.desc)", js)
        self.assertIn('__("Loading")', js)
        self.assertIn('__("Please wait")', js)
        self.assertIn('__("All Apps")', js)
        self.assertIn('__("Jump to any workspace from here")', js)
        self.assertIn('__("Search apps…")', js)
        self.assertIn('__("No workspaces found.")', js)
        self.assertIn('__("No apps match your search.")', js)
        self.assertNotIn(">Loading</div>", js)
        self.assertNotIn(">All Apps</div>", js)

    def test_search_matches_localized_and_english_names(self):
        self.assertIn("data-search", MODULE_CARDS.read_text(encoding="utf-8"))
        self.assertIn("data-search", ALL_APPS.read_text(encoding="utf-8"))

    def test_arabic_catalog_covers_all_apps_strings(self):
        catalog = _ar_catalog()
        for source in (
            "All Apps",
            "Jump to any workspace from here",
            "Search apps…",
            "Workspace data unavailable.",
            "1 workspace is hidden by your module settings. Ask your administrator if you need it.",
            "{0} workspaces are hidden by your module settings. Ask your administrator if you need them.",
            "No apps match your search.",
            "Loading",
            "Please wait",
            "Module",
            "Invoices, ledger & balance sheets",
            "Purchase orders & suppliers",
            "Warehouses, items & deliveries",
            "Salary slips & payroll runs",
            "Fixed assets & depreciation",
        ):
            self.assertIn(source, catalog, source)
            self.assertTrue(catalog[source].strip(), source)
        # Accounting terms use ERPNext's Arabic vocabulary.
        self.assertIn("الأستاذ", catalog["Invoices, ledger & balance sheets"])
        self.assertIn("المركز المالي", catalog["Invoices, ledger & balance sheets"])
        self.assertIn("الرواتب", catalog["Salary slips & payroll runs"])
        self.assertIn("الإهلاك", catalog["Fixed assets & depreciation"])


if __name__ == "__main__":
    unittest.main()
