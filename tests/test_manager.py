"""
Automated tests for the IT Helpdesk Ticket Manager.

Run from the project folder:
    python -m unittest discover -s tests -v

A temporary database is used so the real helpdesk.db is never modified.
"""

import os
import shutil
import tempfile
import unittest
from contextlib import closing

import api
import database


class HelpdeskManagerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._original_db_path = database.DB_PATH
        cls._tmp_dir = tempfile.mkdtemp(prefix="helpdesk_test_")
        database.DB_PATH = os.path.join(cls._tmp_dir, "helpdesk.db")
        database.init_db()

    @classmethod
    def tearDownClass(cls):
        database.DB_PATH = cls._original_db_path
        shutil.rmtree(cls._tmp_dir, ignore_errors=True)

    def setUp(self):
        # Start every test with an empty tickets table.
        with closing(database.get_connection()) as conn:
            conn.execute(f"DELETE FROM {database.TABLE_NAME}")
            conn.commit()
        self.client = api.app.test_client()

    # ---------- Database ----------
    def test_01_database_created_with_exact_schema(self):
        self.assertTrue(os.path.exists(database.DB_PATH))
        with closing(database.get_connection()) as conn:
            columns = [
                row["name"]
                for row in conn.execute(f"PRAGMA table_info({database.TABLE_NAME})")
            ]
        self.assertEqual(
            columns,
            ["ticket_id", "raised_by", "issue_type", "raised_date", "status"],
        )

    def test_02_insert_and_retrieve_records(self):
        ticket_id = database.insert_ticket(
            "Ananya", "Wi-Fi issue", "2026-12-19", "Open"
        )
        tickets = database.fetch_all_tickets()
        self.assertEqual(len(tickets), 1)
        self.assertEqual(tickets[0]["ticket_id"], ticket_id)
        self.assertEqual(tickets[0]["raised_by"], "Ananya")
        self.assertEqual(tickets[0]["issue_type"], "Wi-Fi issue")
        self.assertEqual(tickets[0]["raised_date"], "2026-12-19")
        self.assertEqual(tickets[0]["status"], "Open")

    def test_03_total_tickets_raised_from_database(self):
        self.assertEqual(database.get_total_tickets(), 0)
        database.insert_ticket("A", "Wi-Fi issue", "2026-12-01", "Open")
        database.insert_ticket("B", "Software install", "2026-12-02", "Assigned")
        database.insert_ticket("C", "Wi-Fi issue", "2026-12-03", "Closed")
        self.assertEqual(database.get_total_tickets(), 3)

    def test_04_most_common_issue_type_from_database(self):
        database.insert_ticket("A", "Wi-Fi issue", "2026-12-01", "Open")
        database.insert_ticket("B", "Wi-Fi issue", "2026-12-02", "Assigned")
        database.insert_ticket("C", "Software install", "2026-12-03", "Closed")
        issue, count = database.get_most_common_issue()
        self.assertEqual(issue, "Wi-Fi issue")
        self.assertEqual(count, 2)

    def test_05_status_summary_from_database(self):
        database.insert_ticket("A", "Wi-Fi issue", "2026-12-01", "Open")
        database.insert_ticket("B", "Wi-Fi issue", "2026-12-02", "Open")
        database.insert_ticket("C", "Software install", "2026-12-03", "Assigned")
        database.insert_ticket("D", "Printer issue", "2026-12-04", "Closed")
        summary = database.get_status_summary()
        self.assertEqual(summary, {"Open": 2, "Assigned": 1, "Closed": 1})

    def test_06_status_summary_changes_after_insert(self):
        database.insert_ticket("A", "Wi-Fi issue", "2026-12-01", "Closed")
        self.assertEqual(database.get_status_summary()["Closed"], 1)
        database.insert_ticket("B", "Printer issue", "2026-12-02", "Closed")
        self.assertEqual(database.get_status_summary()["Closed"], 2)

    def test_07_validation(self):
        self.assertFalse(database.validate_ticket("", "Wi-Fi", "2026-12-19", "Open")[0])
        self.assertFalse(database.validate_ticket("A", "", "2026-12-19", "Open")[0])
        self.assertFalse(database.validate_ticket("A", "Wi-Fi", "not-a-date", "Open")[0])
        self.assertFalse(database.validate_ticket("A", "Wi-Fi", "2026-13-45", "Open")[0])
        self.assertFalse(database.validate_ticket("A", "Wi-Fi", "2026-12-19", "Pending")[0])
        self.assertTrue(database.validate_ticket("A", "Wi-Fi", "2026-12-19", "Assigned")[0])

    def test_08_parameterized_insert_is_safe(self):
        tricky = "O'Brien; DROP TABLE tickets;--"
        database.insert_ticket(tricky, "Wi-Fi issue", "2026-12-19", "Open")
        tickets = database.fetch_all_tickets()
        self.assertEqual(tickets[0]["raised_by"], tricky)
        self.assertEqual(database.get_total_tickets(), 1)

    def test_09_update_and_delete_crud(self):
        ticket_id = database.insert_ticket("A", "Wi-Fi issue", "2026-12-01", "Open")
        self.assertTrue(
            database.update_ticket(ticket_id, "A", "Wi-Fi issue", "2026-12-01", "Closed")
        )
        self.assertEqual(database.get_ticket(ticket_id)["status"], "Closed")
        self.assertTrue(database.delete_ticket(ticket_id))
        self.assertIsNone(database.get_ticket(ticket_id))

    # ---------- REST API ----------
    def test_10_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_11_api_add_ticket(self):
        response = self.client.post(
            "/tickets",
            json={
                "raised_by": "Rahul",
                "issue_type": "Software install",
                "raised_date": "2026-12-19",
                "status": "Open",
            },
        )
        self.assertEqual(response.status_code, 201)
        body = response.get_json()
        self.assertTrue(body["success"])
        self.assertEqual(body["ticket"]["raised_by"], "Rahul")
        self.assertEqual(database.get_total_tickets(), 1)

    def test_12_api_rejects_invalid_ticket(self):
        response = self.client.post(
            "/tickets",
            json={
                "raised_by": "",
                "issue_type": "Wi-Fi issue",
                "raised_date": "2026-12-19",
                "status": "Open",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])
        self.assertEqual(database.get_total_tickets(), 0)

    def test_13_api_view_and_stats(self):
        self.client.post(
            "/tickets",
            json={
                "raised_by": "A",
                "issue_type": "Wi-Fi issue",
                "raised_date": "2026-12-19",
                "status": "Assigned",
            },
        )
        self.assertEqual(len(self.client.get("/tickets").get_json()["tickets"]), 1)
        self.assertEqual(
            self.client.get("/stats/total").get_json()["total_tickets"], 1
        )
        common = self.client.get("/stats/most-common-issue").get_json()
        self.assertEqual(common["issue_type"], "Wi-Fi issue")
        self.assertEqual(common["count"], 1)
        summary = self.client.get("/stats/status-summary").get_json()["summary"]
        self.assertEqual(summary, {"Open": 0, "Assigned": 1, "Closed": 0})

    def test_14_api_update_delete_and_not_found(self):
        created = self.client.post(
            "/tickets",
            json={
                "raised_by": "A",
                "issue_type": "Wi-Fi issue",
                "raised_date": "2026-12-19",
                "status": "Open",
            },
        ).get_json()["ticket"]
        ticket_id = created["ticket_id"]
        updated = self.client.put(
            f"/tickets/{ticket_id}",
            json={
                "raised_by": "A",
                "issue_type": "Wi-Fi issue",
                "raised_date": "2026-12-19",
                "status": "Closed",
            },
        )
        self.assertTrue(updated.get_json()["success"])
        self.assertEqual(self.client.get(f"/tickets/{ticket_id}").get_json()["ticket"]["status"], "Closed")
        self.assertTrue(self.client.delete(f"/tickets/{ticket_id}").get_json()["success"])
        self.assertEqual(self.client.get(f"/tickets/{ticket_id}").status_code, 404)


    def test_15_issue_distribution_from_database_and_api(self):
        database.insert_ticket("A", "Wi-Fi issue", "2026-12-01", "Open")
        database.insert_ticket("B", "Wi-Fi issue", "2026-12-02", "Assigned")
        database.insert_ticket("C", "Software install", "2026-12-03", "Closed")
        expected = [
            {"issue_type": "Wi-Fi issue", "count": 2},
            {"issue_type": "Software install", "count": 1},
        ]
        self.assertEqual(database.get_issue_distribution(), expected)
        response = self.client.get("/stats/issue-distribution")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["distribution"], expected)


    def test_16_performance_indexes_exist(self):
        with closing(database.get_connection()) as conn:
            indexes = {row["name"] for row in conn.execute("PRAGMA index_list(tickets)")}
        for name in [
            "idx_tickets_status",
            "idx_tickets_issue_type",
            "idx_tickets_raised_date",
        ]:
            self.assertIn(name, indexes)


if __name__ == "__main__":
    unittest.main()
