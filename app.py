import os, uuid, json
from datetime import datetime
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, session, jsonify, send_from_directory)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (LoginManager, UserMixin, login_user,
                         login_required, logout_user, current_user)
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image

# ============ الإعدادات ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config['SECRET_KEY'] = 'rawshana_bisha_2026_secure'
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(BASE_DIR, "rawshana_bisha.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ============ قاموس الترجمة ============
T = {
    'ar': {
        'app_name': 'روشنا', 'home': 'الرئيسية', 'search': 'بحث', 'add_ad': 'إضافة إعلان',
        'my_ads': 'إعلاناتي', 'messages': 'الرسائل', 'favorites': 'المفضلة', 'profile': 'حسابي',
        'login': 'دخول', 'register': 'تسجيل', 'logout': 'خروج', 'title': 'العنوان',
        'price': 'السعر', 'negotiable': 'قابل للسوم', 'category': 'الفئة', 'subcategory': 'التخصص',
        'condition': 'الحالة', 'new': 'جديد', 'used_exc': 'مستعمل-ممتاز', 'used': 'مستعمل',
        'city': 'المدينة', 'neighborhood': 'الحي', 'description': 'الوصف', 'phone': 'الجوال',
        'hide_phone': 'إخفاء رقم الجوال (يتم التواصل عبر رسائل التطبيق)',
        'submit': 'نشر', 'views': 'مشاهدة', 'call': 'اتصال', 'whatsapp': 'واتساب',
        'message': 'مراسلة', 'report': 'إبلاغ', 'mark_sold': 'تم البيع',
        'commission_due': 'العمولة المستحقة (1%)', 'iban': 'الآيبان', 'copy_iban': 'نسخ',
        'upload_receipt': 'رفع إيصال التحويل', 'pending': 'بانتظار', 'reviewed': 'قيد المراجعة',
        'paid': 'مدفوع', 'admin': 'الإدارة', 'overview': 'نظرة عامة', 'users': 'المستخدمون',
        'ads': 'الإعلانات', 'commissions': 'العمولات', 'categories': 'التصنيفات', 'settings': 'الإعدادات',
        'total_users': 'المستخدمون', 'active_ads': 'إعلانات نشطة', 'sold_ads': 'مباعة',
        'total_sales': 'إجمالي المبيعات', 'pending_commissions': 'عمولات مستحقة', 'paid_commissions': 'عمولات محصّلة',
        'delete': 'حذف', 'ban': 'حظر', 'unban': 'إلغاء حظر', 'edit': 'تعديل',
        'save': 'حفظ', 'cancel': 'إلغاء', 'confirm': 'تأكيد', 'reject': 'رفض',
        'no_ads': 'لا توجد إعلانات', 'sar': 'ر.س', 'just_now': 'الآن', 'ago': 'منذ',
        'min': 'د', 'hr': 'س', 'day': 'ي', 'full_name': 'الالسم الكامل', 'password': 'كلمة المرور',
        'agree_commission': 'أقر وأتعهد بأن عمولة التطبيق (1%) أمانة في ذمتي عند بيع أي سلعة، وألتزم بتحويلها ورفع الإيصال فور إتمام البيع.',
        'agree_terms': 'وافقت على الشروط والأحكام وسياسة الخصوصية',
        'read_terms': 'اقرأ الشروط والأحكام', 'required_fields': 'يجب الموافقة على الإقرار والشروط لإتمام التسجيل',
        'phone_taken': 'رقم الجوال مسجل مسبقاً', 'wrong_login': 'بيانات غير صحيحة',
        'unauthorized': 'غير مصرح', 'msg_sent': 'تم إرسال الرسالة', 'new_msg': 'رسالة جديدة',
        'sound_on': 'صوت', 'sound_off': 'صامت', 'dark': 'ليلي', 'light': 'نهاري',
        'lang': 'العربية / EN', 'all_cities': 'بيشة', 'send': 'إرسال', 'inbox': 'الوارد',
        'no_messages': 'لا توجد رسائل', 'type_msg': 'اكتب رسالة...', 'back': 'رجوع',
        'sale_value': 'قيمة البيع الفعلية', 'enter_sale_value': 'أدخل قيمة البيع لحساب العمولة',
        'receipt_uploaded': 'تم رفع الإيصال بانتظار مراجعة الإدارة', 'admin_confirm_pay': 'تأكيد استلام العمولة',
        'activity_log': 'سجل النشاط', 'add_category': 'إضافة فئة', 'add_subcategory': 'إضافة تخصص',
        'bank_name': 'اسم البنك', 'beneficiary': 'اسم المستفيد', 'commission_rate': 'نسبة العمولة %',
        'terms_text': 'نص الشروط والأحكام', 'saved': 'تم الحفظ',
    },
    'en': {
        'app_name': 'Rawshana', 'home': 'Home', 'search': 'Search', 'add_ad': 'Post Ad',
        'my_ads': 'My Ads', 'messages': 'Messages', 'favorites': 'Favorites', 'profile': 'Profile',
        'login': 'Login', 'register': 'Register', 'logout': 'Logout', 'title': 'Title',
        'price': 'Price', 'negotiable': 'Negotiable', 'category': 'Category', 'subcategory': 'Subcategory',
        'condition': 'Condition', 'new': 'New', 'used_exc': 'Used-Excellent', 'used': 'Used',
        'city': 'City', 'neighborhood': 'Neighborhood', 'description': 'Description', 'phone': 'Phone',
        'hide_phone': 'Hide phone number (contact via in-app messages)',
        'submit': 'Post', 'views': 'views', 'call': 'Call', 'whatsapp': 'WhatsApp',
        'message': 'Message', 'report': 'Report', 'mark_sold': 'Mark Sold',
        'commission_due': 'Commission Due (1%)', 'iban': 'IBAN', 'copy_iban': 'Copy',
        'upload_receipt': 'Upload Receipt', 'pending': 'Pending', 'reviewed': 'Under Review',
        'paid': 'Paid', 'admin': 'Admin', 'overview': 'Overview', 'users': 'Users',
        'ads': 'Ads', 'commissions': 'Commissions', 'categories': 'Categories', 'settings': 'Settings',
        'total_users': 'Users', 'active_ads': 'Active Ads', 'sold_ads': 'Sold',
        'total_sales': 'Total Sales', 'pending_commissions': 'Pending', 'paid_commissions': 'Collected',
        'delete': 'Delete', 'ban': 'Ban', 'unban': 'Unban', 'edit': 'Edit',
        'save': 'Save', 'cancel': 'Cancel', 'confirm': 'Confirm', 'reject': 'Reject',
        'no_ads': 'No ads', 'sar': 'SAR', 'just_now': 'now', 'ago': 'ago',
        'min': 'm', 'hr': 'h', 'day': 'd', 'full_name': 'Full Name', 'password': 'Password',
        'agree_commission': 'I acknowledge that the 1% app commission is a trust debt upon me when any item is sold, and I commit to transfer it and upload receipt immediately.',
        'agree_terms': 'I agree to Terms & Conditions and Privacy Policy',
        'read_terms': 'Read Terms', 'required_fields': 'You must agree to both acknowledgments to register',
        'phone_taken': 'Phone already registered', 'wrong_login': 'Invalid credentials',
        'unauthorized': 'Unauthorized', 'msg_sent': 'Message sent', 'new_msg': 'New message',
        'sound_on': 'Sound', 'sound_off': 'Mute', 'dark': 'Dark', 'light': 'Light',
        'lang': 'EN / العربية', 'all_cities': 'Bisha', 'send': 'Send', 'inbox': 'Inbox',
        'no_messages': 'No messages', 'type_msg': 'Type a message...', 'back': 'Back',
        'sale_value': 'Final Sale Value', 'enter_sale_value': 'Enter sale value to calculate commission',
        'receipt_uploaded': 'Receipt uploaded, awaiting admin review', 'admin_confirm_pay': 'Confirm payment received',
        'activity_log': 'Activity Log', 'add_category': 'Add Category', 'add_subcategory': 'Add Subcategory',
        'bank_name': 'Bank Name', 'beneficiary': 'Beneficiary', 'commission_rate': 'Commission Rate %',
        'terms_text': 'Terms Text', 'saved': 'Saved',
    }
}

def t(key):
    return T.get(session.get('lang', 'ar'), T['ar']).get(key, key)

# ============ دوال مساعدة ============
def time_ago(dt):
    if not dt: return ''
    diff = datetime.utcnow() - dt
    lang = session.get('lang', 'ar')
    if diff.days > 0: return f"{diff.days}{t('day')} {t('ago')}"
    if diff.seconds // 3600 > 0: return f"{diff.seconds//3600}{t('hr')} {t('ago')}"
    if diff.seconds // 60 > 0: return f"{diff.seconds//60}{t('min')} {t('ago')}"
    return t('just_now')

def compress_image(file_storage):
    img = Image.open(file_storage).convert('RGB')
    img.thumbnail((800, 800), Image.Resampling.LANCZOS)
    fn = f"{uuid.uuid4().hex}.webp"
    img.save(os.path.join(app.config['UPLOAD_FOLDER'], fn), 'WEBP', quality=75, optimize=True)
    return fn

def get_setting(key, default=''):
    s = Settings.query.filter_by(key=key).first()
    return s.value if s else default

def set_setting(key, value):
    s = Settings.query.filter_by(key=key).first()
    if s: s.value = value
    else: db.session.add(Settings(key=key, value=value))

def log_activity(action, details=''):
    db.session.add(ActivityLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        action=action, details=details, created_at=datetime.utcnow()
    ))

@app.context_processor
def inject_globals():
    lang = session.get('lang', 'ar')
    return dict(
        t=t, time_ago=time_ago, current_user=current_user,
        lang=lang, dir='rtl' if lang == 'ar' else 'ltr',
        categories=Category.query.order_by(Category.order_ar if lang=='ar' else Category.order_en).all(),
        neighborhoods=NEIGHBORHOODS[lang],
        cities=CITIES[lang],
        unread_count=Message.query.filter_by(receiver_id=current_user.id, is_read=False).count() if current_user.is_authenticated else 0,
        sound_enabled=session.get('sound', True),
        bank_name=get_setting('bank_name', 'بنك الراجحي' if lang=='ar' else 'Al Rajhi Bank'),
        beneficiary=get_setting('beneficiary', 'منصة روشنـا' if lang=='ar' else 'Rawshana Platform'),
        iban=get_setting('iban', 'SA00 0000 0000 0000 0000 0000'),
        commission_rate=float(get_setting('commission_rate', '1')) / 100,
    )

# ============ النماذج ============
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_banned = db.Column(db.Boolean, default=False)
    agreed_to_commission = db.Column(db.Boolean, default=False)
    agreed_to_terms = db.Column(db.Boolean, default=False)
    phone_hidden_default = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    ads = db.relationship('Ad', backref='owner', lazy=True)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    name_ar = db.Column(db.String(100), nullable=False)
    name_en = db.Column(db.String(100), nullable=False)
    order_ar = db.Column(db.Integer, default=0)
    order_en = db.Column(db.Integer, default=0)
    subs = db.relationship('Subcategory', backref='category', lazy=True)

class Subcategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    key = db.Column(db.String(50), nullable=False)
    name_ar = db.Column(db.String(100), nullable=False)
    name_en = db.Column(db.String(100), nullable=False)

class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    is_negotiable = db.Column(db.Boolean, default=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    subcategory_id = db.Column(db.Integer, db.ForeignKey('subcategory.id'))
    condition = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50), default='بيشة')
    neighborhood = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    phone_hidden = db.Column(db.Boolean, default=True)
    image1 = db.Column(db.String(200))
    image2 = db.Column(db.String(200))
    image3 = db.Column(db.String(200))
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_sold = db.Column(db.Boolean, default=False)
    sale_price = db.Column(db.Float)
    commission_amount = db.Column(db.Float)
    commission_status = db.Column(db.String(20), default='pending')
    category = db.relationship('Category')
    subcategory = db.relationship('Subcategory')

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'))
    content = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sender = db.relationship('User', foreign_keys=[sender_id])
    receiver = db.relationship('User', foreign_keys=[receiver_id])
    ad = db.relationship('Ad')

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'), nullable=False)

class Settings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=False)

class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User')

@login_manager.user_loader
def load_user(uid): return User.query.get(int(uid))

NEIGHBORHOODS = {
    'ar': ['وسط البلد', 'المطار', 'الخالدية', 'النزهة', 'الحزام', 'نمران', 'تبالة', 'النقيع', 'صمخ', 'الحازمي', 'الثنية'],
    'en': ['Downtown', 'Airport', 'Al Khalidiyah', 'Al Nuzha', 'Al Hizam', 'Namran', 'Tabalah', 'Al Naqie', 'Samkh', 'Al Hazmi', 'Al Thanyah']
}
CITIES = {'ar': ['بيشة'], 'en': ['Bisha']}

# ============ المسارات العامة ============
@app.route('/lang/<lang>')
def set_lang(lang):
    session['lang'] = lang if lang in ['ar','en'] else 'ar'
    return redirect(request.referrer or url_for('index'))

@app.route('/toggle_sound')
def toggle_sound():
    session['sound'] = not session.get('sound', True)
    return jsonify({'sound': session['sound']})

@app.route('/')
def index():
    ads = Ad.query.filter_by(is_sold=False).order_by(Ad.created_at.desc()).limit(50).all()
    return render_template('index.html', ads=ads)

@app.route('/search')
def search():
    q = request.args.get('q','')
    cat = request.args.get('category','')
    sub = request.args.get('subcategory','')
    hood = request.args.get('neighborhood','')
    ads = Ad.query.filter_by(is_sold=False)
    if q: ads = ads.filter(Ad.title.contains(q) | Ad.description.contains(q))
    if cat: ads = ads.filter(Ad.category_id == cat)
    if sub: ads = ads.filter(Ad.subcategory_id == sub)
    if hood: ads = ads.filter(Ad.neighborhood == hood)
    subs = Subcategory.query.filter_by(category_id=cat).all() if cat else []
    return render_template('search.html', ads=ads.order_by(Ad.created_at.desc()).all(),
                           q=q, sel_cat=cat, sel_sub=sub, sel_hood=hood, subs=subs)

@app.route('/post', methods=['GET','POST'])
@login_required
def post_ad():
    if current_user.is_banned:
        flash(t('unauthorized'), 'error'); return redirect(url_for('index'))
    if request.method == 'POST':
        imgs = request.files.getlist('images')
        names = [None, None, None]
        for i, img in enumerate(imgs[:3]):
            if img and img.filename: names[i] = compress_image(img)
        ad = Ad(
            title=request.form['title'], description=request.form['description'],
            price=float(request.form['price']),
            is_negotiable='is_negotiable' in request.form,
            category_id=int(request.form['category_id']),
            subcategory_id=int(request.form['subcategory_id']) if request.form.get('subcategory_id') else None,
            condition=request.form['condition'], city=request.form.get('city','بيشة'),
            neighborhood=request.form['neighborhood'], phone=request.form['phone'],
            phone_hidden='phone_hidden' in request.form,
            image1=names[0], image2=names[1], image3=names[2],
            user_id=current_user.id
        )
        db.session.add(ad); db.session.commit()
        log_activity('create_ad', ad.title)
        return redirect(url_for('ad_detail', ad_id=ad.id))
    cats = Category.query.order_by(Category.order_ar).all()
    return render_template('post_ad.html', categories=cats)

@app.route('/api/subs/<int:cat_id>')
def get_subs(cat_id):
    subs = Subcategory.query.filter_by(category_id=cat_id).all()
    lang = session.get('lang','ar')
    return jsonify([{'id':s.id, 'name': s.name_ar if lang=='ar' else s.name_en} for s in subs])

@app.route('/ad/<int:ad_id>')
def ad_detail(ad_id):
    ad = Ad.query.get_or_404(ad_id)
    ad.views += 1; db.session.commit()
    is_fav = current_user.is_authenticated and Favorite.query.filter_by(user_id=current_user.id, ad_id=ad.id).first()
    return render_template('ad_detail.html', ad=ad, is_fav=is_fav)

@app.route('/toggle_fav/<int:ad_id>')
@login_required
def toggle_fav(ad_id):
    f = Favorite.query.filter_by(user_id=current_user.id, ad_id=ad_id).first()
    if f: db.session.delete(f)
    else: db.session.add(Favorite(user_id=current_user.id, ad_id=ad_id))
    db.session.commit()
    return redirect(request.referrer or url_for('index'))

@app.route('/my_ads')
@login_required
def my_ads():
    ads = Ad.query.filter_by(user_id=current_user.id).order_by(Ad.created_at.desc()).all()
    return render_template('my_ads.html', ads=ads)

@app.route('/favorites')
@login_required
def favorites():
    favs = Favorite.query.filter_by(user_id=current_user.id).all()
    ads = [Ad.query.get(f.ad_id) for f in favs if Ad.query.get(f.ad_id)]
    return render_template('favorites.html', ads=ads)

# ============ المراسلة ============
@app.route('/messages')
@login_required
def messages():
    # جلب قائمة المحادثات (مستخدمين تواصل معهم)
    sent = db.session.query(Message.receiver_id).filter_by(sender_id=current_user.id).distinct()
    received = db.session.query(Message.sender_id).filter_by(receiver_id=current_user.id).distinct()
    user_ids = set([r[0] for r in sent] + [r[0] for r in received])
    convos = []
    for uid in user_ids:
        u = User.query.get(uid)
        last = Message.query.filter(
            ((Message.sender_id==current_user.id) & (Message.receiver_id==uid)) |
            ((Message.sender_id==uid) & (Message.receiver_id==current_user.id))
        ).order_by(Message.created_at.desc()).first()
        unread = Message.query.filter_by(sender_id=uid, receiver_id=current_user.id, is_read=False).count()
        convos.append({'user': u, 'last': last, 'unread': unread})
    convos.sort(key=lambda x: x['last'].created_at if x['last'] else datetime.min, reverse=True)
    return render_template('messages.html', convos=convos)

@app.route('/messages/<int:user_id>')
@login_required
def conversation(user_id):
    other = User.query.get_or_404(user_id)
    msgs = Message.query.filter(
        ((Message.sender_id==current_user.id) & (Message.receiver_id==user_id)) |
        ((Message.sender_id==user_id) & (Message.receiver_id==current_user.id))
    ).order_by(Message.created_at.asc()).all()
    # تعليم كمقروء
    Message.query.filter_by(sender_id=user_id, receiver_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return render_template('conversation.html', other=other, msgs=msgs)

@app.route('/api/send_message', methods=['POST'])
@login_required
def send_message():
    data = request.json
    receiver_id = int(data['receiver_id'])
    content = data.get('content','').strip()
    ad_id = data.get('ad_id')
    if not content: return jsonify({'error': 'empty'}), 400
    msg = Message(sender_id=current_user.id, receiver_id=receiver_id,
                  content=content, ad_id=ad_id if ad_id else None)
    db.session.add(msg); db.session.commit()
    log_activity('send_message', f"to user {receiver_id}")
    return jsonify({'success': True, 'id': msg.id, 'time': time_ago(msg.created_at)})

@app.route('/api/unread_count')
@login_required
def unread_count():
    c = Message.query.filter_by(receiver_id=current_user.id, is_read=False).count()
    return jsonify({'count': c})

@app.route('/api/check_new/<int:other_id>')
@login_required
def check_new(other_id):
    msgs = Message.query.filter_by(sender_id=other_id, receiver_id=current_user.id, is_read=False).all()
    Message.query.filter_by(sender_id=other_id, receiver_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    lang = session.get('lang','ar')
    return jsonify([{
        'id': m.id, 'content': m.content, 'time': time_ago(m.created_at),
        'sender': m.sender.name
    } for m in msgs])

# ============ البيع والعمولة ============
@app.route('/api/mark_sold', methods=['POST'])
@login_required
def mark_sold():
    data = request.json
    ad = Ad.query.get_or_404(data['ad_id'])
    if ad.user_id != current_user.id: return jsonify({'error': t('unauthorized')}), 403
    rate = float(get_setting('commission_rate','1'))/100
    ad.is_sold = True
    ad.sale_price = float(data['sale_price'])
    ad.commission_amount = round(ad.sale_price * rate, 2)
    ad.commission_status = 'pending'
    db.session.commit()
    log_activity('mark_sold', f"ad {ad.id} sale {ad.sale_price}")
    return jsonify({'success': True, 'commission': ad.commission_amount, 'rate': rate*100})

@app.route('/api/upload_receipt', methods=['POST'])
@login_required
def upload_receipt():
    ad = Ad.query.get_or_404(request.json['ad_id'])
    if ad.user_id != current_user.id: return jsonify({'error': t('unauthorized')}), 403
    img = request.files.get('receipt')
    if img and img.filename:
        ad.receipt_image = compress_image(img)
    ad.commission_status = 'reviewed'
    db.session.commit()
    log_activity('upload_receipt', f"ad {ad.id}")
    return jsonify({'success': True})

@app.route('/api/delete_ad/<int:ad_id>', methods=['POST'])
@login_required
def delete_ad(ad_id):
    ad = Ad.query.get_or_404(ad_id)
    if ad.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': t('unauthorized')}), 403
    for img in [ad.image1, ad.image2, ad.image3, getattr(ad,'receipt_image',None)]:
        if img:
            try: os.remove(os.path.join(app.config['UPLOAD_FOLDER'], img))
            except: pass
    db.session.delete(ad); db.session.commit()
    log_activity('delete_ad', ad.title)
    return jsonify({'success': True})

# ============ المصادقة ============
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = User.query.filter_by(phone=request.form['phone']).first()
        if u and check_password_hash(u.password_hash, request.form['password']):
            if u.is_banned:
                flash(t('unauthorized'), 'error'); return redirect(url_for('login'))
            login_user(u); return redirect(url_for('index'))
        flash(t('wrong_login'), 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(phone=request.form['phone']).first():
            flash(t('phone_taken'), 'error'); return redirect(url_for('register'))
        if not ('agree_commission' in request.form and 'agree_terms' in request.form):
            flash(t('required_fields'), 'error'); return redirect(url_for('register'))
        u = User(
            name=request.form['name'], phone=request.form['phone'],
            password_hash=generate_password_hash(request.form['password']),
            agreed_to_commission=True, agreed_to_terms=True,
            is_admin=(request.form['phone']=='0500000000')
        )
        db.session.add(u); db.session.commit()
        login_user(u); log_activity('register', u.name)
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user(); return redirect(url_for('index'))

@app.route('/terms')
def terms():
    lang = session.get('lang','ar')
    return render_template('terms.html', content=get_setting(f'terms_{lang}', TERMS_DEFAULT[lang]))

# ============ لوحة الإدارة ============
@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin: return redirect(url_for('index'))
    tab = request.args.get('tab','overview')
    stats = {
        'total_users': User.query.count(),
        'active_ads': Ad.query.filter_by(is_sold=False).count(),
        'sold_ads': Ad.query.filter_by(is_sold=True).count(),
        'total_sales': db.session.query(db.func.sum(Ad.sale_price)).filter_by(is_sold=True).scalar() or 0,
        'pending_comm': db.session.query(db.func.sum(Ad.commission_amount)).filter(Ad.commission_status.in_(['pending','reviewed'])).scalar() or 0,
        'paid_comm': db.session.query(db.func.sum(Ad.commission_amount)).filter_by(commission_status='paid').scalar() or 0,
    }
    ctx = {'tab': tab, 'stats': stats,
           'users': User.query.order_by(User.created_at.desc()).all(),
           'ads': Ad.query.order_by(Ad.created_at.desc()).all(),
           'sold_ads': Ad.query.filter_by(is_sold=True).order_by(Ad.created_at.desc()).all(),
           'categories': Category.query.order_by(Category.order_ar).all(),
           'logs': ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(100).all(),
           'settings': {s.key: s.value for s in Settings.query.all()}}
    return render_template('admin.html', **ctx)

@app.route('/admin/action', methods=['POST'])
@login_required
def admin_action():
    if not current_user.is_admin: return jsonify({'error': t('unauthorized')}), 403
    action = request.form.get('action')
    if action == 'ban_user':
        u = User.query.get(request.form['user_id']); u.is_banned = True; log_activity('ban_user', u.name)
    elif action == 'unban_user':
        u = User.query.get(request.form['user_id']); u.is_banned = False; log_activity('unban_user', u.name)
    elif action == 'delete_user':
        u = User.query.get(request.form['user_id']); db.session.delete(u); log_activity('delete_user', u.name)
    elif action == 'confirm_payment':
        a = Ad.query.get(request.form['ad_id']); a.commission_status = 'paid'; log_activity('confirm_payment', f"ad {a.id}")
    elif action == 'reject_payment':
        a = Ad.query.get(request.form['ad_id']); a.commission_status = 'pending'; log_activity('reject_payment', f"ad {a.id}")
    elif action == 'delete_ad':
        a = Ad.query.get(request.form['ad_id']); db.session.delete(a); log_activity('admin_delete_ad', a.title)
    elif action == 'save_settings':
        for k in ['iban','bank_name','beneficiary','commission_rate','terms_ar','terms_en']:
            v = request.form.get(k)
            if v is not None: set_setting(k, v)
        log_activity('update_settings')
    elif action == 'add_category':
        db.session.add(Category(key=request.form['key'], name_ar=request.form['name_ar'],
                                name_en=request.form['name_en'], order_ar=int(request.form.get('order',0))))
    elif action == 'add_subcategory':
        db.session.add(Subcategory(category_id=int(request.form['category_id']),
                                   key=request.form['key'], name_ar=request.form['name_ar'], name_en=request.form['name_en']))
    elif action == 'delete_category':
        c = Category.query.get(request.form['category_id'])
        Subcategory.query.filter_by(category_id=c.id).delete()
        db.session.delete(c)
    db.session.commit()
    flash(t('saved')); return redirect(url_for('admin', tab=request.form.get('tab','overview')))

# ============ ملفات ثابتة ============
@app.route('/static/uploads/<path:fn>')
def uploaded(fn):
    return send_from_directory(app.config['UPLOAD_FOLDER'], fn)

# ============ Seed ============
TERMS_DEFAULT = {
    'ar': """<h2>الشروط والأحكام - منصة روشنـا</h2>
<p><strong>آخر تحديث:</strong> ديسمبر 2026</p>
<h3>1. نطاق الخدمة</h3>
<p>يوفّر تطبيق «روشنا» مساحة إلكترونية لعرض السلع والتواصل بين البائع والمشتري في محافظة بيشة والمناطق المجاورة، ولا يُعد طرفًا أصيلًا في عقد البيع ما لم يُنص على خلاف ذلك صراحة. المسؤولية الكاملة عن صحة ومشروعية السلعة المعروضة تقع على عاتق المعلن.</p>
<h3>2. الالتزام بالأنظمة السعودية</h3>
<p>يلتزم جميع المستخدمون بالأنظمة المعمول بها في المملكة العربية السعودية، بما في ذلك: نظام التجارة الإلكترونية، نظام المعاملات المدنية، نظام مكافحة الجرائم المعلوماتية، نظام حماية البيانات الشخصية (PDPL)، وأحكام الشريعة الإسلامية. يُحظر عرض أو تداول أي سلع أو محتوى مخالف، ويحق للإدارة حذف المخالفات وإيقاف الحسابات المخالفة دون إشعار مسبق.</p>
<h3>3. العمولة والذمة المالية (1%)</h3>
<p>تُعد عمولة التطبيق بنسبة <strong>1%</strong> من قيمة السلعة المبيعة حقًا ماليًا في ذمة البائع عند تحقق البيع فعليًا. يُعد إقرار المستخدم عند التسجيل تعهدًا ملزمًا بالسداد وتقديم إثبات التحويل (إيصال بنكي) عبر النظام خلال 7 أيام من إتمام البيع.</p>
<h3>4. حماية البيانات والخصوصية</h3>
<p>تُعالج بيانات المستخدمين وفق ضوابط نظام حماية البيانات الشخصية. يحق للمستخدم إخفاء رقم جواله، وتُنظم المراسلات الداخلية عبر المنصة لحماية الخصوصية.</p>
<h3>5. المسؤولية وتسوية النزاعات</h3>
<p>تخلي المنصة مسؤوليتها عن أي أضرار ناتجة عن سوء استخدام المستخدمين أو تعاملاتهم المباشرة. يخضع أي نزاع للأنظمة السارية في المملكة العربية السعودية، والاختصاص القضائي للمحاكم المختصة في منطقة عسير.</p>
<h3>6. التعديلات</h3>
<p>تحتفظ المنصة بحق تعديل هذه الشروط، ويُعد استمرار الاستخدام موافقة ضمنية على التعديلات.</p>""",
    'en': """<h2>Terms & Conditions - Rawshana Platform</h2>
<p><strong>Last Updated:</strong> December 2026</p>
<h3>1. Scope of Service</h3>
<p>Rawshana provides an electronic marketplace for listing goods and facilitating communication between buyers and sellers in Bisha Governorate. The platform is not a principal party in sales contracts unless explicitly stated. Full responsibility for listed items rests with the advertiser.</p>
<h3>2. Compliance with Saudi Regulations</h3>
<p>All users must comply with: E-Commerce Law, Civil Transactions Law, Anti-Cyber Crime Law, Personal Data Protection Law (PDPL), and Islamic Sharia. Prohibited items will be removed and violating accounts suspended without notice.</p>
<h3>3. Commission & Financial Obligation (1%)</h3>
<p>A commission of <strong>1%</strong> of the final sale price is a financial obligation upon the seller when a sale is completed. Registration acknowledgment constitutes a binding commitment to pay and submit proof of transfer within 7 days.</p>
<h3>4. Data Protection & Privacy</h3>
<p>User data is processed per Saudi PDPL. Users may hide phone numbers; internal messaging protects privacy.</p>
<h3>5. Liability & Dispute Resolution</h3>
<p>The platform disclaims liability for user misuse. Disputes are subject to Saudi laws, with jurisdiction in Asir Region courts.</p>
<h3>6. Amendments</h3>
<p>The platform reserves the right to amend these terms. Continued use constitutes acceptance.</p>"""
}

def seed_data():
    if not Category.query.first():
        # 14 فئة رئيسية
        cats_data = [
            ('electronics','الإلكترونيات والوسائط','Electronics & Media',1,1),
            ('home','المنزل والحديقة','Home & Garden',2,2),
            ('vehicles','المركبات','Vehicles',3,3),
            ('fashion','الملابس والأحذية','Clothing, Shoes & Accessories',4,4),
            ('baby','مستلزمات الأطفال','Baby & Kids',5,5),
            ('toys','الألعاب والهوايات','Toys, Games & Hobbies',6,6),
            ('sports','الرياضة والأنشطة','Sports & Outdoors',7,7),
            ('collectibles','المقتنيات والفنون','Collectibles & Art',8,8),
            ('pets','مستلزمات الحيوانات','Pet Supplies',9,9),
            ('health','الصحة والجمال','Health & Beauty',10,10),
            ('wedding','الزفاف والمناسبات','Wedding & Events',11,11),
            ('business','معدات الأعمال','Business Equipment',12,12),
            ('tickets','التذاكر','Tickets',13,13),
            ('general','عام / أخرى','General',14,14),
        ]
        for key, ar, en, oa, oe in cats_data:
            db.session.add(Category(key=key, name_ar=ar, name_en=en, order_ar=oa, order_en=oe))
        db.session.commit()
        
        # فئات فرعية للإلكترونيات كمثال (يمكن إضافة الباقي من لوحة الإدارة)
        elec = Category.query.filter_by(key='electronics').first()
        subs_data = [
            ('phones','الهواتف والملحقات','Cell Phones & Accessories'),
            ('computers','الكمبيوتر واللابتوب','Computers & Tablets'),
            ('tv_audio','التلفزيونات والصوتيات','TVs, Audio & Video'),
            ('cameras','الكاميرات والتصوير','Cameras & Photography'),
            ('gaming','ألعاب الفيديو','Video Games & Consoles'),
            ('wearables','الأجهزة القابلة للارتداء','Wearables'),
        ]
        for k, ar, en in subs_data:
            db.session.add(Subcategory(category_id=elec.id, key=k, name_ar=ar, name_en=en))
        
        # فئات فرعية للمركبات
        veh = Category.query.filter_by(key='vehicles').first()
        for k, ar, en in [('cars','السيارات والشاحنات','Cars & Trucks'),
                          ('motorcycles','الدراجات النارية','Motorcycles'),
                          ('parts','قطع الغيار','Auto Parts & Accessories')]:
            db.session.add(Subcategory(category_id=veh.id, key=k, name_ar=ar, name_en=en))
        db.session.commit()
    
    # إعدادات افتراضية
    if not Settings.query.first():
        for k, v in [('iban','SA00 0000 0000 0000 0000 0000'),
                     ('bank_name','بنك الراجحي'), ('beneficiary','منصة روشنـا'),
                     ('commission_rate','1'),
                     ('terms_ar', TERMS_DEFAULT['ar']), ('terms_en', TERMS_DEFAULT['en'])]:
            db.session.add(Settings(key=k, value=v))
        db.session.commit()
    
    # مستخدمون تجريبيون
    if not User.query.first():
        admin = User(name='مدير النظام', phone='0500000000',
                     password_hash=generate_password_hash('admin123'), is_admin=True,
                     agreed_to_commission=True, agreed_to_terms=True)
        u1 = User(name='أحمد العمري', phone='0551234567',
                  password_hash=generate_password_hash('123456'),
                  agreed_to_commission=True, agreed_to_terms=True)
        db.session.add_all([admin, u1]); db.session.commit()
        
        elec = Category.query.filter_by(key='electronics').first()
        phones_sub = Subcategory.query.filter_by(key='phones').first()
        veh = Category.query.filter_by(key='vehicles').first()
        
        ads = [
            Ad(title='آيفون 15 برو ماكس', price=4500, category_id=elec.id,
               subcategory_id=phones_sub.id, condition='جديد', neighborhood='الخالدية',
               phone='0551234567', phone_hidden=True, user_id=u1.id,
               description='جديد بالكرتون، ضمان سنة.'),
            Ad(title='تويوتا كامري 2022', price=75000, category_id=veh.id,
               condition='مستعمل - ممتاز', neighborhood='المطار',
               phone='0551234567', phone_hidden=False, user_id=u1.id,
               description='ماشية 40 ألف كم، فل كامل.'),
        ]
        db.session.add_all(ads); db.session.commit()

with app.app_context():
    db.create_all()
    seed_data()

if __name__ == '__main__':
    app.run(debug=True, port=5001)