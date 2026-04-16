import openpyxl
import re
import datetime
from operations.models import Driver, RouteRate

def parse_logistics_excel(file_path):
    wb = openpyxl.load_workbook(file_path, data_only=True)
    ws = wb.active

    # [수정] A4 셀에서 날짜 추출
    raw_date_val = ws['A4'].value
    file_date = datetime.date.today()

    if isinstance(raw_date_val, datetime.datetime):
        file_date = raw_date_val.date()
    elif raw_date_val:
        date_match = re.search(r'(\d{4})-(\d{2})-(\d{2})', str(raw_date_val))
        if date_match:
            file_date = datetime.date(int(date_match.group(1)), int(date_match.group(2)), int(date_match.group(3)))
        else: print(f"날짜 형식 매칭 실패: {raw_date_val}")

    sections = [
        {'region': '아산', 'ton': 2, 'shop': 3, 'count': 4, 'car_no': 6, 'source': 9},
        {'region': '아산', 'ton': 11, 'shop': 12, 'count': 13, 'car_no': 15, 'source': 18},
        {'region': '대전', 'ton': 21, 'shop': 22, 'count': 23, 'car_no': 25, 'source': 28},
        {'region': '대전', 'ton': 30, 'shop': 31, 'count': 32, 'car_no': 34, 'source': 37}
    ]

    all_data_list = []

    for sec in sections:
        current_ton, current_shop = "-", "-"
        for r in range(1, ws.max_row + 1):
            ton_val = ws.cell(row=r, column=sec['ton']).value
            shop_val = ws.cell(row=r, column=sec['shop']).value
            count_val = ws.cell(row=r, column=sec['count']).value
            car_no_val = ws.cell(row=r, column=sec['car_no']).value
            source_val = ws.cell(row=r, column=sec['source']).value

            if ton_val is not None: current_ton = str(ton_val).strip()
            if shop_val is not None: current_shop = str(shop_val).strip()

            if car_no_val is None or any(x in str(car_no_val) for x in ['번호', '댓수', '차량']):
                continue

            combined_key = None
            match = re.search(r'\((\d+\.?\d*)\)', current_shop)
            if match and (count_val is None or str(count_val).strip() == ""):
                combined_key = match.group(1)

            cell = ws.cell(row=r, column=sec['shop'])
            is_white = True
            if cell.fill and cell.fill.start_color:
                color_index = cell.fill.start_color.index
                if color_index not in [0, '00000000', 'FFFFFFFF', 'FFFFFF']:
                    is_white = False

            raw_cars = str(car_no_val).strip()
            car_list = re.split(r'[ ,./\s]+', raw_cars)
            for car in car_list:
                if car.strip():
                    all_data_list.append({
                        'date': file_date,
                        'region': sec['region'],
                        'ton': current_ton,
                        'arrival': current_shop,
                        'car_no_4': car.strip(),
                        'source_type': str(source_val) if source_val else "-",
                        'is_white': is_white,
                        'combined_key': combined_key
                    })

    for item in all_data_list:
        item['is_payable'] = True

        if item['combined_key']:
            if item['is_white']:
                item['is_payable'] = (item['region'] == '아산')
            else:
                item['is_payable'] = (item['region'] == '대전')

    return all_data_list

def match_price(row):
    if not row.get('is_payable', True):
        return 0, 0

    try:
        arrival_raw = str(row.get('arrival', '')).strip()
        pure_arrival = re.sub(r'\(.*?\)', '', arrival_raw).replace(" ", "")

        ton_raw = str(row.get('ton', '')).replace(" ", "")
        ton_match = re.findall(r'\d+', ton_raw)
        ton_clean = ton_match[0] if ton_match else "0"

        full_text = str(row.get('car_no_4', ''))
        car_match = re.search(r'(\d{4})', full_text)
        pure_car_no = car_match.group(1) if car_match else full_text

        is_fixed = Driver.objects.filter(short_number=pure_car_no).exists()

        price_obj = RouteRate.objects.filter(
            region=row['region'],
            arrival=pure_arrival,
            vehicle_type__contains=ton_clean,
            is_fixed_rate=is_fixed
        ).first()

        if price_obj:
            return price_obj.buy_price, price_obj.sell_price

        return 0, 0
    except Exception:
        return 0, 0