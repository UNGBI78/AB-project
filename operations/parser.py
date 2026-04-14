import pandas as pd

from operations.models import Driver, RouteRate


def parse_logistics_excel(file_path):
    df = pd.read_excel(file_path)

    sections = [
        {'ton': 1, 'shop': 2, 'count': 3, 'car_no': 5, 'source': 8},
        {'ton': 10, 'shop': 11, 'count': 12, 'car_no': 14, 'source': 17},
        {'ton': 19, 'shop': 20, 'count': 21, 'car_no': 23, 'source': 26},
        {'ton': 28, 'shop': 29, 'count': 30, 'car_no': 32, 'source': 35}
    ]

    all_data_list = []

    for sec in sections:
        try:
            subset = pd.DataFrame({
                'ton': df.iloc[:, sec['ton']],
                'arrival': df.iloc[:, sec['shop']],
                'count': df.iloc[:, sec['count']],
                'car_no_4': df.iloc[:, sec['car_no']],
                'source_type': df.iloc[:, sec['source']]
            })

            subset[['ton', 'arrival', 'count']] = subset[['ton', 'arrival', 'count']].ffill()

            subset = subset.dropna(subset=['car_no_4'])

            subset = subset[subset['car_no_4'].astype(str).str.contains(r'\d')]

            all_data_list.append(subset)
        except Exception as e:
            print(f"섹션 파싱 중 오류 발생(무시가능): {e}")
            continue

    if not all_data_list:
        return []

    final_df = pd.concat(all_data_list, ignore_index=True)

    def clean_car_no(x):
        try:
            return str(int(float(x))).zfill(4)
        except:
            return str(x)

    final_df['car_no_4'] = final_df['car_no_4'].apply(clean_car_no)

    return final_df.to_dict('records')

def match_price(row):
    driver = Driver.objects.filter(short_number=str(row['car_no_4'])).first()

    is_fixed = True if driver else False

    price_obj = RouteRate.objects.filter(
        arrival=row['arrival'],
        vehicle_type=row['ton'],
        is_fixed_rate=is_fixed
    ).first()

    return price_obj.price if price_obj else 0