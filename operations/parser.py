import pandas as pd

from operations.models import Driver, RouteRate


def parse_logistics_excel(file_path):
    raw_df = pd.read_excel(file_path, header=9)

    sections = [
        {'ton': 'B', 'shop': 'C', 'count': 'D', 'car_no': 'F', 'source': 'I'},
        {'ton': 'K', 'shop': 'L', 'count': 'M', 'car_no': 'O', 'source': 'R'},
        {'ton': 'U', 'shop': 'V', 'count': 'W', 'car_no': 'Y', 'source': 'AB'},
        {'ton': 'AD', 'shop': 'AE', 'count': 'AF', 'car_no': 'AH', 'source': 'AK'}
    ]

    all_data_list = []

    for sec in sections:
        subset = raw_df[[sec['ton'], sec['shop'], sec['car_no'], sec['source']]]
        subset.columns = ['ton', 'arrival', 'car_no_4', 'source_type']

        subset = subset.dropna(subset=['car_no_4'])
        all_data_list.append(subset)

    subset[['ton', 'arrival', 'count']] = subset[['ton', 'arrival', 'count']].ffill()
    subset = subset.dropna(subset=['car_no_4'])
    return subset.to_dict('records')

def match_price(row):
    driver = Driver.objects.filter(short_number=row['car_no_4']).first()

    is_fixed = True if driver else False

    price_obj = RouteRate.objects.filter(
        arrival=row['arrival'],
        vehicle_type=row['ton'],
        is_fixed_rate=is_fixed
    ).first()

    return price_obj.price if price_obj else 0