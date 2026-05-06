from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

MOCK_PROPERTY = {
    "normalizedAddress": "123 Main St, Anytown, USA",
    "squareFootage": 2165,
    "lotSizeAcres": 0.43,
    "yearBuilt": 1975,
    "propertyType": "Townhouse",
    "bedrooms": 2,
    "bathrooms": 2,
    "roomCount": 5,
    "septicSystem": False,
    "lastSalePrice": 350000,
    "cached": False,
}


class PropertyViewTests(TestCase):
    @patch("properties.providers.provider2.Provider2.fetch")
    @patch("properties.providers.provider1.Provider1.fetch")
    def test_properties_endpoint_with_address(self, mock_p1_fetch, mock_p2_fetch):
        mock_p1_fetch.return_value = MOCK_PROPERTY
        mock_p2_fetch.return_value = MOCK_PROPERTY

        response = self.client.get(reverse("property_view"), data={"address": "123 Main St"})

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("providers", data)
        self.assertIn("Provider 1", data["providers"])
        self.assertIn("normalizedAddress", data["providers"]["Provider 1"])

    def test_properties_endpoint_without_address(self):
        response = self.client.get(reverse("property_view"))

        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn("error", data)
        self.assertEqual(data["error"], "Address is required")

    @patch("properties.providers.provider2.Provider2.fetch")
    @patch("properties.providers.provider1.Provider1.fetch")
    def test_provider_error_is_reported_in_errors_field(self, mock_p1_fetch, mock_p2_fetch):
        mock_p1_fetch.side_effect = Exception("Provider 1 unavailable")
        mock_p2_fetch.return_value = MOCK_PROPERTY

        response = self.client.get(reverse("property_view"), data={"address": "123 Main St"})

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("Provider 1", data["errors"])
        self.assertIn("Provider 2", data["providers"])

    @patch("properties.providers.provider2.Provider2.fetch")
    @patch("properties.providers.provider1.Provider1.fetch")
    def test_normalized_schema_fields_are_present(self, mock_p1_fetch, mock_p2_fetch):
        mock_p1_fetch.return_value = MOCK_PROPERTY
        mock_p2_fetch.return_value = MOCK_PROPERTY

        response = self.client.get(reverse("property_view"), data={"address": "123 Main St"})
        data = response.json()

        expected_fields = [
            "normalizedAddress",
            "squareFootage",
            "lotSizeAcres",
            "yearBuilt",
            "propertyType",
            "bedrooms",
            "bathrooms",
            "roomCount",
            "septicSystem",
            "lastSalePrice",
        ]
        for field in expected_fields:
            self.assertIn(field, data["providers"]["Provider 1"])
