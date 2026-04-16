from django.contrib import admin
from django.urls import path
from operations.views import upload_excel_view
from operations.models import Driver, RouteRate, DailyOperation, Surcharge


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('short_number', 'full_number', 'is_fixed')
    search_fields = ('short_number', 'full_number')


@admin.register(RouteRate)
class RouteRateAdmin(admin.ModelAdmin):
    list_display = ('region', 'arrival', 'vehicle_type', 'is_fixed_rate', 'buy_price', 'sell_price')
    list_editable = ('buy_price', 'sell_price')
    list_filter = ('region', 'vehicle_type', 'is_fixed_rate')
    search_fields = ('arrival',)

@admin.register(DailyOperation)
class DailyOperationAdmin(admin.ModelAdmin):
    list_display = ('date', 'region', 'ton', 'arrival', 'car_no_4', 'source_type', 'buy_price', 'sell_price', 'status')
    list_filter = ('region', 'status', 'date')
    change_list_template = "admin/operation_change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('upload-excel/', self.admin_site.admin_view(upload_excel_view), name='upload-excel'),
        ]
        return custom_urls + urls

@admin.register(Surcharge)
class SurchargeAdmin(admin.ModelAdmin):
    list_display = ('word', 'extra_buy_price', 'extra_sell_price')