from django.shortcuts import render, redirect
from django.contrib import messages
from operations.parser import parse_logistics_excel, match_price
from operations.models import DailyOperation, Driver, Surcharge
import re

def upload_excel_view(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        try:
            data_list = parse_logistics_excel(excel_file)
            if not data_list:
                messages.error(request, "추출된 데이터가 없습니다.")
                return redirect('admin:operations_dailyoperation_changelist')

            # [핵심] 파일 날짜 기준으로 기존 데이터 삭제 (재반영 기능)
            target_date = data_list[0]['date']
            DailyOperation.objects.filter(date=target_date).delete()

            # 1. 합짐 번호별 고정차 여부 미리 파악
            combined_info = {}
            for row in data_list:
                key = row.get('combined_key')
                if key:
                    if key not in combined_info:
                        combined_info[key] = []

                    car_raw = str(row['car_no_4'])
                    car_match = re.match(r'^(\d+)', car_raw)
                    pure_no = car_match.group(1) if car_match else car_raw

                    is_fixed = Driver.objects.filter(short_number=pure_no).exists()
                    source = str(row.get('source_type', '')).strip()

                    if source in ['', '-', 'None', 'nan', 'NoneType']:
                        source = None
                    combined_info[key].append({
                        'is_fixed': is_fixed,
                        'source': source
                    })

            success_count = 0
            fail_count = 0

            # 2. 데이터 저장
            for row in data_list:
                buy_price, sell_price = match_price(row)
                key = row.get('combined_key')
                remark = "독"

                if key:
                    remark = "합짐"
                    if not row.get('is_payable', True):
                        info_list = combined_info.get(key, [])

                        valid_sources = [
                            i['source'] for i in info_list
                            if i.get('source') is not None
                        ]
                        if len(valid_sources) == 2 and len(set(valid_sources)) == 1:
                            extra = Surcharge.objects.filter(word='합짐경유비').first()
                            buy_price = extra.extra_buy_price if extra else 20000
                            sell_price = extra.extra_sell_price if extra else 20000
                        else:
                            buy_price, sell_price = 0, 0

                status = 'SUCCESS' if (buy_price > 0 or sell_price > 0) else 'FAIL'

                DailyOperation.objects.create(
                    date=row['date'],
                    region=row['region'],
                    ton=row['ton'],
                    arrival=row['arrival'],
                    car_no_4=row['car_no_4'],
                    source_type=row.get('source_type', ''),
                    buy_price=buy_price,
                    sell_price=sell_price,
                    status=status,
                    error_message=remark if (buy_price > 0 or sell_price > 0) else "단가 없음/비지급"
                )

            messages.success(request, f"{target_date} 업로드 완료 (성공: {success_count}건, 실패: {fail_count}건)")

        except Exception as e:
            messages.error(request, f"에러 발생: {str(e)}")

        return redirect('admin:operations_dailyoperation_changelist')

    return render(request, 'admin/excel_upload.html')