"""Seed the store with categories, prints and demo stock.

Usage:  python manage.py seed          (add or update everything)
        python manage.py seed --fresh  (delete store data first)
"""
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from store.models import Category, PosterSet, PosterSetItem, Product

SEED_DIR = Path(settings.BASE_DIR) / "store" / "static" / "store" / "seed"

CATEGORIES = [
    # slug, name, arabic, tagline, image
    ("cars", "Cars", "عربيات", "Classic metal, garage light", "cat-cars.jpg"),
    ("kits", "Kits", "تيشيرتات", "Shirts, cotton and hangers", "cat-kits.jpg"),
    ("typography", "Typography", "تايبوغرافي", "Letters, big and loud", "cat-typography.jpg"),
    ("anime", "Anime", "أنمي", "Neon streets after dark", "cat-anime.jpg"),
    ("nature", "Nature", "طبيعة", "Fog, pines, quiet", "cat-nature.jpg"),
    ("city", "City", "سيتي", "Traffic and late nights", "cat-city.jpg"),
    ("modern-art", "Modern Art", "فن حديث", "Colour and shape studies", "cat-modern-art.jpg"),
    ("legends", "Legends", "أساطير", "Numbers that stay", "cat-legends.jpg"),
]

DETAILS = {
    "cars": "250 gsm matte art paper\nDeep black inks, no glare\nBlack wood frame, 2 cm profile\nHanging kit included",
    "kits": "250 gsm matte art paper\nSoft cotton tones, true blacks\nBlack wood frame, 2 cm profile\nHanging kit included",
    "typography": "250 gsm matte art paper\nSharp letterforms, crisp edges\nBlack wood frame, 2 cm profile\nHanging kit included",
    "anime": "250 gsm matte art paper\nNeon colours, no banding\nBlack wood frame, 2 cm profile\nHanging kit included",
    "nature": "250 gsm matte art paper\nWide tonal range, deep greens\nBlack wood frame, 2 cm profile\nHanging kit included",
    "city": "250 gsm matte art paper\nHigh contrast night tones\nBlack wood frame, 2 cm profile\nHanging kit included",
    "modern-art": "250 gsm matte art paper\nPigment-matched colour\nBlack wood frame, 2 cm profile\nHanging kit included",
    "legends": "250 gsm matte art paper\nStadium colour grade\nBlack wood frame, 2 cm profile\nHanging kit included",
}

# slug, name, arabic, category, price, line, description, set?, image, featured, stock
PRODUCTS = [
    ("midnight-red", "Midnight Red", "أحمر منتصف الليل", "cars", 620, "Classic coupe, garage light",
     "A red classic coupe caught under garage strip lights. Shot at night, printed with the paint still glowing.", False, "midnight-red.jpg", True, 18),
    ("acid-yellow", "Acid Yellow", "أصفر حمضي", "cars", 560, "Widebody under green light",
     "A yellow widebody sitting low in a green-lit garage. The kind of print that makes a plain wall feel loud.", False, "acid-yellow.jpg", False, 22),
    ("chrome-and-rain", "Chrome and Rain", "كروم ومطر", "cars", 540, "Wet street, blue hour",
     "Blue hour, wet asphalt, one car and a lot of reflection. Cool tones that hold up in a dark room.", False, "chrome-and-rain.jpg", False, 20),
    ("white-line", "White Line", "الخط الأبيض", "cars", 520, "Black and white classic",
     "A white classic shot in black and white, all body lines and shadow. Quiet, sharp, easy to live with.", False, "white-line.jpg", False, 16),
    ("headlight", "Headlight", "الفانوس", "cars", 480, "Close detail study",
     "A close study of a headlight and fender. For the people who look at cars the way other people look at watches.", False, "headlight.jpg", False, 24),
    ("cars-triptych", "Cars Triptych Set", "طقم عربيات", "cars", 1290, "Three prints, one wall",
     "Three car prints framed together: midnight red, acid yellow and chrome. Sold as a set, hung as one piece.", True, "cars-triptych.jpg", True, 10),

    ("the-blank-tee", "The Blank Tee", "التيشيرت السادة", "kits", 450, "White tee on black",
     "A plain white tee shot against black. No logos, no club, no season. Just the shape of a good shirt.", False, "the-blank-tee.jpg", True, 26),
    ("studio-white", "Studio White", "استوديو أبيض", "kits", 430, "Shirt on a hanger",
     "Studio light, one shirt, a hanger. Minimal enough for an office wall, warm enough for a bedroom.", False, "studio-white.jpg", False, 30),
    ("cotton-hanger", "Cotton Hanger", "قطن على العلاقة", "kits", 460, "Cream cotton, warm wall",
     "Cream cotton on a wooden hook, shot against a warm wall. Soft tones that work with wood and beige rooms.", False, "cotton-hanger.jpg", False, 18),
    ("black-on-white", "Black on White", "أسود على أبيض", "kits", 470, "Hard shadow, black tee",
     "A black tee on a white wall with a hard shadow cutting across it. Graphic, cheap to hang, hard to ignore.", False, "black-on-white.jpg", False, 22),
    ("sunny-cotton", "Sunny Cotton", "قطن مشمس", "kits", 440, "Sun on white cotton",
     "White cotton folded on wood with afternoon sun across it. Warm, simple, prints beautifully.", False, "sunny-cotton.jpg", False, 20),
    ("kits-triptych", "Kits Triptych Set", "طقم تيشيرتات", "kits", 1150, "Three shirt prints",
     "Three shirt prints in one set: white on black, black on white, studio white. Clean wall, done.", True, "kits-triptych.jpg", False, 12),

    ("type-specimen", "Type Specimen", "نموذج حروف", "typography", 420, "Letterpress blocks",
     "A wall of metal letterpress blocks. For anyone who has ever set type or just likes the look of it.", False, "type-specimen.jpg", True, 28),
    ("letters-on-brick", "Letters on Brick", "حروف على الطوب", "typography", 450, "Hand painted signage",
     "Hand painted letters on a brick wall, shot straight on. Old signage, new wall.", False, "letters-on-brick.jpg", False, 20),
    ("the-letter", "The Letter", "الحرف", "typography", 400, "One letter, lit",
     "One letter, lit from the side, nothing else in frame. The most reduced print in the shop.", False, "the-letter.jpg", False, 24),
    ("huruf", "Huruf", "حروف", "typography", 480, "Arabic calligraphy, minimal",
     "Arabic script on a plain wall, cropped tight. A quiet piece for a loud wall.", False, "huruf.jpg", True, 18),
    ("mashrabiya", "Mashrabiya", "مشربية", "typography", 500, "Carved wall detail",
     "Carved mashrabiya detail in warm stone. Pattern, shadow and a bit of history on one sheet.", False, "mashrabiya.jpg", False, 16),
    ("type-triptych", "Type Triptych Set", "طقم تايبوغرافي", "typography", 1180, "Three type prints",
     "Letterpress, hand painted signage and Arabic script, framed as one set of three.", True, "type-triptych.jpg", False, 10),

    ("neon-alley", "Neon Alley", "حارة نيون", "anime", 520, "Tokyo back street",
     "A Tokyo back street at night, neon stacked three signs deep. The reference print for a dark room.", False, "neon-alley.jpg", True, 22),
    ("shibuya-2340", "Shibuya 23:40", "شيبويا ٢٣:٤٠", "anime", 520, "Crossing after midnight",
     "The crossing at 23:40, crowds thinned out, screens still on. City energy without the people.", False, "shibuya-2340.jpg", False, 20),
    ("neon-drift", "Neon Drift", "نيون دريفت", "anime", 480, "Blue and orange signs",
     "Blue and orange signage stacked over a dark street. Reads like a frame from an animation.", False, "neon-drift.jpg", False, 18),
    ("lantern-street", "Lantern Street", "شارع الفوانيس", "anime", 500, "Paper lanterns",
     "Paper lanterns down a narrow alley, warm reds against black. A softer night print.", False, "lantern-street.jpg", False, 20),
    ("rain-and-neon", "Rain and Neon", "مطر ونيون", "anime", 490, "Wet road, neon wash",
     "Neon washing over a wet road. Everything doubled in the puddles, nothing in focus.", False, "rain-and-neon.jpg", False, 18),
    ("neon-triptych", "Neon Triptych Set", "طقم نيون", "anime", 1380, "Three night prints",
     "Three night prints together: alley, crossing and lantern street. Built to hang as a row.", True, "neon-triptych.jpg", True, 10),

    ("fog-line", "Fog Line", "خط الضباب", "nature", 500, "Ridge in fog",
     "A ridge line disappearing into fog. Almost monochrome, very calm, very easy to hang.", False, "fog-line.jpg", True, 20),
    ("dark-pines", "Dark Pines", "صنوبر داكن", "nature", 480, "Light through forest",
     "Light cutting through a dark pine forest. Deep greens, one bright shaft.", False, "dark-pines.jpg", False, 18),
    ("cloud-ridge", "Cloud Ridge", "حافة السحاب", "nature", 460, "Clouds over rock",
     "Clouds rolling over a dark ridge. Big sky, small frame, quiet print.", False, "cloud-ridge.jpg", False, 20),
    ("green-canopy", "Green Canopy", "الغطاء الأخضر", "nature", 470, "Sunlit canopy",
     "Sun through a green canopy. The brightest print in the shop, and the easiest to live with.", False, "green-canopy.jpg", False, 22),

    ("night-traffic", "Night Traffic", "زحمة الليل", "city", 520, "Long exposure skyline",
     "Long exposure traffic under a lit skyline. Light trails doing all the work.", False, "night-traffic.jpg", True, 20),
    ("red-route", "Red Route", "الخط الأحمر", "city", 500, "Red light trails",
     "Red light trails bending through a city at night. Warm accent for a grey wall.", False, "red-route.jpg", False, 18),
    ("city-after-rain", "City After Rain", "بعد المطر", "city", 490, "Reflections on asphalt",
     "A city street right after rain, signs doubled in the asphalt. Quiet but busy.", False, "city-after-rain.jpg", False, 20),
    ("late-shift", "Late Shift", "الشيفت المتأخر", "city", 510, "Street at closing time",
     "A street at closing time, shutters down, one light left on. For people who like cities when they empty out.", False, "late-shift.jpg", False, 18),

    ("smoke-study", "Smoke Study", "دراسة دخان", "modern-art", 560, "Grey smoke on paper",
     "Grey smoke caught mid-drift. Abstract, soft, and it goes with everything.", False, "smoke-study.jpg", True, 16),
    ("colour-field-03", "Colour Field 03", "حقل لوني ٠٣", "modern-art", 540, "Heavy colour, big strokes",
     "Heavy colour, big strokes, no subject. The loudest thing you can put on a plain wall.", False, "colour-field-03.jpg", True, 14),
    ("signal", "Signal", "إشارة", "modern-art", 500, "Yellow and green abstract",
     "Yellow and green abstraction with the energy of a screen glitch. Bright, strange, fun.", False, "signal.jpg", False, 18),
    ("pigment", "Pigment", "خضاب", "modern-art", 520, "Pink and red swirls",
     "Pink and red pigment swirling on canvas. Warm abstract for a room that needs one.", False, "pigment.jpg", False, 16),

    ("the-record", "The Record", "الريكورد", "legends", 640, "Stadium and the numbers",
     "A packed stadium with the numbers that matter set underneath: five Ballon d'Or, 900+ goals, five Champions League, one Euro.", False, "the-record.jpg", True, 20),
    ("the-net", "The Net", "الشبكة", "legends", 580, "Ball in the net",
     "The ball in the net, grass and mesh in focus. Every goal starts here.", False, "the-net.jpg", True, 18),
    ("number-seven", "Number Seven", "رقم سبعة", "legends", 620, "Seven on the back",
     "A number seven shirt seen from behind, crowd blurred out. No face, no badge, just the number.", False, "number-seven.jpg", True, 18),
    ("away-days", "Away Days", "أيام البرّه", "legends", 560, "Stadium under lights",
     "A stadium under floodlights before kick off. For the away days and the long trips.", False, "away-days.jpg", False, 20),
    ("the-ballon-dor", "The Ballon d'Or", "الكرة الذهبية", "legends", 690, "Trophy, grass, numbers",
     "The trophy on the pitch, printed with the record set in type underneath. Our heaviest print of the year.", False, "the-ballon-dor.jpg", True, 14),
    ("legends-triptych", "Legends Triptych Set", "طقم الأساطير", "legends", 1590, "Three football prints",
     "Stadium, net and the number seven, framed as a set of three. The whole wall in one order.", True, "legends-triptych.jpg", True, 8),
]


# slug, name, arabic, category, line, the three prints (in hanging order)
# Every set is three single prints, so the row always reads as one wall.
SETS = [
    ("garage-light-set", "Garage Light Set", "طقم جراج", "cars", "Three cars under garage light",
     ["midnight-red", "acid-yellow", "chrome-and-rain"]),
    ("monochrome-set", "Monochrome Set", "طقم أبيض وأسود", "cars", "Body lines in black and white",
     ["white-line", "headlight", "black-on-white"]),
    ("cotton-set", "Cotton Set", "طقم قطن", "kits", "Three shirts, soft light",
     ["the-blank-tee", "studio-white", "cotton-hanger"]),
    ("letterpress-set", "Letterpress Set", "طقم حروف مطبعية", "typography", "Blocks, brick and one lit letter",
     ["type-specimen", "letters-on-brick", "the-letter"]),
    ("script-set", "Script Set", "طقم خط عربي", "typography", "Script, carved stone and lanterns",
     ["huruf", "mashrabiya", "lantern-street"]),
    ("neon-night-set", "Neon Night Set", "طقم ليل نيون", "anime", "Three nights, all signs on",
     ["neon-alley", "shibuya-2340", "neon-drift"]),
    ("fog-and-pines-set", "Fog and Pines Set", "طقم ضباب وصنوبر", "nature", "Quiet green, grey and cold",
     ["fog-line", "dark-pines", "cloud-ridge"]),
    ("night-traffic-set", "Night Traffic Set", "طقم زحمة الليل", "city", "Long exposures after dark",
     ["night-traffic", "red-route", "city-after-rain"]),
    ("colour-study-set", "Colour Study Set", "طقم دراسة لون", "modern-art", "Smoke, colour and a glitch",
     ["smoke-study", "colour-field-03", "signal"]),
    ("stadium-set", "Stadium Set", "طقم الاستاد", "legends", "Stadium, net and the number seven",
     ["the-record", "the-net", "number-seven"]),
    ("warm-light-set", "Warm Light Set", "طقم ضوء دافي", "nature", "Cotton, leaves and one warm colour",
     ["sunny-cotton", "green-canopy", "pigment"]),
    ("after-hours-set", "After Hours Set", "طقم بعد الساعة", "city", "Floodlights and closing time",
     ["away-days", "the-ballon-dor", "late-shift"]),
]

class Command(BaseCommand):
    help = "Fill the store with categories and prints (safe to run more than once)."

    def add_arguments(self, parser):
        parser.add_argument("--fresh", action="store_true", help="Delete existing products and categories first.")

    def handle(self, *args, **options):
        if options["fresh"]:
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write("Cleared existing products and categories.")

        media = Path(settings.MEDIA_ROOT)
        (media / "products").mkdir(parents=True, exist_ok=True)
        (media / "categories").mkdir(parents=True, exist_ok=True)

        cats = {}
        for position, (slug, name, arabic, tagline, image) in enumerate(CATEGORIES):
            cat, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "tagline": tagline, "position": position, "is_featured": True},
            )
            cats[slug] = cat
            src = SEED_DIR / image
            if src.exists():
                target = media / "categories" / f"{slug}.jpg"
                shutil.copyfile(src, target)
                cat.image.name = f"categories/{slug}.jpg"
                cat.save(update_fields=["image"])

        created, updated = 0, 0
        for slug, name, arabic, cat_slug, price, line, desc, is_set, image, featured, stock in PRODUCTS:
            defaults = {
                "category": cats[cat_slug],
                "name": name,
                "name_ar": arabic,
                "short_line": line,
                "description": desc,
                "details": DETAILS[cat_slug],
                "price": price,
                "size": "50 × 70 cm",
                "edition": "Open edition" if not is_set else "Set of 3",
                "is_set": is_set,
                "stock": stock,
                "is_active": True,
                "is_featured": featured,
            }
            product, was_created = Product.objects.update_or_create(slug=slug, defaults=defaults)
            src = SEED_DIR / image
            if src.exists():
                target = media / "products" / f"{slug}.jpg"
                shutil.copyfile(src, target)
                product.image.name = f"products/{slug}.jpg"
                product.save(update_fields=["image"])
            created += 1 if was_created else 0
            updated += 0 if was_created else 1


        # Poster sets: three prints that hang as one row.
        for position, (slug, name, arabic, cat_slug, line, members) in enumerate(SETS):
            poster_set, was_created = PosterSet.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "name_ar": arabic,
                    "line": line,
                    "category": cats[cat_slug],
                    "position": position,
                    "is_featured": True,
                },
            )
            found = {product.slug: product for product in Product.objects.filter(slug__in=members)}
            ordered = [found[item] for item in members if item in found]
            if len(ordered) != 3:
                self.stderr.write(f"Set {slug} needs three prints, found {len(ordered)}.")
                continue
            names = [product.name for product in ordered]
            poster_set.description = (
                f"Three prints hung as one row: {names[0]}, {names[1]} and {names[2]}. "
                "Each one is framed in black wood at 50 × 70 cm, and the set is packed together "
                "so the spacing stays right on your wall."
            )
            poster_set.save(update_fields=["description"])
            poster_set.set_items.all().delete()
            for order, product in enumerate(ordered):
                PosterSetItem.objects.create(poster_set=poster_set, product=product, position=order)


        PosterSet.objects.exclude(slug__in=[item[0] for item in SETS]).delete()

        self.stdout.write(self.style.SUCCESS(
            f"Done. {created} products created, {updated} updated, {len(cats)} categories, "
            f"{len(SETS)} poster sets."
        ))
        self.stdout.write("Next: python manage.py createsuperuser, then python manage.py runserver")
