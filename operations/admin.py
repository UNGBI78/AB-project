from django.contrib import admin

from operations.models import Driver, RouteRate, DailyOperation


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('short_number', 'full_number', 'is_fixed')
    search_fields = ('short_number', 'full_number')

@admin.register(RouteRate)
class RouteRateAdmin(admin.ModelAdmin):
    list_display = ('arrival', 'vehicle_type', 'is_fixed_rate', 'price')
    list_filter = ('vehicle_type', 'is_fixed_rate')

@admin.register(DailyOperation)
class DailyOperationAdmin(admin.ModelAdmin):
    list_display = ('date', 'arrival', 'car_no_4', 'applied_price', 'status')
    list_filter = ('status', 'date')