from django import forms
from django.contrib import admin
from django.utils.html import format_html, format_html_join

from .models import Category, Product, ProductImage, ensure_women_category
from .imgbb import upload_to_imgbb


# =========================================================
# PRODUCT IMAGE FORM
# =========================================================

class ProductImageForm(forms.ModelForm):

    # This is the actual file upload field
    upload_image = forms.ImageField(
        required=False,
        label="Upload File to ImgBB"
    )

    class Meta:
        model = ProductImage

        fields = [
            "upload_image",
            "image",
            "display_order",
        ]
        widgets = {
            "image": forms.TextInput(
                attrs={
                    "placeholder": "https://i.ibb.co/... (or upload file above)",
                    "style": "width: 450px;"
                }
            )
        }

    def clean(self):
        cleaned_data = super().clean()
        upload_image = cleaned_data.get("upload_image")
        image = cleaned_data.get("image")

        if not upload_image and not image:
            raise forms.ValidationError(
                "Please either upload an image file or provide an ImgBB image URL."
            )

        return cleaned_data

    def save(self, commit=True):

        product_image = super().save(
            commit=False
        )

        uploaded_file = self.cleaned_data.get(
            "upload_image"
        )

        # Upload selected file to ImgBB
        if uploaded_file:

            image_url = upload_to_imgbb(
                uploaded_file
            )

            # Save ImgBB URL
            product_image.image = image_url

        if commit:
            product_image.save()

        return product_image


# =========================================================
# PRODUCT IMAGE INLINE
# =========================================================

class ProductImageInline(admin.TabularInline):

    model = ProductImage

    form = ProductImageForm

    extra = 1

    verbose_name = "Product Image"
    verbose_name_plural = "Product Images (Use '+ Add another Product Image' for 2nd, 3rd, etc.)"

    fields = (
        "upload_image",
        "image",
        "display_order",
    )


# =========================================================
# CATEGORY ADMIN
# =========================================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
        "created_at",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


# =========================================================
# PRODUCT ADMIN
# =========================================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "price",
        "discount_percent",
        "stock",
        "available",
        "featured",
        "is_new",
    )

    list_filter = (
        "category",
        "available",
        "featured",
        "is_new",
    )

    search_fields = (
        "name",
        "description",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    readonly_fields = (
        "gallery_preview",
    )

    inlines = [
        ProductImageInline
    ]

    def gallery_preview(self, obj):
        if not obj or not obj.pk:
            return "Save or add images below (Display Order 1 = Main, 2 = Second, 3 = Third)."

        images = list(obj.images.order_by("display_order", "id"))
        if not images:
            return "No images uploaded yet."

        thumbs_html = format_html_join(
            "",
            '<button type="button" onclick="var main=document.getElementById(\'admin-django-main-img\'); var thumb=this.querySelector(\'img\'); if(main&&thumb){{main.src=thumb.src;}}" '
            'style="padding:0; border:1px solid #444; border-radius:6px; overflow:hidden; cursor:pointer; background:#111; width:64px; height:64px;">'
            '<img src="{}" style="width:100%; height:100%; object-fit:cover;" alt="Img {}"/>'
            '</button>',
            ((img.image, img.display_order) for img in images),
        )
        return format_html(
            '<div style="display:flex; gap:16px; align-items:flex-start; flex-wrap:wrap;">'
            '<div style="display:flex; flex-direction:column; gap:8px;">{}</div>'
            '<div style="width:260px; height:260px; border:1px solid #444; border-radius:8px; background:#111; display:flex; align-items:center; justify-content:center; overflow:hidden;">'
            '<img id="admin-django-main-img" src="{}" style="max-width:100%; max-height:100%; object-fit:contain;" alt="Main preview"/>'
            '</div>'
            '</div>',
            thumbs_html,
            images[0].image,
        )

    gallery_preview.short_description = "Amazon-Style Image Preview"

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "category":
            ensure_women_category()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)