from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    """Inline admin for UserProfile."""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ('mse_name', 'registration_number', 'contact_number', 'address', 'city', 'state', 'pincode')
    extra = 0
    max_num = 1


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'mse_name', 'registration_number', 'contact_number', 'city', 'state')
    list_display_links = ('user', 'mse_name')
    search_fields = ('user__username', 'user__email', 'mse_name', 'registration_number', 'contact_number', 'city', 'state')
    list_filter = ('state', 'city')
    readonly_fields = ('user',)


# Customize User Admin to include UserProfile inline
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')


# Unregister default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Register your models here.
