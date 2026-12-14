from books.openlibrary import search
from django.test import TestCase
from unittest.mock import patch
from datetime import date


class OpenLibrarySearchTests(TestCase):
    @patch("books.openlibrary.requests.get")
    def test_normalizes_result(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "docs": [{
                "title": "Dune",
                "author_name": ["Frank Herbert"],
                "first_publish_year": 1965,
                "isbn": ["9780441013593"],
                "cover_i": 123,
                "number_of_pages_median": 412,
                "publisher": ["Ace"],
            }]
        }
        results = search("dune")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "Dune")
        self.assertEqual(results[0]["author"], "Frank Herbert")
        self.assertEqual(results[0]["publication_date"], date(1965, 1, 1))
        self.assertIn("123", results[0]["cover_url"])

    @patch("books.openlibrary.requests.get")
    def test_handles_failure(self, mock_get):
        import requests
        mock_get.side_effect = requests.Timeout()
        self.assertEqual(search("dune"), [])