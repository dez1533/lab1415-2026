import json
import os
import tempfile
import unittest

from src.quotes_api.app import (
    create_app,
    filter_quotes,
    get_next_id,
    load_quotes,
    pick_random_quote,
    save_quotes,
)


class TestQuotesPetProject(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.sample_path = os.path.join(self.tmpdir.name, "test_quotes.json")
        self.sample_data = [
            {"id": 1, "quote": "Quote one", "author": "Ada Lovelace", "category": "tech"},
            {"id": 2, "quote": "Quote two", "author": "Alan Turing", "category": "tech"},
            {"id": 3, "quote": "Quote three", "author": "Grace Hopper", "category": "leadership"},
        ]
        save_quotes(self.sample_data, self.sample_path)
        self.app = create_app(self.sample_path)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_load_and_save_quotes(self):
        loaded = load_quotes(self.sample_path)
        self.assertEqual(len(loaded), 3)
        self.assertEqual(loaded[0]["author"], "Ada Lovelace")

    def test_get_next_id(self):
        self.assertEqual(get_next_id(self.sample_data), 4)
        self.assertEqual(get_next_id([]), 1)

    def test_filter_by_category_and_author(self):
        by_cat = filter_quotes(self.sample_data, category="TECH")
        self.assertEqual(len(by_cat), 2)
        by_author = filter_quotes(self.sample_data, author="turing")
        self.assertEqual(len(by_author), 1)
        self.assertEqual(by_author[0]["id"], 2)

    def test_pick_random_quote_found_and_not_found(self):
        found = pick_random_quote(self.sample_data, category="leadership")
        self.assertIsNotNone(found)
        self.assertEqual(found["author"], "Grace Hopper")
        missing = pick_random_quote(self.sample_data, author="Unknown Author")
        self.assertIsNone(missing)

    def test_api_random_and_create_and_delete(self):
        res = self.client.get("/api/quotes/random?category=tech")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["category"], "tech")

        bad_res = self.client.get("/api/quotes/random?category=nonexistent")
        self.assertEqual(bad_res.status_code, 404)

        post_res = self.client.post(
            "/api/quotes",
            data=json.dumps({"quote": "Test quote", "author": "Artem", "category": "dev"}),
            content_type="application/json",
        )
        self.assertEqual(post_res.status_code, 201)
        created_id = post_res.get_json()["id"]

        del_res = self.client.delete(f"/api/quotes/{created_id}")
        self.assertEqual(del_res.status_code, 200)


if __name__ == "__main__":
    unittest.main()