from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('username', 'firstname', 'lastname', 'email', 'created_at')
    search_fields = ('username', 'firstname', 'lastname')
    list_filter = ('created_at',)

    exclude = ('password',)