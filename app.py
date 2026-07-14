import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_migrate import Migrate
from werkzeug.utils import secure_filename
from datetime import datetime
import json

from config import Config
from models import db, AdminUser, Category, Product, Customer, Order, OrderItem, AppSetting

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # إنشاء مجلد instance إذا لم يكن موجوداً
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # تهيئة الإضافات
    db.init_app(app)
    migrate = Migrate(app, db)

    # فلاتر Jinja2 مخصصة
    @app.template_filter('format_currency')
    def format_currency(value):
        try:
            return f"{float(value):,.2f} ج.م"
        except (ValueError, TypeError):
            return "0.00 ج.م"

    @app.template_filter('format_date')
    def format_date(value):
        if value:
            return value.strftime('%Y-%m-%d %H:%M')
        return ""

    # middleware للتحقق من تسجيل الدخول
    @app.before_request
    def require_login():
        allowed_routes = {'login', 'static', 'admin_login', 'admin_logout', 'index'}
        if request.endpoint and 'admin' in request.endpoint and request.endpoint not in allowed_routes:
            if 'admin_logged_in' not in session:
                return redirect(url_for('admin_login'))

    # Root route
    @app.route('/')
    def index():
        products_list = get_catalog_products()[:3]
        return render_template('index.html', products=products_list)

    def serialize_product(product):
        if isinstance(product, dict):
            return product
        return {
            'id': product.id,
            'name': product.name,
            'description': product.description or 'منتج فاخر من مجموعة رشفان.',
            'price': float(product.price),
            'stock_quantity': product.stock_quantity,
            'image_url': product.image_url,
            'category_id': product.category_id,
            'is_active': product.is_active,
        }

    def get_catalog_products():
        products = Product.query.filter_by(is_active=True).order_by(Product.created_at.desc()).all()
        if products:
            return [serialize_product(product) for product in products]

        return [
            {
                'id': 1,
                'name': 'رشفان اليمني الأصيل',
                'description': 'حبوب يمنية نادرة مع نكهات فواكه مجففة وشوكولاتة داكنة.',
                'price': 180,
                'stock_quantity': 12,
                'image_url': 'assets/product_yemeni.png',
            },
            {
                'id': 2,
                'name': 'رشفان الحجازي الملكي',
                'description': 'بن عربي محمص بعناية مع الهيل والزعفران لفخامة عربية.',
                'price': 160,
                'stock_quantity': 8,
                'image_url': 'assets/product_hijazi.png',
            },
            {
                'id': 3,
                'name': 'رشفان المشرق الفاخر',
                'description': 'خلطة متوازنة بين الحلاوة والبهارات لتمنحك كوباً متكاملاً.',
                'price': 200,
                'stock_quantity': 5,
                'image_url': 'assets/hero-1.mp4',
            },
        ]

    def get_product_by_id(product_id):
        product = Product.query.get(product_id)
        if product:
            return serialize_product(product)

        for product in get_catalog_products():
            if product['id'] == product_id:
                return product
        return None

    def get_cart_items():
        cart = session.get('cart', {})
        items = []
        for product_id, quantity in cart.items():
            product = get_product_by_id(int(product_id))
            if not product:
                continue
            quantity = max(int(quantity), 0)
            if quantity <= 0:
                continue
            items.append({
                'product': product,
                'quantity': quantity,
                'line_total': float(product['price']) * quantity,
            })
        return items

    def get_cart_summary():
        items = get_cart_items()
        subtotal = sum(item['line_total'] for item in items)
        shipping = 0 if subtotal >= 200 else 25
        total = subtotal + shipping
        return {
            'items': items,
            'subtotal': subtotal,
            'shipping': shipping,
            'total': total,
            'count': sum(item['quantity'] for item in items),
        }

    @app.context_processor
    def inject_cart_context():
        summary = get_cart_summary()
        return {
            'cart_count': summary['count'],
            'cart_total': summary['total'],
        }

    @app.route('/products')
    def products():
        products_list = get_catalog_products()
        return render_template('products.html', products=products_list)

    @app.route('/products/<int:product_id>')
    def product_detail(product_id):
        product = get_product_by_id(product_id)
        if not product:
            flash('المنتج غير موجود.', 'error')
            return redirect(url_for('products'))
        return render_template('product_detail.html', product=product)

    @app.route('/cart', methods=['GET'])
    def cart():
        summary = get_cart_summary()
        return render_template('cart.html', cart=summary)

    @app.route('/cart/add/<int:product_id>', methods=['POST'])
    def add_to_cart(product_id):
        product = get_product_by_id(product_id)
        if not product:
            flash('المنتج غير متاح.', 'error')
            return redirect(url_for('products'))

        cart = session.get('cart', {})
        cart[str(product_id)] = cart.get(str(product_id), 0) + 1
        session['cart'] = cart
        flash(f'تمت إضافة {product["name"]} إلى السلة.', 'success')
        return redirect(request.referrer or url_for('products'))

    @app.route('/cart/update/<int:product_id>', methods=['POST'])
    def update_cart(product_id):
        quantity = int(request.form.get('quantity', 0) or 0)
        cart = session.get('cart', {})
        if quantity <= 0:
            cart.pop(str(product_id), None)
        else:
            cart[str(product_id)] = quantity
        session['cart'] = cart
        return redirect(url_for('cart'))

    @app.route('/cart/remove/<int:product_id>', methods=['POST'])
    def remove_from_cart(product_id):
        cart = session.get('cart', {})
        cart.pop(str(product_id), None)
        session['cart'] = cart
        flash('تمت إزالة المنتج من السلة.', 'success')
        return redirect(url_for('cart'))

    @app.route('/checkout', methods=['GET', 'POST'])
    def checkout():
        summary = get_cart_summary()
        if not summary['items']:
            flash('السلة فارغة، أضف منتجات أولاً.', 'error')
            return redirect(url_for('cart'))

        if request.method == 'POST':
            session['cart'] = {}
            flash('تمت معالجة طلبك بنجاح! سنقوم بالتواصل معك قريباً.', 'success')
            return redirect(url_for('checkout_success'))

        return render_template('checkout.html', cart=summary)

    @app.route('/checkout/success')
    def checkout_success():
        return render_template('checkout_success.html')

    # Routes Authentication
    @app.route('/admin/login', methods=['GET', 'POST'])
    def admin_login():
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')

            admin = AdminUser.query.filter_by(username=username).first()
            if admin and admin.check_password(password):
                session['admin_logged_in'] = True
                session['admin_username'] = admin.username
                flash('تم تسجيل الدخول بنجاح!', 'success')
                return redirect(url_for('admin_dashboard'))

            # Backup login using environment/config credentials if no admin record exists yet
            if username == app.config['ADMIN_USERNAME'] and password == app.config['ADMIN_PASSWORD']:
                session['admin_logged_in'] = True
                session['admin_username'] = username
                flash('تم تسجيل الدخول بنجاح!', 'success')
                return redirect(url_for('admin_dashboard'))

            flash('اسم المستخدم أو كلمة المرور غير صحيحة!', 'error')

        return render_template('admin/login.html')

    @app.route('/admin/logout')
    def admin_logout():
        session.clear()
        flash('تم تسجيل الخروج بنجاح!', 'success')
        return redirect(url_for('admin_login'))

    # Dashboard Routes
    @app.route('/admin/')
    def admin_dashboard():
        # إحصائيات سريعة
        total_products = Product.query.count()
        total_orders = Order.query.count()
        total_customers = Customer.query.count()

        # إجمالي الإيرادات
        total_revenue = db.session.query(db.func.sum(Order.total_amount)).filter(
            Order.status == 'completed'
        ).scalar() or 0

        # أحدث الطلبات
        recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()

        # المنتجات منخفضة المخزون
        low_stock_products = Product.query.filter(
            Product.stock_quantity <= 10
        ).order_by(Product.stock_quantity.asc()).limit(5).all()

        return render_template('admin/dashboard.html',
                            total_products=total_products,
                            total_orders=total_orders,
                            total_customers=total_customers,
                            total_revenue=total_revenue,
                            recent_orders=recent_orders,
                            low_stock_products=low_stock_products)

    # Product Management Routes
    @app.route('/admin/products')
    def admin_products():
        category_filter = request.args.get('category', '')
        search_query = request.args.get('search', '')

        query = Product.query

        if category_filter:
            query = query.filter(Product.category_id == category_filter)

        if search_query:
            query = query.filter(Product.name.ilike(f'%{search_query}%'))

        products = query.order_by(Product.created_at.desc()).all()
        categories = Category.query.all()

        return render_template('admin/products.html',
                            products=products,
                            categories=categories,
                            current_category=category_filter,
                            search_query=search_query)

    @app.route('/admin/products/create', methods=['GET', 'POST'])
    def admin_create_product():
        if request.method == 'POST':
            try:
                name = request.form.get('name')
                description = request.form.get('description')
                price = float(request.form.get('price') or 0)
                stock_quantity = int(request.form.get('stock_quantity') or 0)
                category_id = int(request.form.get('category_id') or 0)

                # معالجة رفع الصورة
                image_file = request.files.get('image')
                image_url = None

                if image_file and image_file.filename:
                    filename = secure_filename(image_file.filename)
                    unique_filename = f"{datetime.now().timestamp()}_{filename}"
                    image_path = os.path.join(app.config['UPLOAD_FOLDER'], 'products', unique_filename)
                    os.makedirs(os.path.dirname(image_path), exist_ok=True)
                    image_file.save(image_path)
                    image_url = f"uploads/products/{unique_filename}"

                product = Product(
                    name=name,
                    description=description,
                    price=price,
                    stock_quantity=stock_quantity,
                    category_id=category_id,
                    image_url=image_url
                )

                db.session.add(product)
                db.session.commit()

                flash('تم إضافة المنتج بنجاح!', 'success')
                return redirect(url_for('admin_products'))

            except Exception as e:
                db.session.rollback()
                flash(f'حدث خطأ أثناء إضافة المنتج: {str(e)}', 'error')

        categories = Category.query.all()
        return render_template('admin/product_form.html', categories=categories)

    @app.route('/admin/products/<int:product_id>/edit', methods=['GET', 'POST'])
    def admin_edit_product(product_id):
        product = Product.query.get_or_404(product_id)

        if request.method == 'POST':
            try:
                product.name = request.form.get('name')
                product.description = request.form.get('description')
                product.price = float(request.form.get('price') or 0)
                product.stock_quantity = int(request.form.get('stock_quantity') or 0)
                product.category_id = int(request.form.get('category_id') or 0)
                product.is_active = bool(request.form.get('is_active'))

                # معالجة رفع الصورة
                image_file = request.files.get('image')
                if image_file and image_file.filename:
                    filename = secure_filename(image_file.filename)
                    unique_filename = f"{datetime.now().timestamp()}_{filename}"
                    image_path = os.path.join(app.config['UPLOAD_FOLDER'], 'products', unique_filename)
                    os.makedirs(os.path.dirname(image_path), exist_ok=True)
                    image_file.save(image_path)
                    product.image_url = f"uploads/products/{unique_filename}"

                db.session.commit()
                flash('تم تحديث المنتج بنجاح!', 'success')
                return redirect(url_for('admin_products'))

            except Exception as e:
                db.session.rollback()
                flash(f'حدث خطأ أثناء تحديث المنتج: {str(e)}', 'error')

        categories = Category.query.all()
        return render_template('admin/product_form.html', product=product, categories=categories)

    @app.route('/admin/products/<int:product_id>/delete', methods=['POST'])
    def admin_delete_product(product_id):
        product = Product.query.get_or_404(product_id)

        try:
            db.session.delete(product)
            db.session.commit()
            flash('تم حذف المنتج بنجاح!', 'success')
        except Exception as e:
            db.session.rollback()
            flash('لا يمكن حذف المنتج لأنه مرتبط بطلبات!', 'error')

        return redirect(url_for('admin_products'))

    # Order Management Routes
    @app.route('/admin/orders')
    def admin_orders():
        status_filter = request.args.get('status', '')

        query = Order.query

        if status_filter:
            query = query.filter(Order.status == status_filter)

        orders = query.order_by(Order.created_at.desc()).all()

        return render_template('admin/orders.html',
                            orders=orders,
                            current_status=status_filter)

    @app.route('/admin/orders/<int:order_id>')
    def admin_order_detail(order_id):
        order = Order.query.get_or_404(order_id)
        return render_template('admin/order_detail.html', order=order)

    @app.route('/admin/orders/<int:order_id>/update-status', methods=['POST'])
    def admin_update_order_status(order_id):
        order = Order.query.get_or_404(order_id)
        new_status = request.form.get('status')

        if new_status in ['pending', 'processing', 'completed', 'cancelled']:
            order.status = new_status
            db.session.commit()
            flash('تم تحديث حالة الطلب بنجاح!', 'success')
        else:
            flash('حالة الطلب غير صالحة!', 'error')

        return redirect(url_for('admin_order_detail', order_id=order_id))

    # Customer Management Routes
    @app.route('/admin/customers')
    def admin_customers():
        search_query = request.args.get('search', '')

        query = Customer.query

        if search_query:
            query = query.filter(
                db.or_(
                    Customer.name.ilike(f'%{search_query}%'),
                    Customer.email.ilike(f'%{search_query}%')
                )
            )

        customers = query.order_by(Customer.created_at.desc()).all()

        return render_template('admin/customers.html',
                            customers=customers,
                            search_query=search_query)

    # Categories Management
    @app.route('/admin/categories')
    def admin_categories():
        categories = Category.query.all()
        return render_template('admin/categories.html', categories=categories)

    @app.route('/admin/categories/create', methods=['POST'])
    def admin_create_category():
        name = request.form.get('name')
        description = request.form.get('description')

        if name:
            category = Category(name=name, description=description)
            db.session.add(category)
            db.session.commit()
            flash('تم إضافة الفئة بنجاح!', 'success')
        else:
            flash('اسم الفئة مطلوب!', 'error')

        return redirect(url_for('admin_categories'))

    # API Routes للطلبات السريعة
    @app.route('/admin/api/dashboard-stats')
    def api_dashboard_stats():
        total_products = Product.query.count()
        total_orders = Order.query.count()
        total_customers = Customer.query.count()
        total_revenue = db.session.query(db.func.sum(Order.total_amount)).filter(
            Order.status == 'completed'
        ).scalar() or 0

        return jsonify({
            'total_products': total_products,
            'total_orders': total_orders,
            'total_customers': total_customers,
            'total_revenue': float(total_revenue)
        })

    return app

# تهيئة التطبيق
app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)