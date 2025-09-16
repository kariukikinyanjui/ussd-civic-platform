from django.contrib import admin
from .models import USSDUser, Report, FactCheckRequest


@admin.register(USSDUser)
class USSDUserAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'language', 'created_at', 'location')
    search_fields = ('phone_number', 'location')


class FactCheckRequestInline(admin.StackedInline):
    model = FactCheckRequest
    extra = 0


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'category', 'user', 'status', 'created_at')
    list_filter = ('category', 'status', 'created_at')
    search_field = ('description', 'user_phone_number')
    actions = ['mark_as_reviewed', 'mark_as_fact_checked']
    inlines = [FactCheckRequestInline]

    def mark_as_reviewed(self, request, queryset):
        queryset.update(status='reviewed')
    mark_as_reviewed.short_description = 'Mark selected reports as Reviewed'

    def mark_as_fact_checked(self, request, queryset):
        queryset.update(status='fact_checked')
    mark_as_fact_checked.short_description = 'Mark selected reports as Fact Checked'
