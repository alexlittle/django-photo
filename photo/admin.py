from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from photo.lib import rename_photo_file
from photo.models import Album, Photo, PhotoProps, PhotoTag, Tag, TagCategory, TagProps


class AlbumAdmin(admin.ModelAdmin):
    list_display = ("name", "view_url", "count", "title", "date_display")
    search_fields = ["name", "title", "date_display"]

    def view_url(self, obj):
        return format_html("<a href='{}'>View</a>", reverse("photo:album", args=(obj.id,)))

    def count(self, obj):
        return Photo.objects.filter(album=obj).count()

    view_url.short_description = "View"


class PhotoPropsInline(admin.TabularInline):
    model = PhotoProps


class PhotoAdmin(admin.ModelAdmin):
    list_display = ("file", "date", "edit_photo", "title", "album", "albumid")
    search_fields = ["file", "title"]
    actions = ["rename_file"]

    def edit_photo(self, obj):
        return format_html(
            "<a target='_blank' href='{}'>Edit</a>", reverse("photo:edit", args=(obj.id,))
        )

    def albumid(self, obj):
        return obj.album.id

    def rename_file(self, request, queryset):
        for photo in queryset:
            rename_photo_file(photo)

    inlines = [
        PhotoPropsInline,
    ]


class TagPropsInline(admin.TabularInline):
    model = TagProps


class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "view_url", "tagcategory", "slug")
    search_fields = ["name"]
    inlines = [
        TagPropsInline,
    ]

    def view_url(self, obj):
        return format_html("<a href='{}'>View</a>", reverse("photo:tag_slug", args=(obj.slug,)))

    view_url.short_description = "View"

    def get_actions(self, request):
        """Add a "Mark category: X" bulk action for every TagCategory in the database."""
        actions = super().get_actions(request)
        for category in TagCategory.objects.order_by("name"):
            name = f"mark_category_{category.pk}"
            actions[name] = (
                self._make_mark_category_action(category.pk, name),
                name,
                f"Mark category: {category.name}",
            )
        return actions

    @staticmethod
    def _make_mark_category_action(category_id, name):
        def action(modeladmin, request, queryset):
            queryset.update(tagcategory=TagCategory.objects.get(pk=category_id))

        action.__name__ = name
        return action


class TagCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ["name"]


class PhotoTagAdmin(admin.ModelAdmin):
    list_display = ("photo", "tag")


class PhotoPropsAdmin(admin.ModelAdmin):
    list_display = ("photo", "name", "value")


class TagPropsAdmin(admin.ModelAdmin):
    list_display = ("tag", "name", "value")


admin.site.register(Album, AlbumAdmin)
admin.site.register(Photo, PhotoAdmin)
admin.site.register(Tag, TagAdmin)
admin.site.register(PhotoTag, PhotoTagAdmin)
admin.site.register(TagCategory, TagCategoryAdmin)
admin.site.register(PhotoProps, PhotoPropsAdmin)
admin.site.register(TagProps, TagPropsAdmin)
