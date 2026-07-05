import os
import sys
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app, db
from models import Category, Product


class StorefrontRoutesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
            SECRET_KEY='test-secret-key',
        )
        self.client = self.app.test_client()

        with self.app.app_context():
            db.drop_all()
            db.create_all()
            category = Category(name='القهوة المختصة', description='منوعة')
            db.session.add(category)
            db.session.flush()
            product = Product(
                name='إسبريسو رشفان',
                description='قهوة مختصة ذات نكهة غنية',
                price=25.0,
                stock_quantity=10,
                category_id=category.id,
                image_url='uploads/products/demo.jpg',
            )
            db.session.add(product)
            db.session.commit()

    def test_home_page_renders_public_storefront(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('رشفان', response.get_data(as_text=True))

    def test_products_page_renders_catalog(self):
        response = self.client.get('/products')
        self.assertEqual(response.status_code, 200)
        self.assertIn('إسبريسو رشفان', response.get_data(as_text=True))

    def test_product_detail_page_renders_selected_product(self):
        response = self.client.get('/products/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn('إسبريسو رشفان', response.get_data(as_text=True))

    def test_cart_and_checkout_pages_are_available(self):
        self.assertEqual(self.client.get('/cart').status_code, 200)
        self.assertEqual(self.client.get('/checkout').status_code, 200)

    def test_support_and_policy_pages_are_available(self):
        for path in ['/about', '/contact', '/guide', '/faq', '/privacy', '/shipping']:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)


if __name__ == '__main__':
    unittest.main(verbosity=2)
