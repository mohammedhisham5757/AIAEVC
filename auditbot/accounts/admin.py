from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

# Register the CustomUser model so you can see it in the Admin Panel
admin.site.register(CustomUser, UserAdmin)