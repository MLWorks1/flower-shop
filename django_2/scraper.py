import os
import sys
import django
import requests
from bs4 import BeautifulSoup
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from urllib.parse import urljoin
import time
import re
import hashlib
import datetime
import tempfile
import traceback

# ================================
# 1. تنظیم مسیرها
# ================================
project_path = '/app'
if project_path not in sys.path:
    sys.path.insert(0, project_path)

# ================================
# 2. ستاپ Django
# ================================
print("🌱 تنظیم Django...")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_2.settings")

try:
    django.setup()
    print("✅ Django با موفقیت ستاپ شد")
except Exception as e:
    print(f"❌ خطا در ستاپ Django: {e}")
    sys.exit(1)

# ================================
# 3. import مدل Plant از django_2
# ================================
print("\n📥 در حال import مدل Plant...")
try:
    from django_2.models import Plant
    print("✅ مدل Plant با موفقیت import شد")
    print(f"📊 تعداد گیاهان موجود در دیتابیس: {Plant.objects.count()}")
except ImportError as e:
    print(f"❌ خطا در import مدل Plant: {e}")
    sys.exit(1)

# ================================
# 4. تنظیمات اسکرپر
# ================================
CATEGORY_URL = "https://giyahnet.com/pc/%da%af%db%8c%d8%a7%d9%87%d8%a7%d9%86-%d8%a2%d9%be%d8%a7%d8%b1%d8%aa%d9%85%d8%a7%d9%86%db%8c/"
MAX_PLANTS_TO_SCRAPE = 20  # حداکثر تعداد گیاه برای اسکرپ
REQUEST_DELAY = 2  # تأخیر بین درخواست‌ها (ثانیه)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
}

# ================================
# 5. توابع کمکی
# ================================
def extract_plant_links_from_category(category_url):
    """استخراج لینک‌های گیاهان از صفحه دسته‌بندی"""
    print(f"\n🔍 در حال پیدا کردن لینک گیاهان از: {category_url}")
    
    try:
        response = requests.get(category_url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        plant_links = []
        
        # استراتژی ۱: پیدا کردن لینک‌های محصول در ساختار WooCommerce
        # این سایت احتمالاً از ووکامرس استفاده می‌کند
        product_selectors = [
            'a[href*="/p/"]',  # لینک‌های با الگوی /p/
            '.product a',  # لینک‌های داخل المنت‌های محصول
            '.woocommerce-loop-product__link',  # کلاس مخصوص ووکامرس
            'a.add_to_cart_button',  # دکمه‌های افزودن به سبد
            '.product-title a',  # لینک‌های عنوان محصول
        ]
        
        for selector in product_selectors:
            links = soup.select(selector)
            for link in links:
                href = link.get('href', '')
                if href and '/p/' in href:
                    # تبدیل به URL کامل اگر نسبی است
                    if not href.startswith('http'):
                        href = urljoin(category_url, href)
                    
                    # حذف پارامترهای اضافی
                    href = href.split('?')[0]
                    
                    if href not in plant_links and 'giyahnet.com' in href:
                        plant_links.append(href)
                        print(f"   ✅ لینک پیدا شد: {href.split('/')[-2]}")
            
            if plant_links:
                break
        
        # استراتژی ۲: اگر چیزی پیدا نکردیم، همه لینک‌ها را بررسی می‌کنیم
        if not plant_links:
            print("   ⚠️ با استراتژی اول چیزی پیدا نشد، بررسی همه لینک‌ها...")
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link['href']
                text = link.get_text(strip=True).lower()
                
                # فیلترهای برای شناسایی لینک محصول
                if ('/p/' in href and 
                    not any(word in href for word in ['category', 'tag', 'page']) and
                    ('گیاه' in text or 'خرید' in text or len(text) > 3)):
                    
                    if not href.startswith('http'):
                        href = urljoin(category_url, href)
                    
                    href = href.split('?')[0]
                    
                    if href not in plant_links and 'giyahnet.com' in href:
                        plant_links.append(href)
        
        # حذف تکراری‌ها و محدود کردن تعداد
        unique_links = list(dict.fromkeys(plant_links))
        
        print(f"\n📋 تعداد لینک‌های پیدا شده: {len(unique_links)}")
        
        # نمایش ۵ لینک اول برای بررسی
        if unique_links:
            print("\n📎 نمونه لینک‌های پیدا شده:")
            for i, link in enumerate(unique_links[:5], 1):
                print(f"   {i}. {link}")
        
        return unique_links[:MAX_PLANTS_TO_SCRAPE]
        
    except Exception as e:
        print(f"❌ خطا در پیدا کردن لینک‌ها: {e}")
        return []

def scrape_plant_page(url):
    """اسکرپ اطلاعات یک گیاه از صفحه وب"""
    print(f"\n📥 در حال دریافت: {url[:80]}...")
    
    try:
        time.sleep(REQUEST_DELAY)
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # استخراج نام گیاه
        name = "گیاه بدون نام"
        name_selectors = [
            'h1.product_title',
            'h1.entry-title',
            'h1.title',
            '.product-title',
            'h1',
            '.product_title.entry-title',
        ]
        
        for selector in name_selectors:
            name_tag = soup.select_one(selector)
            if name_tag:
                name = name_tag.get_text(strip=True)
                # پاکسازی نام
                name = re.sub(r'\s+', ' ', name).strip()
                break
        
        # استخراج تصویر
        img_url = None
        img_selectors = [
            '.woocommerce-product-gallery__image img',
            '.product-image img',
            'figure img',
            '.wp-post-image',
            '.entry-content img:first-of-type',
            'img.size-full',
            'img[src*=".jpg"]',
            'img[src*=".jpeg"]',
            'img[src*=".png"]',
            '.product img',
            '.images img',
        ]
        
        for selector in img_selectors:
            img_tag = soup.select_one(selector)
            if img_tag and img_tag.get('src'):
                img_src = img_tag['src']
                if img_src.startswith('http'):
                    img_url = img_src
                else:
                    img_url = urljoin(url, img_src)
                break
        
        # استخراج دسته‌بندی
        category = "گیاه آپارتمانی"
        category_selectors = [
            '.posted_in a',
            '.product-category a',
            '.category a',
            '.breadcrumb a:nth-last-child(2)',
            '.tax-product_cat a',
            '.posted_in',
            '.product_meta a[rel="tag"]',
        ]
        
        for selector in category_selectors:
            cat_tag = soup.select_one(selector)
            if cat_tag:
                category = cat_tag.get_text(strip=True)
                break
        
        # استخراج توضیحات
        description = ""
        desc_selectors = [
            '.woocommerce-product-details__short-description',
            '.product-description',
            '.entry-content',
            '.description',
            '.woocommerce-Tabs-panel--description',
            '.summary p',
            '.product_excerpt',
        ]
        
        for selector in desc_selectors:
            desc_tag = soup.select_one(selector)
            if desc_tag:
                description = desc_tag.get_text(strip=True)
                if len(description) > 500:
                    description = description[:497] + "..."
                break
        
        # استخراج قیمت
        price = 0
        price_selectors = [
            '.price bdi',
            '.price .amount',
            '.woocommerce-Price-amount',
            '.price',
            '.product-price',
            '.summary .price',
            'p.price',
            '.amount',
        ]
        
        for selector in price_selectors:
            price_tag = soup.select_one(selector)
            if price_tag:
                price_text = price_tag.get_text(strip=True)
                # استخراج اعداد از قیمت
                try:
                    # حذف کاما و کاراکترهای غیرعددی
                    numbers = re.findall(r'\d+', price_text.replace(',', ''))
                    if numbers:
                        price = int(''.join(numbers))
                        # اگر قیمت غیرمعقول است (مثلاً 10000000) تقسیم کنیم
                        if price > 5000000:
                            price = price // 10
                        break
                except:
                    pass
        
        # قیمت پیش‌فرض اگر پیدا نشد
        if price == 0:
            price = 150000
        
        # ارتفاع (سعی در استخراج از توضیحات)
        max_height = "30-80 سانتی‌متر"
        height_patterns = [
            r'ارتفاع.*?(\d+[\s\-]*\d*)\s*(سانتی‌متر|cm|CM|سانتی متر)',
            r'قد.*?(\d+[\s\-]*\d*)\s*(سانتی‌متر|cm|CM|سانتی متر)',
            r'(\d+[\s\-]*\d*)\s*(سانتی‌متر|cm|CM|سانتی متر).*?ارتفاع',
        ]
        
        for pattern in height_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                max_height = f"{match.group(1)} سانتی‌متر"
                break
        
        # روش تکثیر (سعی در استخراج از توضیحات)
        reproduction = "قلمه زدن"
        repro_patterns = [
            r'تکثیر.*?(قلمه|بذر|پاجوش|ریشه‌هوایی|پیوند)',
            r'(قلمه|بذر|پاجوش|ریشه‌هوایی|پیوند).*?تکثیر',
        ]
        
        for pattern in repro_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                reproduction = match.group(1)
                break
        
        # تنظیم ارتفاع بر اساس نوع گیاه
        if "کاکتوس" in category or "ساکولنت" in category:
            max_height = "10-30 سانتی‌متر"
            reproduction = "پاجوش یا بذر"
        elif "درختچه" in category or "بزرگ" in name.lower():
            max_height = "100-250 سانتی‌متر"
        
        print(f"✅ اطلاعات دریافت شده: {name}")
        
        return {
            'name': name,
            'img_url': img_url,
            'category': category,
            'description': description,
            'price': price,
            'max_height': max_height,
            'reproduction': reproduction,
            'url': url,
        }
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ خطای HTTP: {e.response.status_code} برای {url}")
        return None
    except Exception as e:
        print(f"❌ خطا در اسکرپ: {e}")
        return None

def download_image(image_url):
    """دانلود تصویر از URL"""
    if not image_url:
        return None
    
    try:
        print(f"   📸 دانلود تصویر...")
        response = requests.get(image_url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        # بررسی نوع محتوا
        content_type = response.headers.get('Content-Type', '')
        if 'image' not in content_type:
            print(f"   ⚠️ فایل تصویری نیست: {content_type}")
            return None
        
        # ایجاد فایل موقت
        img_temp = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        img_temp.write(response.content)
        img_temp.flush()
        
        return img_temp
    except Exception as e:
        print(f"   ❌ خطا در دانلود تصویر: {e}")
        return None

def save_plant_to_db(plant_data):
    """ذخیره گیاه در دیتابیس"""
    try:
        # بررسی تکراری نبودن
        existing = Plant.objects.filter(name=plant_data['name']).first()
        if existing:
            print(f"   ⚠️ گیاه تکراری: {plant_data['name']}")
            return existing
        
        print(f"   💾 ذخیره: {plant_data['name']}")
        
        # ایجاد شیء جدید
        plant = Plant(
            name=plant_data['name'],
            category=plant_data['category'],
            max_height=plant_data['max_height'],
            reproduction=plant_data['reproduction'],
            price=plant_data['price'],
        )
        
        # دانلود و ذخیره تصویر
        if plant_data['img_url']:
            img_temp = download_image(plant_data['img_url'])
            if img_temp:
                try:
                    # ساخت نام فایل منحصربه‌فرد
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    name_hash = hashlib.md5(plant_data['name'].encode()).hexdigest()[:8]
                    filename = f"plant_{name_hash}_{timestamp}.jpg"
                    
                    # ذخیره فایل در مدل
                    plant.img.save(filename, File(img_temp), save=True)
                    
                    # بستن و حذف فایل موقت
                    img_temp.close()
                    os.unlink(img_temp.name)
                    
                    print(f"   ✅ تصویر ذخیره شد")
                except Exception as img_error:
                    print(f"   ⚠️ خطا در ذخیره تصویر: {img_error}")
        
        # ذخیره گیاه
        plant.save()
        print(f"   ✅ ذخیره شد (ID: {plant.id})")
        
        # اضافه کردن توضیحات اگر فیلد وجود دارد
        try:
            if hasattr(plant, 'description'):
                plant.description = plant_data['description']
                plant.save()
        except:
            pass
            
        return plant
        
    except Exception as e:
        print(f"   ❌ خطا در ذخیره: {e}")
        return None

# ================================
# 6. تابع اصلی
# ================================
def main():
    print("=" * 70)
    print("🚀 اسکرپر خودکار گیاهان آپارتمانی")
    print("=" * 70)
    
    # نصب ماژول‌های مورد نیاز
    try:
        import requests
        import bs4
    except ImportError:
        print("📦 در حال نصب ماژول‌های لازم...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "beautifulsoup4", "lxml"])
            print("✅ ماژول‌ها نصب شدند")
        except:
            print("⚠️ خطا در نصب ماژول‌ها")
    
    print(f"\n🎯 صفحه هدف: {CATEGORY_URL}")
    print(f"🎯 حداکثر گیاهان: {MAX_PLANTS_TO_SCRAPE}")
    print(f"⏱️ تأخیر بین درخواست‌ها: {REQUEST_DELAY} ثانیه")
    
    # مرحله ۱: جمع‌آوری لینک‌ها
    print("\n" + "=" * 50)
    print("📥 مرحله ۱: جمع‌آوری لینک گیاهان")
    print("=" * 50)
    
    plant_urls = extract_plant_links_from_category(CATEGORY_URL)
    
    if not plant_urls:
        print("❌ هیچ لینک گیاهی پیدا نشد. عملیات متوقف می‌شود.")
        return
    
    print(f"\n✅ {len(plant_urls)} لینک برای پردازش آماده است")
    
    # مرحله ۲: اسکرپ و ذخیره گیاهان
    print("\n" + "=" * 50)
    print("🌿 مرحله ۲: اسکرپ و ذخیره اطلاعات")
    print("=" * 50)
    
    plants_saved = 0
    plants_failed = 0
    
    for i, url in enumerate(plant_urls, 1):
        print(f"\n🔹 گیاه {i} از {len(plant_urls)}")
        print(f"   📎 {url[:80]}...")
        
        # اسکرپ اطلاعات
        plant_data = scrape_plant_page(url)
        
        if not plant_data:
            plants_failed += 1
            print(f"   ❌ خطا در دریافت اطلاعات")
            continue
        
        # نمایش اطلاعات مختصر
        print(f"   📝 نام: {plant_data['name']}")
        print(f"   💰 قیمت: {plant_data['price']:,} تومان")
        
        # ذخیره در دیتابیس
        saved_plant = save_plant_to_db(plant_data)
        if saved_plant:
            plants_saved += 1
        else:
            plants_failed += 1
        
        # نمایش پیشرفت
        progress = (i / len(plant_urls)) * 100
        print(f"   📊 پیشرفت: {progress:.1f}%")
    
    # مرحله ۳: نمایش نتایج
    print("\n" + "=" * 70)
    print("📊 نتایج نهایی")
    print("=" * 70)
    
    print(f"\n✅ گیاهان ذخیره شده: {plants_saved}")
    print(f"❌ گیاهان ناموفق: {plants_failed}")
    print(f"📈 مجموع پردازش شده: {len(plant_urls)}")
    
    # نمایش گیاهان اضافه شده
    if plants_saved > 0:
        print(f"\n📋 آخرین گیاهان اضافه شده:")
        recent_plants = Plant.objects.order_by('-id')[:min(plants_saved, 5)]
        for plant in recent_plants:
            price_display = f"{plant.price:,} تومان" if plant.price else "قیمت نامشخص"
            print(f"   🌱 {plant.name} - {price_display}")
    
    print(f"\n🏁 عملیات به پایان رسید!")

# ================================
# 7. اجرای اسکرپر
# ================================
if __name__ == "__main__":
    os.chdir('/app/django_2')
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️ عملیات توسط کاربر متوقف شد")
    except Exception as e:
        print(f"\n❌ خطای غیرمنتظره: {e}")
        traceback.print_exc()