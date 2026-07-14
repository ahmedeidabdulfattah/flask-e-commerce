from app import app, db, AdminUser, Category


def init_database():
    with app.app_context():
        # إنشاء جميع الجداول
        db.create_all()

        # إضافة مستخدم admin افتراضي
        if not AdminUser.query.first():
            admin = AdminUser(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)

        # إضافة فئات افتراضية
        default_categories = [
            'بن برازيلي', 'بن إثيوبي', 'خلطة عربية', 'بن كولومبي', 'بن يمني'
        ]

        for cat_name in default_categories:
            if not Category.query.filter_by(name=cat_name).first():
                category = Category(name=cat_name)
                db.session.add(category)

        db.session.commit()
        print("✅ تم تهيئة قاعدة البيانات بنجاح!")


if __name__ == '__main__':
    init_database()
