from django.db import migrations


def create_women_category(apps, schema_editor):
    Category = apps.get_model("products", "Category")
    Category.objects.get_or_create(
        slug="women",
        defaults={
            "name": "Women",
            "description": "Curated women's fashion & styles.",
        },
    )


def reverse_women_category(apps, schema_editor):
    Category = apps.get_model("products", "Category")
    Category.objects.filter(slug="women", products__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("products", "0003_alter_productimage_image"),
    ]

    operations = [
        migrations.RunPython(create_women_category, reverse_women_category),
    ]
