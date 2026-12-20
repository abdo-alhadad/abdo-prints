"""A poster set is one artwork printed across three frames.

Before this, a set was three separate prints picked from the catalogue. Now the
set owns a single image and the page cuts it into three, so the picture runs on
from frame to frame.
"""
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("store", "0002_posterset_postersetitem_posterset_prints_and_more"),
    ]

    operations = [
        migrations.DeleteModel(name="PosterSetItem"),
        migrations.RemoveField(model_name="posterset", name="prints"),
        migrations.AddField(
            model_name="posterset",
            name="image",
            field=models.ImageField(default="", upload_to="sets/"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="posterset",
            name="price",
            field=models.DecimalField(decimal_places=2, default=0, max_digits=8),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="posterset",
            name="stock",
            field=models.PositiveIntegerField(default=15),
        ),
        migrations.AddField(
            model_name="posterset",
            name="source_product",
            field=models.ForeignKey(
                blank=True,
                help_text="The print this artwork was cut from.",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="set_images",
                to="store.product",
            ),
        ),
        migrations.AlterField(
            model_name="posterset",
            name="image",
            field=models.ImageField(
                help_text="The whole artwork in one file. The page cuts it into three frames, so it must read well split in three.",
                upload_to="sets/",
            ),
        ),
        migrations.AlterField(
            model_name="posterset",
            name="price",
            field=models.DecimalField(decimal_places=2, max_digits=8),
        ),
        migrations.AlterField(
            model_name="cartitem",
            name="product",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to="store.product"),
        ),
        migrations.AddField(
            model_name="cartitem",
            name="poster_set",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="cart_items",
                to="store.posterset",
            ),
        ),
        migrations.RemoveConstraint(model_name="cartitem", name="unique_product_per_cart"),
        migrations.AddConstraint(
            model_name="cartitem",
            constraint=models.UniqueConstraint(
                condition=models.Q(("product__isnull", False)),
                fields=("cart", "product"),
                name="unique_product_per_cart",
            ),
        ),
        migrations.AddConstraint(
            model_name="cartitem",
            constraint=models.UniqueConstraint(
                condition=models.Q(("poster_set__isnull", False)),
                fields=("cart", "poster_set"),
                name="unique_set_per_cart",
            ),
        ),
        migrations.AddField(
            model_name="orderitem",
            name="poster_set",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to="store.posterset",
            ),
        ),
    ]
