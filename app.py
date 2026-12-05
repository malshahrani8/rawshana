import os
import io
import uuid
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image

# --- إعدادات التطبيق ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'rawshana_bisha_secret_key_2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rawshana_bisha.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB max per request

# --- إعدادات العمولة والآيبان (سهلة التعديل) ---
ADMIN_IBAN = "SA00 0000 0000 0000 0000 0000"
BANK_NAME = "بنك الراجحي"
BENEFICIARY_NAME = "منصة روشنـا"
COMMISSION_RATE = 0.025  # 2.5%

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- قاموس الترجمة ---
TRANSLATIONS = {
    'ar': {
        'app_name': 'روشنا', 'home': 'الرئيسية', 'search': 'بحث', 'add_ad': 'إضافة إعلان +', 'my_ads': 'إعلاناتي', 'profile': 'حسابي',
        'login': 'تسجيل الدخول', 'register': 'حساب جديد', 'logout': 'خروج', 'title': 'العنوان', 'price': 'السعر', 'negotiable': 'قابل للسوم',
        'category': 'الفئة', 'condition': 'الحالة', 'new': 'جديد', 'used_excellent': 'مستعمل - ممتاز', 'used': 'مستعمل',
        'neighborhood': 'الحي', 'description': 'الوصف', 'phone': 'رقم الجوال', 'submit': 'نشر الإعلان', 'views': 'مشاهدة',
        'contact_call': 'اتصال', 'contact_whatsapp': 'واتساب', 'report': 'إبلاغ', 'mark_sold': 'تم البيع',
        'sale_price_prompt': 'أدخل قيمة البيع النهائية لحساب العمولة:', 'commission_due': 'العمولة المستحقة (2.5%)',
        'iban_copy': 'نسخ الآيبان', 'confirm_sale': 'تأكيد البيع', 'pending': 'بانتظار التحويل', 'paid': 'تم التحويل',
        'admin': 'المشرف', 'total_ads': 'إجمالي الإعلانات', 'total_sold': 'مباع', 'total_commission': 'إجمالي العمولات',
        'delete': 'حذف', 'no_ads': 'لا توجد إعلانات حالياً', 'sar': 'ر.س', 'just_now': 'الآن', 'ago': 'منذ',
        'minutes': 'دقيقة', 'hours': 'ساعة', 'days': 'يوم', 'favorites': 'المفضلة', 'save': 'حفظ'
    },
    'en': {
        'app_name': 'Rawshana', 'home': 'Home', 'search': 'Search', 'add_ad': 'Post Ad +', 'my_ads': 'My Ads', 'profile': 'Profile',
        'login': 'Login', 'register': 'Register', 'logout': 'Logout', 'title': 'Title', 'price': 'Price', 'negotiable': 'Negotiable',
        'category': 'Category', 'condition': 'Condition', 'new': 'New', 'used_excellent': 'Used - Excellent', 'used': 'Used',
        'neighborhood': 'Neighborhood', 'description': 'Description', 'phone': 'Phone Number', 'submit': 'Post Ad', 'views': 'views',
        'contact_call': 'Call', 'contact_whatsapp': 'WhatsApp', 'report': 'Report', 'mark_sold': 'Mark as Sold',
        'sale_price_prompt': 'Enter final sale price to calculate commission:', 'commission_due': 'Commission Due (2.5%)',
        'iban_copy': 'Copy IBAN', 'confirm_sale': 'Confirm Sale', 'pending': 'Pending', 'paid': 'Paid',
        'admin': 'Admin', 'total_ads': 'Total Ads', 'total_sold': 'Sold', 'total_commission': 'Total Commission',
        'delete': 'Delete', 'no_ads': 'No ads available', 'sar': 'SAR', 'just_now': 'Just now', 'ago': 'ago',
        'minutes': 'min', 'hours': 'hours', 'days': 'days', 'favorites': 'Favorites', 'save': 'Save'
    }
}

CATEGORIES_AR = ['سيارات ومركبات', 'عقارات بيشة', 'أجهزة وإلكترونيات', 'أثاث ومفروشات', 'مواشي وطيور', 'مستلزمات زراعية وتمور', 'خدمات وأخرى']
CATEGORIES_EN = ['Vehicles', 'Bisha Real Estate', 'Electronics', 'Furniture', 'Livestock & Birds', 'Agricultural & Dates', 'Services & Others']
NEIGHBORHOODS_AR = ['وسط البلد', 'المطار', 'الخالدية', 'النزهة', 'الحزام', 'نمران', 'تبالة', 'النقيع', 'صمخ', 'الحازمي', 'الثنية']
NEIGHBORHOODS_EN = ['Downtown', 'Airport', 'Al Khalidiyah', 'Al Nuzha', 'Al Hizam', 'Namran', 'Tabalah', 'Al Naqie', 'Samkh', 'Al Hazmi', 'Al Thanyah']

# --- دوال مساعدة ---
def t(key):
    lang = session.get('lang', 'ar')
    return TRANSLATIONS[lang].get(key, key)

def time_ago(date):
    lang = session.get('lang', 'ar')
    now = datetime.utcnow()
    diff = now - date
    if diff.days > 0: return f"{diff.days} {t('days')} {t('ago')}" if lang == 'ar' else f"{diff.days} {t('days')} {t('ago')}"
    if diff.seconds // 3600 > 0: return f"{diff.seconds // 3600} {t('hours')} {t('ago')}" if lang == 'ar' else f"{diff.seconds // 3600} {t('hours')} {t('ago')}"
    if diff.seconds // 60 > 0: return f"{diff.seconds // 60} {t('minutes')} {t('ago')}" if lang == 'ar' else f"{diff.seconds // 60} {t('minutes')} {t('ago')}"
    return t('just_now')

def compress_image(file_storage):
    img = Image.open(file_storage)
    img = img.convert('RGB')
    img.thumbnail((800, 800), Image.Resampling.LANCZOS)
    filename = f"{uuid.uuid4().hex}.webp"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    img.save(filepath, 'WEBP', quality=75, optimize=True)
    return filename

@app.context_processor
def inject_globals():
    return dict(t=t, time_ago=time_ago, current_user=current_user, 
                categories=CATEGORIES_AR if session.get('lang') == 'ar' else CATEGORIES_EN,
                neighborhoods=NEIGHBORHOODS_AR if session.get('lang') == 'ar' else NEIGHBORHOODS_EN)

# --- نماذج قاعدة البيانات ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    ads = db.relationship('Ad', backref='owner', lazy=True)
    favorites = db.relationship('Favorite', backref='user', lazy=True)

class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    is_negotiable = db.Column(db.Boolean, default=True)
    category = db.Column(db.String(100), nullable=False)
    condition = db.Column(db.String(50), nullable=False)
    neighborhood = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    image1 = db.Column(db.String(200))
    image2 = db.Column(db.String(200))
    image3 = db.Column(db.String(200))
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # حقول البيع والعمولة
    is_sold = db.Column(db.Boolean, default=False)
    sale_price = db.Column(db.Float, nullable=True)
    commission_amount = db.Column(db.Float, nullable=True)
    commission_status = db.Column(db.String(20), default='pending') # pending, paid

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- المسارات (Routes) ---
@app.route('/lang/<lang>')
def set_lang(lang):
    session['lang'] = lang if lang in ['ar', 'en'] else 'ar'
    return redirect(request.referrer or url_for('index'))

@app.route('/')
def index():
    ads = Ad.query.order_by(Ad.created_at.desc()).all()
    return render_template('index.html', ads=ads)

@app.route('/search')
def search():
    query = request.args.get('q', '')
    cat = request.args.get('category', '')
    ads = Ad.query.filter(Ad.is_sold == False)
    if query:
        ads = ads.filter(Ad.title.contains(query) | Ad.description.contains(query))
    if cat:
        ads = ads.filter(Ad.category == cat)
    return render_template('search.html', ads=ads.order_by(Ad.created_at.desc()).all(), search_query=query)

@app.route('/post', methods=['GET', 'POST'])
@login_required
def post_ad():
    if request.method == 'POST':
        images = request.files.getlist('images')
        img_names = [None, None, None]
        for i, img in enumerate(images[:3]):
            if img and img.filename:
                img_names[i] = compress_image(img)
        
        ad = Ad(
            title=request.form['title'],
            description=request.form['description'],
            price=float(request.form['price']),
            is_negotiable='is_negotiable' in request.form,
            category=request.form['category'],
            condition=request.form['condition'],
            neighborhood=request.form['neighborhood'],
            phone=request.form['phone'],
            image1=img_names[0], image2=img_names[1], image3=img_names[2],
            user_id=current_user.id
        )
        db.session.add(ad)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('post_ad.html')

@app.route('/ad/<int:ad_id>')
def ad_detail(ad_id):
    ad = Ad.query.get_or_404(ad_id)
    ad.views += 1
    db.session.commit()
    is_fav = False
    if current_user.is_authenticated:
        is_fav = Favorite.query.filter_by(user_id=current_user.id, ad_id=ad.id).first() is not None
    
    wa_msg = f"مرحباً، أنا مهتم بإعلانك: {ad.title} على منصة روشنـا. الرابط: {request.url}"
    wa_link = f"https://wa.me/966{ad.phone.lstrip('0')}?text={wa_msg}"
    
    return render_template('ad_detail.html', ad=ad, is_fav=is_fav, wa_link=wa_link, iban=ADMIN_IBAN, bank=BANK_NAME, beneficiary=BENEFICIARY_NAME)

@app.route('/my_ads')
@login_required
def my_ads():
    ads = Ad.query.filter_by(user_id=current_user.id).order_by(Ad.created_at.desc()).all()
    return render_template('my_ads.html', ads=ads, iban=ADMIN_IBAN, bank=BANK_NAME, beneficiary=BENEFICIARY_NAME, rate=COMMISSION_RATE)

@app.route('/favorites')
@login_required
def favorites():
    favs = Favorite.query.filter_by(user_id=current_user.id).all()
    ads = [Ad.query.get(f.ad_id) for f in favs if Ad.query.get(f.ad_id)]
    return render_template('favorites.html', ads=ads)

@app.route('/toggle_fav/<int:ad_id>')
@login_required
def toggle_fav(ad_id):
    fav = Favorite.query.filter_by(user_id=current_user.id, ad_id=ad_id).first()
    if fav:
        db.session.delete(fav)
    else:
        db.session.add(Favorite(user_id=current_user.id, ad_id=ad_id))
    db.session.commit()
    return redirect(request.referrer or url_for('index'))

@app.route('/api/mark_sold', methods=['POST'])
@login_required
def mark_sold():
    data = request.json
    ad = Ad.query.get_or_404(data['ad_id'])
    if ad.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    ad.is_sold = True
    ad.sale_price = float(data['sale_price'])
    ad.commission_amount = round(ad.sale_price * COMMISSION_RATE, 2)
    ad.commission_status = 'pending'
    db.session.commit()
    return jsonify({'success': True, 'commission': ad.commission_amount})

@app.route('/api/update_commission_status', methods=['POST'])
@login_required
def update_commission_status():
    data = request.json
    ad = Ad.query.get_or_404(data['ad_id'])
    if ad.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    ad.commission_status = data['status']
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/delete_ad/<int:ad_id>', methods=['POST'])
@login_required
def delete_ad(ad_id):
    ad = Ad.query.get_or_404(ad_id)
    if ad.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    for img in [ad.image1, ad.image2, ad.image3]:
        if img:
            try: os.remove(os.path.join(app.config['UPLOAD_FOLDER'], img))
            except OSError: pass
            
    db.session.delete(ad)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        flash('غير مصرح لك بالدخول هنا', 'error')
        return redirect(url_for('index'))
    
    total_ads = Ad.query.count()
    sold_ads = Ad.query.filter_by(is_sold=True).count()
    total_commission = db.session.query(db.func.sum(Ad.commission_amount)).filter_by(commission_status='paid').scalar() or 0
    
    all_ads = Ad.query.order_by(Ad.created_at.desc()).all()
    return render_template('admin.html', total_ads=total_ads, sold_ads=sold_ads, total_commission=total_commission, ads=all_ads)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(phone=request.form['phone']).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            login_user(user)
            return redirect(url_for('index'))
        flash('بيانات الدخول غير صحيحة', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(phone=request.form['phone']).first():
            flash('رقم الجوال مسجل مسبقاً', 'error')
            return redirect(url_for('register'))
        
        user = User(
            name=request.form['name'],
            phone=request.form['phone'],
            password_hash=generate_password_hash(request.form['password']),
            is_admin=(request.form['phone'] == '0500000000') # Admin backdoor for seed
        )
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- تهيئة قاعدة البيانات والبيانات التجريبية ---
def seed_data():
    if not User.query.first():
        admin = User(name='مدير النظام', phone='0500000000', password_hash=generate_password_hash('admin123'), is_admin=True)
        user1 = User(name='أحمد العمري', phone='0551234567', password_hash=generate_password_hash('123456'))
        db.session.add_all([admin, user1])
        db.session.commit()
        
        ad1 = Ad(title='تمور صفري بيشة درجة أولى', description='تمور صفري فاخرة، حصاد هذا العام، التغليف ممتاز.', price=150.0, category='مستلزمات زراعية وتمور' if session.get('lang')=='ar' else 'Agricultural & Dates', condition='جديد', neighborhood='وسط البلد', phone='0551234567', user_id=user1.id, image1='demo1.webp')
        ad2 = Ad(title='تويوتا كامري 2020', description='سيارة بحالة ممتازة، ماشية 80 ألف كم، صيانة منتظمة.', price=65000.0, category='سيارات ومركبات' if session.get('lang')=='ar' else 'Vehicles', condition='مستعمل - ممتاز', neighborhood='المطار', phone='0551234567', user_id=user1.id, image1='demo2.webp')
        db.session.add_all([ad1, ad2])
        db.session.commit()

with app.app_context():
    db.create_all()
    seed_data()

if __name__ == '__main__':
    app.run(debug=True)