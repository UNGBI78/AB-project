from django.shortcuts import render, redirect
from django.contrib import messages
from operations.parser import parse_logistics_excel, match_price
from operations.models import DailyOperation
import datetime


def upload_excel_view(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']

        try:
            data_list = parse_logistics_excel(excel_file)
            success_count = 0
            fail_count = 0

            for row in data_list:
                price = match_price(row)
                status = 'SUCCESS' if price > 0 else 'FAIL'

                if status == 'SUCCESS':
                    success_count += 1
                else:
                    fail_count += 1

                DailyOperation.objects.create(
                    date=datetime.date.today(),
                    region=row['region'],
                    ton=row['ton'],
                    arrival=row['arrival'],
                    car_no_4=row['car_no_4'],
                    source_type=row.get('source_type', ''),
                    applied_price=price,
                    status=status,
                    error_message="단가 매칭 실패" if status == 'FAIL' else ""
                )

            messages.success(request, f"업로드 완료 (성공: {success_count}건, 실패: {fail_count}건)")

        except Exception as e:
            messages.error(request, f"에러 발생: {str(e)}")

        return redirect('admin:operations_dailyoperation_changelist')

    return render(request, 'admin/excel_upload.html')