"""Checks for the buyer-facing states of the training order."""

from django.test import TestCase
from django.urls import reverse


class OrderDemoApiTests(TestCase):
    fixtures = ["demo_order.json", "demo_completion.json"]

    @classmethod
    def setUpTestData(cls):
        cls.detail_url = reverse("order-detail", kwargs={"number": "853933"})
        cls.invoice_url = reverse(
            "order-invoice-download", kwargs={"number": "853933"}
        )

    def test_received_state_has_no_prices_or_invoice(self):
        response = self.client.get(self.detail_url, {"demo": "received"})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["items"]), 10)
        self.assertEqual(payload["summary"]["pricedCount"], 0)
        self.assertIsNone(payload["summary"]["amountRubles"])
        self.assertFalse(payload["invoice"]["available"])

    def test_matching_state_excludes_unmatched_position_from_total(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["demoState"], "matching")
        self.assertEqual(payload["summary"]["pricedCount"], 9)
        self.assertEqual(payload["summary"]["amountRubles"], "131786.00")
        self.assertIsNone(payload["items"][-1]["offer"])
        self.assertFalse(payload["invoice"]["available"])
        self.assertEqual(self.client.get(self.invoice_url).status_code, 404)

    def test_ready_state_includes_tenth_offer_and_matching_invoice_amount(self):
        response = self.client.get(self.detail_url, {"demo": "offer_ready"})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["summary"]["pricedCount"], 10)
        self.assertEqual(payload["summary"]["amountRubles"], "134786.00")
        self.assertTrue(payload["summary"]["isFinal"])
        self.assertTrue(payload["items"][-1]["offer"]["isDemoCompletion"])
        self.assertEqual(payload["invoice"]["amountRubles"], "134786.00")
        self.assertTrue(payload["invoice"]["available"])
        self.assertEqual(payload["payment"]["status"], "unpaid")
