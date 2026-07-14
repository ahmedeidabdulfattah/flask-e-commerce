import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app


class AdminAuthTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_login_page_is_accessible_without_session(self):
        response = self.client.get('/admin/login', follow_redirects=False)
        self.assertEqual(response.status_code, 200)

    def test_admin_dashboard_redirects_to_login_without_session(self):
        response = self.client.get('/admin/', follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/admin/login')


if __name__ == '__main__':
    unittest.main()
