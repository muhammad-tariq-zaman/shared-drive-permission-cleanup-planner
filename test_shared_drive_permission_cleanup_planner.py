import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import plan

def row(folder, owner="o", users=5, last_access=10, sensitive="no"):
    return {"folder": folder, "owner": owner,
            "users_with_access": str(users),
            "last_access_days_ago": str(last_access),
            "sensitive": sensitive}

class TestSharedDrivePermissionCleanupPlanner(unittest.TestCase):
    def test_stale_folder_is_archive(self):
        r, _ = plan([row("\\files\\old", last_access=200)])
        self.assertEqual(r[0]["verdict"], "ARCHIVE")

    def test_recent_folder_is_ok(self):
        r, _ = plan([row("\\files\\new", last_access=5)])
        self.assertEqual(r[0]["verdict"], "OK")

    def test_sensitive_broad_folder_is_restrict(self):
        r, _ = plan([row("\\files\\legal", users=40, sensitive="yes")])
        self.assertEqual(r[0]["verdict"], "RESTRICT")

    def test_sensitive_narrow_folder_is_ok(self):
        r, _ = plan([row("\\files\\legal", users=10, sensitive="yes")])
        self.assertEqual(r[0]["verdict"], "OK")

    def test_broad_non_sensitive_folder_is_review(self):
        r, _ = plan([row("\\files\\public", users=120)])
        self.assertEqual(r[0]["verdict"], "REVIEW")

    def test_archive_beats_restrict(self):
        r, _ = plan([row("\\files\\old", users=40, last_access=300,
                         sensitive="yes")])
        self.assertEqual(r[0]["verdict"], "ARCHIVE")

    def test_archive_sorts_first(self):
        r, _ = plan([row("\\files\\ok", last_access=5),
                     row("\\files\\old", last_access=300)])
        self.assertEqual([f["folder"] for f in r],
                         ["\\files\\old", "\\files\\ok"])

    def test_invalid_row_is_skipped(self):
        r, skipped = plan([row("\\files\\ok"),
                           {"folder": "\\files\\bad", "owner": "o",
                            "users_with_access": "many",
                            "last_access_days_ago": "5",
                            "sensitive": "no"}])
        self.assertEqual((len(r), skipped), (1, 1))

    def test_empty_input(self):
        self.assertEqual(plan([]), ([], 0))

if __name__ == "__main__":
    unittest.main()
