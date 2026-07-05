from flask import session
from models import Category, Product


def get_storefront_products():
    return Product.query.filter(Product.is_active.is_(True)).order_by(Product.created_at.desc()).all()


def get_storefront_categories():
    return Category.query.order_by(Category.name.asc()).all()


def get_cart_items():
    cart = session.get('cart', [])
    if not isinstance(cart, list):
        cart = []
    return cart


def build_storefront_context(**extra):
    products = get_storefront_products()
    return {
        'products': products,
        'featured_products': products[:3],
        'categories': get_storefront_categories(),
        'features': [
            {
                'title': 'تحميص طازج',
                'description': 'نحمص قهوتنا بعناية فائقة وبدفعات صغيرة لضمان وصولها إليك بأعلى مستويات الطزاجة والنكهة.',
                'icon': 'local_fire_department',
            },
            {
                'title': 'بن فاخر',
                'description': 'ننتقي أفضل محاصيل البن من أرقى المزارع حول العالم لنقدّم لك تجربة تذوق استثنائية.',
                'icon': 'diamond',
            },
            {
                'title': 'توصيل سريع وآمن',
                'description': 'نضمن لك وصول قهوتك المفضلة بسرعة وأمان مع الحفاظ على جودة التغليف الفاخر.',
                'icon': 'local_shipping',
            },
        ],
        'testimonials': [
            {
                'name': 'سارة ح.',
                'quote': 'أشعر أن كل فنجان من رشفان يخلق لحظة خاصة في يومي.',
            },
            {
                'name': 'أحمد م.',
                'quote': 'الاهتمام بالتفاصيل والتوصيل السريع يجعل المتجر مميزاً حقاً.',
            },
        ],
        'faq_items': [
            {'question': 'كيف يتم تحميص البن؟', 'answer': 'نستخدم دفعات صغيرة ونراقب كل مرحلة حتى نحصل على نكهة متوازنة ومتكاملة.'},
            {'question': 'هل يمكنني تغيير عنوان التوصيل؟', 'answer': 'نعم، يمكنك تعديل العنوان خلال خطوات الدفع قبل تأكيد الطلب.'},
        ],
        'guide_sections': [
            {'title': 'اختيار القهوة المناسبة', 'body': 'ابدأ بنكهة خفيفة أو متوسطة بناءً على ذوقك وتفضيلاتك اليومية.'},
            {'title': 'طرق التحضير', 'body': 'اعتمد على طريقة البورتا أو الفلات واي أو الإسبريسو حسب طبيعة آخر رشفاتك.'},
        ],
        'nav_items': [
            {'label': 'المتجر', 'url': '/products'},
            {'label': 'قصتنا', 'url': '/about'},
            {'label': 'النجاح', 'url': '/order-success'},
            {'label': 'الدليل', 'url': '/guide'},
            {'label': 'الأسئلة', 'url': '/faq'},
        ],
        'cart_count': len(get_cart_items()),
        **extra,
    }
