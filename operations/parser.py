import pandas as pd
import re
from operations.models import Driver, RouteRate, Surcharge


def parse_logistics_excel(file_path):
    try:
        df = pd.read_excel(file_path, engine='openpyxl')
    except Exception as e:
        print(f"파일 로드 실패: {e}")
        return []

    sections = [
        {'region': '아산', 'ton': 1, 'shop': 2, 'count': 3, 'car_no': 5, 'source': 8},
        {'region': '아산', 'ton': 10, 'shop': 11, 'count': 12, 'car_no': 14, 'source': 17},
        {'region': '대전', 'ton': 20, 'shop': 21, 'count': 22, 'car_no': 24, 'source': 27},
        {'region': '대전', 'ton': 29, 'shop': 30, 'count': 31, 'car_no': 33, 'source': 36}
    ]

    all_data_list = []

    for sec in sections:
        try:
            max_idx = max([v for k, v in sec.items() if k != 'region'])
            if df.shape[1] <= max_idx:
                continue

            # 해당 섹션의 데이터만 추출
            for i in range(len(df)):
                ton_raw = df.iloc[i, sec['ton']]
                arrival_raw = df.iloc[i, sec['shop']]
                car_no_raw = df.iloc[i, sec['car_no']]
                source_type = df.iloc[i, sec['source']]

                # [필터링 1] 제목 줄 및 불필요한 행 제거
                # 차량번호가 없거나, '번호', '댓수' 같은 제목 키워드가 있으면 건너뜀
                if pd.isna(car_no_raw) or any(x in str(car_no_raw) for x in ['번호', '댓수', '차량']):
                    continue

                # [필터링 2] 도착지 정보가 제목인 경우 건너뜀
                if any(x in str(ton_raw) for x in ['영업소', '톤수', '도착']):
                    continue

                raw_cars = str(car_no_raw).strip()
                car_list = re.split(r'[,/\s]+', raw_cars)

                for car in car_list:
                    car = car.strip()
                    if car:
                        all_data_list.append({
                            'region': sec['region'],
                            'ton': ton_raw,
                            'arrival': arrival_raw,
                            'car_no_4': car,
                            'source_type': source_type if pd.notna(source_type) else "-"
                        })
        except Exception as e:
            print(f"{sec['region']} 섹션 오류: {e}")
            continue

    if not all_data_list:
        return []

    # 1. DataFrame 변환
    final_df = pd.DataFrame(all_data_list)

    # 2. ffill 적용 (톤수와 도착지가 비어있는 경우 위 행의 값으로 채움)
    final_df[['ton', 'arrival']] = final_df[['ton', 'arrival']].ffill()

    # 3. nan 값을 "-"로 변경 (전처리)
    final_df = final_df.fillna("-")

    # 4. 데이터 타입 정리 (ton과 arrival에서 불필요한 공백 제거)
    final_df['ton'] = final_df['ton'].astype(str).str.strip()
    final_df['arrival'] = final_df['arrival'].astype(str).str.strip()

    return final_df.to_dict('records')


def match_price(row):
    try:
        full_text = str(row.get('car_no_4', ''))
        region = row.get('region', '')
        arrival = row.get('arrival', '')
        ton = row.get('ton', '')

        # 차량번호 4자리 숫자와 괄호 메모 분리
        match = re.match(r'^(\d+)(?:\((.*)\))?', full_text)
        pure_car_no = match.group(1) if match else full_text
        extra_word = match.group(2) if match else None

        # 1. 고정 기사 여부 (Driver 모델에 등록되어 있는지)
        is_fixed = Driver.objects.filter(short_number=pure_car_no).exists()

        # 2. 기본 단가 조회 (필드명은 모델에 맞춰 조정하세요: region, arrival, vehicle_type)
        price_obj = RouteRate.objects.filter(
            region=region,
            arrival=arrival,
            vehicle_type=ton,
            is_fixed_rate=is_fixed
        ).first()

        base_price = price_obj.price if price_obj else 0

        # 3. 할증 조회
        extra_price = 0
        if extra_word:
            surcharge_obj = Surcharge.objects.filter(word=extra_word).first()
            if surcharge_obj:
                extra_price = surcharge_obj.extra_price

        return base_price + extra_price
    except:
        return 0