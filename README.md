# ABDO — متجر برنتات مؤطرة · Framed Print Store

متجر كامل (Full Stack) بيع بوسترات مؤطرة وطقمات وتيشيرتات، مبني بـ Django وSQLite، بواجهة دارك وتايبوغرافي كبير وأخضر ليمون.
A complete Django store for framed prints, poster sets and shirts: dark interface, big type, lime accent.

![Home](screenshots/01-home.jpg)

---

## العربية

### إيه اللي في المتجر؟

- **الواجهة:** صفحة رئيسية بهيرو تايبوغرافي كبير، بلاطات أقسام كبيرة بصور حقيقية، جريد منتجات، وشريط «Free delivery on orders over EGP 500».
- **التصفح:** كل المنتجات، فلترة بالقسم، بحث، وترتيب بالسعر أو الأحدث.
- **صفحة المنتج:** صورة كبيرة، السعر، المقاس، الإصدار، الكمية، «Add to bag»، تفاصيل الورق والإطار، ومنتجات مقترحة من نفس القسم.
- **السلة:** إضافة، تعديل كمية، حذف، وحساب الشحن تلقائيًا (٦٠ جنيه، ومجاني فوق ٥٠٠ جنيه).
- **الأوردر:** صفحة Checkout ببيانات الاسم والموبايل والعنوان، الدفع عند الاستلام فقط، وصفحة تأكيد برقم أوردر، وصفحة «تتبع الأوردر» برقم الأوردر والموبايل.
- **الأدمن:** لوحة Django كاملة لإدارة المنتجات (بصور مصغّرة وتعديل سريع للسعر والمخزون)، الأقسام، السلات، والأوردرات مع تغيير الحالة (Pending / Confirmed / Shipped / Delivered / Cancelled).
- **بيانات جاهزة:** أمر واحد يملأ ٨ أقسام و٤٢ منتج بصور حقيقية محمّلة جوّه المشروع.
- **موبايل:** تصميم متوافق مع الموبايل بالكامل (منيو، جريد عمودين، أزرار كبيرة).

### الصور

| | |
|---|---|
| ![Shop](screenshots/02-shop.jpg) | ![Product](screenshots/04-product.jpg) |
| صفحة كل المنتجات | صفحة المنتج |
| ![Cart](screenshots/05-cart.jpg) | ![Checkout](screenshots/06-checkout.jpg) |
| السلة | إتمام الأوردر |
| ![Order](screenshots/07-order.jpg) | ![Admin](screenshots/10-admin-products.jpg) |
| تأكيد الأوردر | لوحة الأدمن |

باقي الصور في مجلد `screenshots/`: صفحة Legends، سلة الموبايل، الرئيسية على الموبايل، وأوردرات الأدمن.

### التقنيات

| التقنية | بتعمل إيه في المشروع |
|---|---|
| **Django 5** | الراوتنج، الـ views، الـ templates، الـ ORM، ولوحة الأدمن |
| **Python 3** | لغة الباك إند |
| **SQLite** | قاعدة البيانات (ملف `db.sqlite3`، مش محتاجة سيرفر) |
| **HTML + Django Templates** | صفحات الموقع وكل الصفحات بتشتغل من السيرفر |
| **CSS** | التصميم الدارك، الجريد، الأنيميشن (بدون أي framework) |
| **JavaScript** | منيو الموبايل، الكوانتيتي، وأنيميشن الظهور عند التمرير |
| **Pillow** | رفع الصور وتغيير مقاساتها في الأدمن |

### التشغيل على ويندوز (خطوة بخطوة)

1. **ثبّت بايثون:** نزّل Python 3.10 أو أحدث من [python.org](https://www.python.org/downloads/windows/) وشغّل المثبّت، ومهم جدًا تعلّم على **Add python.exe to PATH** قبل Install.
2. **فك الزيبة** في أي مكان، مثلًا `C:\Projects\abdo-prints`، وافتح المجلد في VS Code.
3. افتح Terminal في VS Code (منيو Terminal → New Terminal) واكتب:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

4. اعمل قاعدة البيانات واملأها بالمنتجات:

```bat
python manage.py migrate
python manage.py seed
```

5. اعمل يوزر للأدمن (هيسألك عن اسم، إيميل، وباسورد):

```bat
python manage.py createsuperuser
```

6. شغّل السيرفر:

```bat
python manage.py runserver
```

7. افتح المتصفح على:
   - المتجر: http://127.0.0.1:8000/
   - الأدمن: http://127.0.0.1:8000/admin/

لإيقاف السيرفر: `Ctrl + C` في التيرمنال. ولما ترجع تشتغل تاني: `venv\Scripts\activate` ثم `python manage.py runserver`.

### إزاي تضيف منتجات من الأدمن

1. ادخل `/admin/` باليوزر اللي عملته.
2. **Categories** → Add: اسم القسم (مثلًا Cars) والـ slug هيتكتب لوحده، والصورة اختيارية.
3. **Products** → Add: الاسم، الاسم العربي (اختياري)، القسم، وصف قصير، الوصف الكامل، التفاصيل (كل سطر بيظهر كنقطة)، السعر، المقاس، الإصدار، المخزون، والصورة.
4. من نفس الجدول تقدر تعدّل السعر والمخزون وحالة التفعيل على طول من غير ما تفتح المنتج.
5. **Orders** فيها كل أوردر جاي من الموقع: بيانات العميل، المنتجات، الإجمالي، وحالة الأوردر (تقدر تغيّرها من الجدول).

### هيكل المشروع

```
abdo-prints/
├── config/               إعدادات المشروع والروابط
├── store/
│   ├── models.py         Category, Product, Cart, CartItem, Order, OrderItem
│   ├── views.py          الرئيسية، المتجر، المنتج، السلة، الأوردر
│   ├── forms.py          فورم الأوردر والتحقق من رقم الموبايل
│   ├── admin.py          لوحة الأدمن
│   ├── urls.py           روابط المتجر
│   ├── context_processors.py   عدد السلة في كل صفحة
│   ├── management/commands/seed.py   بيانات جاهزة
│   ├── templates/store/  كل صفحات الموقع
│   └── static/store/     CSS، JS، الخطوط، وصور المنتجات الأصلية
├── screenshots/          صور الموقع
├── manage.py
└── requirements.txt
```

### الاختبارات

```bat
python manage.py test
```

### ملاحظات

- الدفع **عند الاستلام** فقط، مفيش بوابة دفع. الأوردر بيتحفظ في قاعدة البيانات ويظهر في الأدمن.
- الشحن: ٦٠ جنيه، ومجاني للأوردرات فوق ٥٠٠ جنيه.
- كل الصور محمّلة داخل المشروع (`store/static/store/` و`media/` بعد `seed`)، مفيش أي hotlink.
- المنتجات والأسعار بيانات تجريبية تقدر تغيّرها من الأدمن.

---

## English

### What it does

A full stack print store: browse prints by category, search and sort, open a product, add to a cart, change quantities, check out with cash on delivery, and get an order number. Everything is stored in the database and managed from the Django admin.

**Features**

- Home page with a big typographic hero, large category tiles and a featured grid.
- Shop page with category filters, search, and sorting by price or newest.
- Product page with size, edition, stock, quantity picker, related prints.
- Cart with quantity updates, removal and automatic delivery pricing.
- Checkout form with Egyptian mobile validation, order confirmation page and order tracking by number and phone.
- Django admin for products, categories, carts and orders, with image thumbnails and inline editing.
- Seed command that fills 8 categories and 42 products with bundled photos.
- Responsive down to 390 px.

**Stack:** Django 5, Python 3, SQLite, Django templates, plain CSS and JavaScript, Pillow.

### Run it on Windows

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

Store: http://127.0.0.1:8000/ · Admin: http://127.0.0.1:8000/admin/

### Models

| Model | What it holds |
|---|---|
| `Category` | Name, slug, tagline, image, position |
| `Product` | Category, name (EN + AR), slug, description, details, price, size, edition, stock, image, flags |
| `Cart` | One cart per browser session |
| `CartItem` | Product + quantity inside a cart |
| `Order` | Number, customer details, subtotal, delivery, total, status |
| `OrderItem` | Snapshot of name, size and price at the time of the order |

### Tests

```bat
python manage.py test
```

### Notes

- Cash on delivery only; no payment gateway is wired up.
- Delivery is EGP 60, free over EGP 500.
- All images ship inside the repository and are copied to `media/` by the seed command.

---

## Photo credits

Product photography comes from [Pexels](https://www.pexels.com/license/) (free to use, no attribution required). One portrait in the Legends collection is used under a Creative Commons licence: “Cristiano Ronaldo — Ballon d'Or (cropped)” by Anish Morarji, CC BY 2.0, via Wikimedia Commons (https://commons.wikimedia.org/wiki/File:Cristiano_Ronaldo_-_Ballon_d%27Or_(cropped).jpg). All poster artwork, layouts and type treatments were made for this project.
