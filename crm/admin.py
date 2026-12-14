from django.contrib import admin

from .models import Client, Contact, Deal, Task


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "company", "status", "owner", "created_at")
    list_filter = ("status", "owner")
    search_fields = ("name", "company", "email", "phone")


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "client", "position", "phone", "email", "owner")
    list_filter = ("client", "owner")
    search_fields = ("full_name", "position", "phone", "email")


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "client", "amount", "stage", "owner", "created_at")
    list_filter = ("stage", "owner")
    search_fields = ("title", "client__name")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "client",
        "deal",
        "due_date",
        "priority",
        "is_done",
        "owner",
    )
    list_filter = ("is_done", "priority", "owner")
    search_fields = ("title", "client__name")
