import os
import json
import pandas as pd
from src.data_cleaner import COIMBATORE_LOCALITIES_KB

def export_assets():
    df = pd.read_csv('data/processed/coimbatore_cleaned.csv')
    sale_df = df[df['transaction_type'] == 'Sale']
    sale_rates = sale_df.groupby(['locality', 'property_type'])['price_per_sqft'].median().to_dict()
    sale_loc_rates = sale_df.groupby('locality')['price_per_sqft'].median().to_dict()
    sale_global_median = float(sale_df['price_per_sqft'].median())

    rent_df = df[df['transaction_type'].isin(['Rent', 'Lease'])]
    rent_rates = rent_df.groupby(['locality', 'property_type'])['price_per_sqft'].median().to_dict()
    rent_loc_rates = rent_df.groupby('locality')['price_per_sqft'].median().to_dict()
    rent_global_median = float(rent_df['price_per_sqft'].median())

    sale_lookup = {f'{k[0]}|{k[1]}': round(float(v), 2) for k, v in sale_rates.items()}
    rent_lookup = {f'{k[0]}|{k[1]}': round(float(v), 2) for k, v in rent_rates.items()}
    sale_loc_lookup = {k: round(float(v), 2) for k, v in sale_loc_rates.items()}
    rent_loc_lookup = {k: round(float(v), 2) for k, v in rent_loc_rates.items()}

    with open('models/model_metrics.json', 'r') as f:
        model_metrics = json.load(f)

    engine_data = {
        'version': '2.0.0',
        'city': 'Coimbatore',
        'dataset_size': len(df),
        'localities_kb': COIMBATORE_LOCALITIES_KB,
        'sale_rates': sale_lookup,
        'rent_rates': rent_lookup,
        'sale_loc_rates': sale_loc_lookup,
        'rent_loc_rates': rent_loc_lookup,
        'sale_global_median': sale_global_median,
        'rent_global_median': rent_global_median,
        'soil_multipliers': {
            'Red Loam': 1.00,
            'Black Cotton': 0.96,
            'Clayey Loam': 0.98,
            'Gravelly/Sandy': 1.02,
            'Hard Rock/Mixed': 1.04
        },
        'soil_descriptions': {
            'Red Loam': 'Prime Western/Northern Coimbatore red loam soil. Exceptional water drainage, high soil bearing capacity (200+ kN/m2), lower structural foundation costs, zero waterlogging, optimal for residential villas and farming.',
            'Black Cotton': 'Heavy clay with shrink-swell characteristics in Eastern plains (Sulur, Palladam, Karumathampatti). Requires under-reamed piles or raft foundations (+Rs.250-400/sqft cost). Highly fertile for crops.',
            'Clayey Loam': 'Central & waterbody basin soil (Ramanathapuram, Ukkadam, Singanallur). Moderate bearing capacity (150 kN/m2), standard footings recommended.',
            'Gravelly/Sandy': 'Hard rock-gravel subbase (Kovaipudur, Madukkarai, Chettipalayam). High foundation stability (300+ kN/m2), minimal foundation settlement risk.',
            'Hard Rock/Mixed': 'Granite & gneiss foothill base (Periyanaickenpalayam, Thudiyalur). Maximum structural load bearing for commercial and multi-story buildings.'
        },
        'age_depreciation': {
            '0': 1.00,
            '1-5': 0.94,
            '5-10': 0.86,
            '10-20': 0.74,
            '20+': 0.58
        },
        'road_proximity': {
            'main_road_commercial_premium': 0.18,
            'main_road_residential_premium': 0.05,
            'main_road_land_premium': 0.12,
            'interior_commercial_penalty_per_km': 0.035,
            'interior_residential_penalty_per_km': 0.018,
            'interior_land_penalty_per_km': 0.025,
            'max_penalty': 0.25
        },
        'model_metrics': model_metrics
    }

    for d in ['mobile_assets', 'coimbatore_property_val/assets']:
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, 'coimbatore_engine_data.json')
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(engine_data, f, indent=2)
        print(f'Successfully wrote {p}')

if __name__ == '__main__':
    export_assets()
