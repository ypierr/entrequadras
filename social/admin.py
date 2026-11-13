from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Comment, Follow, Member, Post, Report


@admin.register(Member)
class MemberAdmin(UserAdmin):
    fieldsets = (*UserAdmin.fieldsets, ("Perfil", {"fields": ("course", "bio", "avatar")}))
    add_fieldsets = ((None, {
        "classes": ("wide",),
        "fields": ("username", "email", "usable_password", "password1", "password2"),
    }),)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("post", "reporter", "reviewed", "created")
    list_filter = ("reviewed",)
    list_editable = ("reviewed",)
    readonly_fields = ("reporter", "post", "reason", "created")


admin.site.register([Post, Comment, Follow])
admin.site.site_header = "Administração do Entrequadras"
