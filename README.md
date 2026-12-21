**Live:** https://abdoprints.pythonanywhere.com/

# ABDO prints

A Django store for framed prints, poster sets and shirts. Dark interface, big type, lime accent.

A **poster set** is one artwork printed across three frames: the page cuts the image into three,
so the picture runs on from frame to frame with a small gap between them.

![Home](screenshots/01-home.jpg)

## Run it

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed           # 8 categories, 42 prints, 12 sets
python manage.py createsuperuser
python manage.py runserver
```

Store: http://127.0.0.1:8000/ · Admin: http://127.0.0.1:8000/admin/ · Tests: `python manage.py test`

## Stack

Django 5, Python 3, SQLite, Django templates, plain CSS and JavaScript, Pillow for images.

## Layout

```
config/                     settings and root urls
store/
├── models/                 catalog.py · sets.py · cart.py · orders.py
├── views/                  catalog.py · sets.py · cart.py · checkout.py · pages.py
├── management/commands/    seed.py
├── seed_data.py            the starting catalogue
├── pricing.py              subtotal, delivery, total
├── cart_session.py         the cart for a visitor's session
├── forms.py                checkout form
├── admin.py                Django admin setup
├── urls.py                 store urls
├── templates/store/        pages and partials
├── static/store/           css, js, fonts, seed photos
└── tests.py                12 tests
```

---

## بالعربي

متجر Django لبيع البوسترات المؤطرة، السِتّات، والتيشيرتات. واجهة سودة وخط كبير ولمسة ليمون.

**السِت** صورة واحدة متقسمة على تلات براويز: الصفحة بتقسم الصورة تلات حتت، فالرسمة بتكمّل من برواز
للتاني والفاصل بينهم صغير.

### التشغيل

```bash
python -m venv venv
venv\Scripts\activate          # على ويندوز
pip install -r requirements.txt

python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

المتجر على http://127.0.0.1:8000/ والأدمن على http://127.0.0.1:8000/admin/
وللتشغيل تاني بعد ما تقفل: `venv\Scripts\activate` ثم `python manage.py runserver`.

### إيه اللي في المتجر؟

- **الرئيسية:** هيرو ليمون بنص كبير وجنبه حيطة بوسترات، بلاطات أقسام، صف بوسترات مفردة، وسِتّات.
- **السِتّات:** ١٢ سِت، كل سِت صورة واحدة على ٣ براويز في صف واحد، وليه صفحة فيها التلات شرايح
  بحجم كبير والسعر وزرار واحد بيحط السِت كله في السلة.
- **المتجر:** كل المنتجات، فلترة بالقسم، بحث، وترتيب بالسعر أو الأحدث.
- **المنتج:** صورة كبيرة، سعر، مقاس، مخزون، تفاصيل الورق والإطار، ومنتجات من نفس القسم.
- **السلة والأوردر:** تعديل الكمية، شحن ٦٠ جنيه ومجاني فوق ٥٠٠، دفع عند الاستلام، وصفحة تتبع بالأوردر والموبايل.
- **الأدمن:** إدارة المنتجات والسِتّات والأقسام والأوردرات.

### الأكواد

`models/` و`views/` متقسمين ملف لكل جزء (كتالوج، سِتّات، سلة، أوردر). الداتا الجاهزة في
`seed_data.py`، الحسابات في `pricing.py`، وكل صفحة ليها تمبلت وبارشال في `templates/store/`.
