from django.contrib import admin

from .models import Advertisement, Category, Location, Post

admin.site.register(Category)
admin.site.register(Location)
admin.site.register(Post)
admin.site.register(Advertisement)
