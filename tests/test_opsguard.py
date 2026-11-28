
import os
import sys
import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

# Locate source directory
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from fastapi import HTTPException
from data_loader import load_data
from risk_engine import analyze_risks

import alert_history
import api


class TestOpsGuard(unittest.TestCase):

    # Prepare isolated testing environment
    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        test_db = (
            Path(self.temp_dir.name) / "test_alerts.db"
        )

        db_patch = patch.object(
            alert_history, "DB_PATH", test_db
        )

        db_patch.start()
        self.addCleanup(db_patch.stop)

        env_patch = patch.dict(
            os.environ,
            {"ALERT_API_TOKEN": "test-token"}
        )

        env_patch.start()
        self.addCleanup(env_patch.stop)

    # TC-01: Dataset loading
    def test_01_data_loading(self):

        orders, inventory, settings = load_data()

        self.assertEqual(len(orders), 12)
        self.assertEqual(len(inventory), 6)
        self.assertFalse(settings.empty)

    # TC-02: Risk detection
    def test_02_risk_detection(self):

        orders, inventory = analyze_risks()

        self.assertEqual(len(orders), 10)

        self.assertEqual(
            int((orders["days_remaining"] < 0).sum()),
            2
        )

        self.assertEqual(
            int((orders["risk_level"] == "HIGH").sum()),
            5
        )

    # TC-03: Inventory analysis
    def test_03_inventory_analysis(self):

        _, inventory = analyze_risks()

        shortages = inventory[
            inventory["shortage"] > 0
        ]

        self.assertEqual(len(shortages), 3)

        actual = dict(zip(
            shortages["product"],
            shortages["shortage"]
        ))

        self.assertEqual(
            actual["Hydraulic Seals"], 50
        )

        self.assertEqual(
            actual["Industrial Bearings"], 40
        )

        self.assertEqual(
            actual["Machine Filters"], 12
        )

    # TC-04: Duplicate prevention
    def test_04_duplicate_prevention(self):

        _, first = alert_history.reserve_alert("HIGH")
        _, second = alert_history.reserve_alert("HIGH")

        self.assertTrue(first)
        self.assertFalse(second)

    # TC-05: API security
    def test_05_api_security(self):

        with self.assertRaises(HTTPException) as error:

            api.send_alert(
                x_alert_token="invalid-token"
            )

        self.assertEqual(
            error.exception.status_code, 401
        )

    # TC-06: No high risk
    def test_06_no_high_risk(self):

        with patch(
            "api.get_operational_risks",
            return_value={"requires_alert": False}
        ):

            with patch(
                "api.send_operational_alert"
            ) as mock_email:

                result = api.send_alert(
                    x_alert_token="test-token"
                )

                self.assertEqual(
                    result["status"], "skipped"
                )

                self.assertFalse(result["email_sent"])

                mock_email.assert_not_called()

    # TC-07: Successful alert
    def test_07_successful_alert(self):

        with patch(
            "api.send_operational_alert",
            return_value=True
        ) as mock_email:

            result = api.send_alert(
                x_alert_token="test-token"
            )

            self.assertTrue(result["email_sent"])

            mock_email.assert_called_once()

            history = alert_history.get_alert_history()

            self.assertEqual(
                history[0]["status"], "SENT"
            )

    # TC-08: Failed email delivery
    def test_08_failed_delivery(self):

        with patch(
            "api.send_operational_alert",
            side_effect=RuntimeError("SMTP failure")
        ):

            with self.assertRaises(HTTPException) as error:

                api.send_alert(
                    x_alert_token="test-token"
                )

            self.assertEqual(
                error.exception.status_code, 502
            )

            history = alert_history.get_alert_history()

            self.assertEqual(
                history[0]["status"], "FAILED"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
