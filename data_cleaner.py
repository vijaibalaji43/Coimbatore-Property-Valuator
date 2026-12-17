import os
import re
import json
import numpy as np
import pandas as pd

# Comprehensive Coimbatore 80+ Micro-Markets Geo & Infrastructure Knowledge Base
COIMBATORE_LOCALITIES_KB = {
    "saravanampatti": {
        "display_name": "Saravanampatti",
        "zone": "North IT Corridor",
        "category": "IT & Tech Corridor",
        "lat": 11.0827, "lon": 76.9961,
        "soil_default": "Red Loam",
        "dist_airport_km": 11.2, "dist_railway_km": 11.5, "dist_gandhipuram_km": 9.5,
        "dist_it_hub_km": 0.8,
        "nearest_college": "Kumaraguru College of Technology (KCT)",
        "nearest_hospital": "Geethasree Hospital / KMCH Sulur Branch",
        "appreciation_catalysts": ["Metro Phase 1 Corridor", "CHIL SEZ IT Expansion", "Sathy Road 4-Laning"],
        "base_cagr_3yr": 12.5, "base_cagr_5yr": 11.0
    },
    "peelamedu": {
        "display_name": "Peelamedu",
        "zone": "East Central",
        "category": "Education & Commercial Hub",
        "lat": 11.0267, "lon": 77.0125,
        "soil_default": "Red Loam",
        "dist_airport_km": 2.5, "dist_railway_km": 6.8, "dist_gandhipuram_km": 5.2,
        "dist_it_hub_km": 1.2,
        "nearest_college": "PSG College of Technology & Medical College",
        "nearest_hospital": "PSG Hospitals / KMCH",
        "appreciation_catalysts": ["Coimbatore Metro Phase 1 Corridor", "Avinashi Road Elevated Expressway", "TIDEL Park Proximity"],
        "base_cagr_3yr": 11.8, "base_cagr_5yr": 10.2
    },
    "rs puram": {
        "display_name": "RS Puram",
        "zone": "West Central",
        "category": "Ultra-Prime Residential & Retail",
        "lat": 11.0089, "lon": 76.9489,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 13.5, "dist_railway_km": 3.2, "dist_gandhipuram_km": 4.1,
        "dist_it_hub_km": 11.0,
        "nearest_college": "Government College of Technology (GCT)",
        "nearest_hospital": "Ganga Hospital / Lotus Eye Hospital",
        "appreciation_catalysts": ["High Rental Yield Zone", "DB Road Commercial Hub", "Land Scarcity Premium"],
        "base_cagr_3yr": 9.5, "base_cagr_5yr": 8.5
    },
    "race course": {
        "display_name": "Race Course",
        "zone": "South Central",
        "category": "Ultra-Luxury Residential CBD",
        "lat": 11.0016, "lon": 76.9744,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 9.0, "dist_railway_km": 1.8, "dist_gandhipuram_km": 2.5,
        "dist_it_hub_km": 6.5,
        "nearest_college": "Government Arts College / CSI Bishop Appasamy",
        "nearest_hospital": "G. Kuppuswamy Naidu Memorial Hospital (GKNMH)",
        "appreciation_catalysts": ["Prime CBD Heritage Zone", "Smart City Walking Boulevard", "High Capital Liquidity"],
        "base_cagr_3yr": 9.2, "base_cagr_5yr": 8.2
    },
    "vadavalli": {
        "display_name": "Vadavalli",
        "zone": "West Foothills",
        "category": "Prime Residential Haven",
        "lat": 11.0250, "lon": 76.9030,
        "soil_default": "Red Loam",
        "dist_airport_km": 17.5, "dist_railway_km": 8.5, "dist_gandhipuram_km": 8.8,
        "dist_it_hub_km": 14.5,
        "nearest_college": "Bharathiar University & Anna University Regional Campus",
        "nearest_hospital": "Shanti Ashram Hospital / Ganga Hospital Outreach",
        "appreciation_catalysts": ["Western Ring Road Access", "Siruvani Water Belt", "Marudhamalai Scenic Foothills"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.5
    },
    "singanallur": {
        "display_name": "Singanallur",
        "zone": "East",
        "category": "Transit & Commercial Hub",
        "lat": 10.9997, "lon": 77.0267,
        "soil_default": "Black Cotton",
        "dist_airport_km": 5.8, "dist_railway_km": 7.0, "dist_gandhipuram_km": 7.5,
        "dist_it_hub_km": 3.8,
        "nearest_college": "PSG Arts & Science / Stanes School",
        "nearest_hospital": "ESI Medical College Hospital",
        "appreciation_catalysts": ["Trichy Road Flyover Corridor", "Singanallur Integrated Bus Terminal", "TIDEL Connectivity"],
        "base_cagr_3yr": 10.5, "base_cagr_5yr": 9.5
    },
    "kalapatti": {
        "display_name": "Kalapatti",
        "zone": "North East",
        "category": "Aerotropolis & IT Growth Zone",
        "lat": 11.0667, "lon": 77.0333,
        "soil_default": "Red Loam",
        "dist_airport_km": 3.5, "dist_railway_km": 12.0, "dist_gandhipuram_km": 10.5,
        "dist_it_hub_km": 2.2,
        "nearest_college": "Dr. NGP Arts and Science College",
        "nearest_hospital": "KMCH Avinashi Road",
        "appreciation_catalysts": ["Airport Expansion Project", "Solar & Tech Park", "Avinashi-Sathy Link Corridor"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "vilankurichi": {
        "display_name": "Vilankurichi",
        "zone": "North East",
        "category": "IT SEZ Corridor",
        "lat": 11.0550, "lon": 77.0080,
        "soil_default": "Red Loam",
        "dist_airport_km": 6.2, "dist_railway_km": 9.5, "dist_gandhipuram_km": 8.2,
        "dist_it_hub_km": 0.5,
        "nearest_college": "Cheran College / SNS College of Tech",
        "nearest_hospital": "PSG Hospitals",
        "appreciation_catalysts": ["ELCOT IT Park Phase 2", "Codissia Industrial Hub", "Tech Workforce Housing Surge"],
        "base_cagr_3yr": 13.0, "base_cagr_5yr": 11.5
    },
    "keeranatham": {
        "display_name": "Keeranatham",
        "zone": "North Outskirts",
        "category": "SEZ Tech Enclave",
        "lat": 11.1070, "lon": 77.0020,
        "soil_default": "Red Loam",
        "dist_airport_km": 13.5, "dist_railway_km": 14.0, "dist_gandhipuram_km": 12.5,
        "dist_it_hub_km": 1.0,
        "nearest_college": "SNS College of Engineering",
        "nearest_hospital": "Sri Ramakrishna Rural Health Centre",
        "appreciation_catalysts": ["CHIL SEZ Expansion (Cognizant/Bosch Campus)", "Affordable Gated Communities", "Sathy Bypass"],
        "base_cagr_3yr": 13.8, "base_cagr_5yr": 12.2
    },
    "neelambur": {
        "display_name": "Neelambur",
        "zone": "East Gateway",
        "category": "Industrial & Expressway Corridor",
        "lat": 11.0617, "lon": 77.0867,
        "soil_default": "Black Cotton",
        "dist_airport_km": 6.8, "dist_railway_km": 14.5, "dist_gandhipuram_km": 13.0,
        "dist_it_hub_km": 6.0,
        "nearest_college": "PSG Institute of Technology & Applied Research",
        "nearest_hospital": "Royal Care Super Speciality Hospital",
        "appreciation_catalysts": ["Avinashi Road Expressway Landing", "Salem-Coimbatore NH544 Junction", "Medical Valley Expansion"],
        "base_cagr_3yr": 14.0, "base_cagr_5yr": 12.5
    },
    "kovilpalayam": {
        "display_name": "Kovilpalayam",
        "zone": "North Gateway",
        "category": "Sathy Road Growth Corridor",
        "lat": 11.1350, "lon": 77.0420,
        "soil_default": "Red Loam",
        "dist_airport_km": 14.0, "dist_railway_km": 18.0, "dist_gandhipuram_km": 16.5,
        "dist_it_hub_km": 6.8,
        "nearest_college": "Info Institute of Engineering / PPG College",
        "nearest_hospital": "KMCH Kovilpalayam Clinic",
        "appreciation_catalysts": ["Sathy Road 4-Laning", "Industrial Warehousing Hub", "High Land Footprint ROI"],
        "base_cagr_3yr": 13.2, "base_cagr_5yr": 11.8
    },
    "saibaba colony": {
        "display_name": "Saibaba Colony",
        "zone": "North Central",
        "category": "Established Prime Residential",
        "lat": 11.0267, "lon": 76.9472,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 12.0, "dist_railway_km": 4.8, "dist_gandhipuram_km": 3.8,
        "dist_it_hub_km": 8.5,
        "nearest_college": "Tamil Nadu Agricultural University (TNAU)",
        "nearest_hospital": "Ganga Hospital / Sri Ramakrishna Hospital",
        "appreciation_catalysts": ["NSR Road Retail Corridor", "Mettupalayam Road Flyover", "Zero Vacancy Rental Market"],
        "base_cagr_3yr": 9.8, "base_cagr_5yr": 8.8
    },
    "thudiyalur": {
        "display_name": "Thudiyalur",
        "zone": "North Mettupalayam Road",
        "category": "High-Growth Residential & Commercial",
        "lat": 11.0772, "lon": 76.9378,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 15.5, "dist_railway_km": 9.8, "dist_gandhipuram_km": 8.5,
        "dist_it_hub_km": 10.5,
        "nearest_college": "Sri Ramakrishna Mission Vidyalaya",
        "nearest_hospital": "VGM Hospital / Thudiyalur Health Centre",
        "appreciation_catalysts": ["Western Ring Road Stage 2", "Mettupalayam Elevated Road", "Railway Station Upgrade"],
        "base_cagr_3yr": 12.2, "base_cagr_5yr": 10.8
    },
    "periyanaickenpalayam": {
        "display_name": "Periyanaickenpalayam",
        "zone": "North Foothills",
        "category": "Suburban Industrial & Residential",
        "lat": 11.1444, "lon": 76.9356,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 21.0, "dist_railway_km": 16.5, "dist_gandhipuram_km": 15.0,
        "dist_it_hub_km": 16.0,
        "nearest_college": "Ramakrishna Mission Vidyalaya Arts & Science",
        "nearest_hospital": "Pioneer Hospital",
        "appreciation_catalysts": ["Completed 4-Lane Flyover", "Western Ring Road Terminus", "L&T Heavy Engineering Expansion"],
        "base_cagr_3yr": 11.5, "base_cagr_5yr": 10.2
    },
    "sulur": {
        "display_name": "Sulur",
        "zone": "East Outskirts",
        "category": "Defense & Logistics Corridor",
        "lat": 11.0267, "lon": 77.1267,
        "soil_default": "Black Cotton",
        "dist_airport_km": 10.5, "dist_railway_km": 18.0, "dist_gandhipuram_km": 18.5,
        "dist_it_hub_km": 11.5,
        "nearest_college": "RVS College of Arts and Science & Engineering",
        "nearest_hospital": "Sulur Government Hospital / RVS Hospital",
        "appreciation_catalysts": ["Tamil Nadu Defense Industrial Corridor", "Sulur Air Base Aeropark", "L&T Bypass Logistics Corridor"],
        "base_cagr_3yr": 14.5, "base_cagr_5yr": 13.0
    },
    "kovaipudur": {
        "display_name": "Kovaipudur",
        "zone": "South West Foothills",
        "category": "Little Ooty Residential Haven",
        "lat": 10.9333, "lon": 76.9333,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 20.0, "dist_railway_km": 9.5, "dist_gandhipuram_km": 11.5,
        "dist_it_hub_km": 17.0,
        "nearest_college": "Sri Krishna College of Engineering & Technology",
        "nearest_hospital": "Kovaipudur Children's & General Hospital",
        "appreciation_catalysts": ["Western Ring Road Stage 1 Junction", "Cool Microclimate Retirement Hub", "Gated Villa Living Boom"],
        "base_cagr_3yr": 11.8, "base_cagr_5yr": 10.5
    },
    "ganapathy": {
        "display_name": "Ganapathy",
        "zone": "North Central",
        "category": "Dense Commercial & Residential",
        "lat": 11.0383, "lon": 76.9772,
        "soil_default": "Red Loam",
        "dist_airport_km": 9.5, "dist_railway_km": 5.5, "dist_gandhipuram_km": 3.2,
        "dist_it_hub_km": 4.8,
        "nearest_college": "CMS College of Science & Commerce",
        "nearest_hospital": "Sankara Eye Hospital / Ramakrishna Hospital",
        "appreciation_catalysts": ["Sathy Road Arterial Flyover", "Prozone Mall Proximity", "Central Commercial Footfall"],
        "base_cagr_3yr": 10.8, "base_cagr_5yr": 9.6
    },
    "ramanathapuram": {
        "display_name": "Ramanathapuram",
        "zone": "South Central",
        "category": "Prime Trichy Road CBD",
        "lat": 10.9933, "lon": 76.9883,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 8.2, "dist_railway_km": 3.8, "dist_gandhipuram_km": 4.5,
        "dist_it_hub_km": 5.2,
        "nearest_college": "St. Michaels / Nirmala College for Women",
        "nearest_hospital": "Child Trust Hospital / GEM Hospital",
        "appreciation_catalysts": ["Trichy Road 3.1km Flyover", "High Rental Demand Corridor", "Commercial Office Conversion"],
        "base_cagr_3yr": 10.2, "base_cagr_5yr": 9.2
    },
    "kuniyamuthur": {
        "display_name": "Kuniyamuthur",
        "zone": "South West",
        "category": "Educational & Suburban Hub",
        "lat": 10.9550, "lon": 76.9583,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 16.5, "dist_railway_km": 6.2, "dist_gandhipuram_km": 8.0,
        "dist_it_hub_km": 13.5,
        "nearest_college": "Sri Krishna Arts & Science / VLB Trust Colleges",
        "nearest_hospital": "Abirami Hospital / KGM Hospital",
        "appreciation_catalysts": ["Palakkad Main Road 4-Laning", "Western Ring Road Connectivity", "Student & Faculty Rental Demand"],
        "base_cagr_3yr": 11.2, "base_cagr_5yr": 10.0
    },
    "karumathampatti": {
        "display_name": "Karumathampatti",
        "zone": "East Outskirts",
        "category": "Textile & Industrial NH544 Hub",
        "lat": 11.1117, "lon": 77.1817,
        "soil_default": "Black Cotton",
        "dist_airport_km": 17.0, "dist_railway_km": 26.0, "dist_gandhipuram_km": 25.0,
        "dist_it_hub_km": 16.5,
        "nearest_college": "Jansons Institute of Technology",
        "nearest_hospital": "Government Hospital Karumathampatti",
        "appreciation_catalysts": ["Coimbatore-Salem NH544 Logistics Growth", "Industrial Textile & Foundry Parks", "High Outskirt Land ROI"],
        "base_cagr_3yr": 14.8, "base_cagr_5yr": 13.2
    },
    "madukkarai": {
        "display_name": "Madukkarai",
        "zone": "South Gateway",
        "category": "Industrial & Ring Road Hub",
        "lat": 10.9000, "lon": 76.9667,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 21.0, "dist_railway_km": 12.0, "dist_gandhipuram_km": 14.0,
        "dist_it_hub_km": 17.0,
        "nearest_college": "ACC Cement Tech Institute / Karpagam Academy",
        "nearest_hospital": "Madukkarai Taluk Hospital",
        "appreciation_catalysts": ["Western Ring Road Starting Node", "Kochi-Salem NH544 Junction", "Industrial Logistics Warehousing"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "gandhipuram": {
        "display_name": "Gandhipuram",
        "zone": "Central CBD",
        "category": "Commercial & Transit Capital",
        "lat": 11.0167, "lon": 76.9667,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 9.5, "dist_railway_km": 2.5, "dist_gandhipuram_km": 0.1,
        "dist_it_hub_km": 6.0,
        "nearest_college": "PSG Arts / CSI Bishop Appasamy",
        "nearest_hospital": "Sri Ramakrishna Hospital / KMCH City Center",
        "appreciation_catalysts": ["Cross Cut Road Retail Hub", "Two-Tier Gandhipuram Flyover", "Zero Vacancy Commercial Lease"],
        "base_cagr_3yr": 8.8, "base_cagr_5yr": 7.8
    },
    "chinnavedampatti": {
        "display_name": "Chinnavedampatti",
        "zone": "North IT Belt",
        "category": "IT Residential Enclave",
        "lat": 11.0667, "lon": 76.9833,
        "soil_default": "Red Loam",
        "dist_airport_km": 10.5, "dist_railway_km": 9.2, "dist_gandhipuram_km": 7.5,
        "dist_it_hub_km": 1.5,
        "nearest_college": "KCT Tech Park Campus",
        "nearest_hospital": "Vimal Jyothi Hospital",
        "appreciation_catalysts": ["CHIL SEZ Spillover Demand", "New Gated Apartment Communities", "Direct Sathy Road Link"],
        "base_cagr_3yr": 12.5, "base_cagr_5yr": 11.2
    },
    "kaniyur": {
        "display_name": "Kaniyur",
        "zone": "East Outskirts",
        "category": "Tollway & Logistics Zone",
        "lat": 11.0850, "lon": 77.1350,
        "soil_default": "Black Cotton",
        "dist_airport_km": 12.0, "dist_railway_km": 21.0, "dist_gandhipuram_km": 20.0,
        "dist_it_hub_km": 11.0,
        "nearest_college": "Park College of Engineering and Technology",
        "nearest_hospital": "Royal Care Outreach",
        "appreciation_catalysts": ["Kaniyur Toll Plaza Industrial Hub", "NH544 High Speed Access", "Plot & Warehouse Appreciation"],
        "base_cagr_3yr": 14.0, "base_cagr_5yr": 12.5
    },
    "arasur": {
        "display_name": "Arasur",
        "zone": "East Corridor",
        "category": "Engineering & Logistics Hub",
        "lat": 11.0500, "lon": 77.1100,
        "soil_default": "Black Cotton",
        "dist_airport_km": 9.0, "dist_railway_km": 17.5, "dist_gandhipuram_km": 16.5,
        "dist_it_hub_km": 8.5,
        "nearest_college": "KPR Institute of Engineering and Technology",
        "nearest_hospital": "Arasur Health Clinic",
        "appreciation_catalysts": ["KPR Educational & Textile Hub", "NH544 Frontage Growth", "Suburban Villa Communities"],
        "base_cagr_3yr": 13.8, "base_cagr_5yr": 12.4
    },
    "goldwins": {
        "display_name": "Goldwins",
        "zone": "East Avinashi Road",
        "category": "Prime Airport Corridor",
        "lat": 11.0450, "lon": 77.0450,
        "soil_default": "Red Loam",
        "dist_airport_km": 2.0, "dist_railway_km": 9.2, "dist_gandhipuram_km": 8.0,
        "dist_it_hub_km": 2.5,
        "nearest_college": "Coimbatore Medical College (CMC) / GRD College",
        "nearest_hospital": "KMCH Main Campus",
        "appreciation_catalysts": ["Avinashi Road Elevated Expressway Exit", "International Airport Frontage", "High Commercial Demand"],
        "base_cagr_3yr": 12.8, "base_cagr_5yr": 11.2
    },
    "koundampalayam": {
        "display_name": "Koundampalayam",
        "zone": "North Mettupalayam Road",
        "category": "Flyover & Urban Residential",
        "lat": 11.0450, "lon": 76.9400,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 13.0, "dist_railway_km": 6.5, "dist_gandhipuram_km": 5.2,
        "dist_it_hub_km": 8.5,
        "nearest_college": "Kongunadu Arts and Science College",
        "nearest_hospital": "Ganga Hospital Proximity",
        "appreciation_catalysts": ["Operational 1km 4-Lane Flyover", "Direct Mettupalayam Highway Access", "High Rental Absorption"],
        "base_cagr_3yr": 11.0, "base_cagr_5yr": 9.8
    },
    "thennampalayam": {
        "display_name": "Thennampalayam",
        "zone": "East Corridor",
        "category": "Annur-Avinashi Cross Corridor",
        "lat": 11.0750, "lon": 77.1150,
        "soil_default": "Black Cotton",
        "dist_airport_km": 10.8, "dist_railway_km": 19.5, "dist_gandhipuram_km": 18.0,
        "dist_it_hub_km": 9.8,
        "nearest_college": "Suguna Institute / KPR Tech",
        "nearest_hospital": "KMCH Rural Center",
        "appreciation_catalysts": ["Annur Industrial Corridor Junction", "Gated Villa Layouts Boom", "Bypass Connectivity"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "sungam": {
        "display_name": "Sungam",
        "zone": "South Central",
        "category": "Trichy Road Core Bypass",
        "lat": 10.9950, "lon": 76.9750,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 8.5, "dist_railway_km": 2.2, "dist_gandhipuram_km": 3.0,
        "dist_it_hub_km": 6.0,
        "nearest_college": "Carmel Garden / CSI Bishop Appasamy",
        "nearest_hospital": "Coimbatore Child Trust Hospital",
        "appreciation_catalysts": ["Sungam Bypass Junction to Ukkadam", "Valankulam Lake Promenade", "Central Commercial Value"],
        "base_cagr_3yr": 10.0, "base_cagr_5yr": 9.0
    },
    "edayarpalayam": {
        "display_name": "Edayarpalayam",
        "zone": "West Suburbs",
        "category": "Suburban Residential Corridor",
        "lat": 11.0350, "lon": 76.9200,
        "soil_default": "Red Loam",
        "dist_airport_km": 15.5, "dist_railway_km": 7.0, "dist_gandhipuram_km": 6.8,
        "dist_it_hub_km": 12.0,
        "nearest_college": "Avinashilingam University Campus",
        "nearest_hospital": "Sri Balaji Hospital",
        "appreciation_catalysts": ["Thadagam-Vadavalli Connecting Road", "Western Ring Road Access", "Siruvani Water Pipeline"],
        "base_cagr_3yr": 11.5, "base_cagr_5yr": 10.2
    },
    "ondipudur": {
        "display_name": "Ondipudur",
        "zone": "East Trichy Road",
        "category": "Transit & Residential Hub",
        "lat": 10.9983, "lon": 77.0517,
        "soil_default": "Black Cotton",
        "dist_airport_km": 5.2, "dist_railway_km": 9.5, "dist_gandhipuram_km": 9.8,
        "dist_it_hub_km": 4.5,
        "nearest_college": "St. Joseph's Industrial Training / PSG Tech",
        "nearest_hospital": "Shanthi Social Services Medical Center",
        "appreciation_catalysts": ["Ondipudur Flyover & Bus Depot", "Shanthi Social Services Proximity", "Affordable Plot Capitalization"],
        "base_cagr_3yr": 11.2, "base_cagr_5yr": 10.0
    },
    "pappampatti": {
        "display_name": "Pappampatti",
        "zone": "South East Outskirts",
        "category": "Industrial & Farm Land Zone",
        "lat": 10.9650, "lon": 77.0950,
        "soil_default": "Black Cotton",
        "dist_airport_km": 11.5, "dist_railway_km": 17.5, "dist_gandhipuram_km": 17.0,
        "dist_it_hub_km": 10.5,
        "nearest_college": "Rathinam College (Outreach) / RVS",
        "nearest_hospital": "Pappampatti Primary Health Centre",
        "appreciation_catalysts": ["Pappampatti Pirivu Industrial Growth", "Farmland to Layout Conversion", "High Area Scalability"],
        "base_cagr_3yr": 14.2, "base_cagr_5yr": 12.8
    },
    "vellanaipatti": {
        "display_name": "Vellanaipatti",
        "zone": "North East Outskirts",
        "category": "IT Outskirts & Agricultural Belt",
        "lat": 11.0950, "lon": 77.0500,
        "soil_default": "Red Loam",
        "dist_airport_km": 7.5, "dist_railway_km": 16.5, "dist_gandhipuram_km": 14.5,
        "dist_it_hub_km": 4.2,
        "nearest_college": "SNS College of Technology",
        "nearest_hospital": "KMCH Outreach Clinic",
        "appreciation_catalysts": ["Kalapatti-Vellanaipatti Link Road", "IT SEZ Workforce Gated Plots", "Airport North Runway Growth"],
        "base_cagr_3yr": 13.8, "base_cagr_5yr": 12.2
    },
    "nava india": {
        "display_name": "Nava India",
        "zone": "East Central Avinashi Road",
        "category": "Prime Educational & Commercial",
        "lat": 11.0200, "lon": 76.9950,
        "soil_default": "Red Loam",
        "dist_airport_km": 5.0, "dist_railway_km": 4.5, "dist_gandhipuram_km": 3.5,
        "dist_it_hub_km": 3.5,
        "nearest_college": "SNR Sons College / Sri Ramakrishna Dental College",
        "nearest_hospital": "Sri Ramakrishna Hospital Main Campus",
        "appreciation_catalysts": ["Metro Phase 1 Corridor Station", "Avinashi Road Elevated Corridor", "Top Educational Hub Rental Demand"],
        "base_cagr_3yr": 11.5, "base_cagr_5yr": 10.0
    },
    "somanur": {
        "display_name": "Somanur",
        "zone": "Far East Industrial",
        "category": "Textile & Railway Suburb",
        "lat": 11.0850, "lon": 77.2000,
        "soil_default": "Black Cotton",
        "dist_airport_km": 19.5, "dist_railway_km": 28.5, "dist_gandhipuram_km": 27.5,
        "dist_it_hub_km": 18.5,
        "nearest_college": "Jansons Institute",
        "nearest_hospital": "Somanur Primary Health Centre",
        "appreciation_catalysts": ["Somanur Railway Station Connectivity", "Powerloom Industrial Base", "Affordable Farmland ROI"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "chinniyampalayam": {
        "display_name": "Chinniyampalayam",
        "zone": "East Avinashi Road",
        "category": "Airport Gateway Commercial",
        "lat": 11.0500, "lon": 77.0650,
        "soil_default": "Red Loam",
        "dist_airport_km": 1.2, "dist_railway_km": 11.5, "dist_gandhipuram_km": 10.0,
        "dist_it_hub_km": 4.0,
        "nearest_college": "Coimbatore Institute of Engineering and Tech",
        "nearest_hospital": "KMCH Avinashi Road",
        "appreciation_catalysts": ["Coimbatore Airport Main Entry Gate", "Avinashi Road Expressway Ramps", "Hotels & Commercial Warehouses"],
        "base_cagr_3yr": 13.2, "base_cagr_5yr": 11.8
    },
    "annur": {
        "display_name": "Annur",
        "zone": "North Outskirts",
        "category": "Mega Industrial Park Corridor",
        "lat": 11.2333, "lon": 77.1333,
        "soil_default": "Red Loam",
        "dist_airport_km": 24.0, "dist_railway_km": 32.0, "dist_gandhipuram_km": 29.0,
        "dist_it_hub_km": 19.0,
        "nearest_college": "PPG Institute of Technology",
        "nearest_hospital": "Annur Government Hospital",
        "appreciation_catalysts": ["SIPCOT Industrial Park Annur (500+ Acres)", "Coimbatore-Mysore State Highway 4-Laning", "Industrial Land Boom"],
        "base_cagr_3yr": 16.0, "base_cagr_5yr": 14.5
    },
    "mylampatti": {
        "display_name": "Mylampatti",
        "zone": "East Aerotropolis",
        "category": "Airport Expansion Residential",
        "lat": 11.0650, "lon": 77.0600,
        "soil_default": "Red Loam",
        "dist_airport_km": 2.8, "dist_railway_km": 13.0, "dist_gandhipuram_km": 11.5,
        "dist_it_hub_km": 3.8,
        "nearest_college": "CIT Outreach / GRD Institute",
        "nearest_hospital": "KMCH",
        "appreciation_catalysts": ["Airport Runway Expansion Boundary", "Kalapatti-Avinashi Road Link", "Premium Gated Villas"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "bk pudur": {
        "display_name": "BK Pudur",
        "zone": "South West Suburbs",
        "category": "Educational Corridor Suburb",
        "lat": 10.9600, "lon": 76.9450,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 17.5, "dist_railway_km": 7.5, "dist_gandhipuram_km": 9.2,
        "dist_it_hub_km": 14.5,
        "nearest_college": "Sri Krishna Arts & Science College",
        "nearest_hospital": "Kuniyamuthur Health Center",
        "appreciation_catalysts": ["Kovaipudur-Kuniyamuthur Link Road", "Student Rental Housing Surge", "Western Ring Road Phase 1"],
        "base_cagr_3yr": 11.8, "base_cagr_5yr": 10.4
    },
    "town hall": {
        "display_name": "Town Hall",
        "zone": "Historic CBD",
        "category": "Commercial Heritage Hub",
        "lat": 10.9980, "lon": 76.9630,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 10.5, "dist_railway_km": 0.8, "dist_gandhipuram_km": 2.8,
        "dist_it_hub_km": 8.0,
        "nearest_college": "Government Arts College",
        "nearest_hospital": "Coimbatore Medical College Hospital (CMCH)",
        "appreciation_catalysts": ["Coimbatore Junction Proximity", "Clock Tower Smart Commercial Renovation", "High Footfall Retail Rentals"],
        "base_cagr_3yr": 8.5, "base_cagr_5yr": 7.5
    },
    "sihs colony": {
        "display_name": "SIHS Colony",
        "zone": "East Aerotropolis",
        "category": "Airport Fringe Residential",
        "lat": 11.0250, "lon": 77.0400,
        "soil_default": "Red Loam",
        "dist_airport_km": 3.0, "dist_railway_km": 8.5, "dist_gandhipuram_km": 7.8,
        "dist_it_hub_km": 2.2,
        "nearest_college": "PSG Institute of Medical Sciences",
        "nearest_hospital": "KMCH City Hospital",
        "appreciation_catalysts": ["Airport Runway Overbridge Project", "TIDEL Park Direct Access", "High Rental Occupancy"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.6
    },
    "selvapuram": {
        "display_name": "Selvapuram",
        "zone": "West City",
        "category": "Perur Main Road Commercial",
        "lat": 10.9850, "lon": 76.9450,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 13.0, "dist_railway_km": 3.5, "dist_gandhipuram_km": 5.5,
        "dist_it_hub_km": 9.5,
        "nearest_college": "Perur Tamil College",
        "nearest_hospital": "Muthus Hospital",
        "appreciation_catalysts": ["Perur Main Road 4-Laning", "Perur Lake Restoration Promenade", "Near Town Hall Commercial Liquidity"],
        "base_cagr_3yr": 10.0, "base_cagr_5yr": 8.9
    },
    "kavundampalayam": {
        "display_name": "Kavundampalayam",
        "zone": "North Mettupalayam Road",
        "category": "Urban Connecting Hub",
        "lat": 11.0450, "lon": 76.9400,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 13.0, "dist_railway_km": 6.5, "dist_gandhipuram_km": 5.2,
        "dist_it_hub_km": 8.5,
        "nearest_college": "Kongunadu Arts and Science College",
        "nearest_hospital": "Ganga Hospital",
        "appreciation_catalysts": ["Kavundampalayam Flyover Corridor", "Mettupalayam Highway Frontage", "Affordable Apartment Housing"],
        "base_cagr_3yr": 11.0, "base_cagr_5yr": 9.8
    },
    "sowripalayam": {
        "display_name": "Sowripalayam",
        "zone": "East Central",
        "category": "Central IT & Residential Hub",
        "lat": 11.0083, "lon": 77.0117,
        "soil_default": "Red Loam",
        "dist_airport_km": 4.8, "dist_railway_km": 5.5, "dist_gandhipuram_km": 4.8,
        "dist_it_hub_km": 1.5,
        "nearest_college": "PSG College of Technology",
        "nearest_hospital": "PSG Hospitals",
        "appreciation_catalysts": ["Walkable to TIDEL Park Coimbatore", "Ramanathapuram-Peelamedu Link", "Exceptional Rental Yields"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.5
    },
    "perur": {
        "display_name": "Perur",
        "zone": "West Heritage",
        "category": "Temple Town & Green Belt",
        "lat": 10.9700, "lon": 76.9200,
        "soil_default": "Alluvial/Clay",
        "dist_airport_km": 16.0, "dist_railway_km": 6.5, "dist_gandhipuram_km": 7.8,
        "dist_it_hub_km": 13.0,
        "nearest_college": "Perur Tamil College / Bharathiar Univ",
        "nearest_hospital": "Government Primary Health Center Perur",
        "appreciation_catalysts": ["Western Ring Road Perur Interchange", "Siruvani River Valley Greenery", "High Demand for Independent Villas"],
        "base_cagr_3yr": 11.5, "base_cagr_5yr": 10.2
    },
    "ukkadam": {
        "display_name": "Ukkadam",
        "zone": "South Central Hub",
        "category": "Major Transit & Commercial",
        "lat": 10.9880, "lon": 76.9600,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 11.5, "dist_railway_km": 1.8, "dist_gandhipuram_km": 3.8,
        "dist_it_hub_km": 8.0,
        "nearest_college": "CSI Bishop Appasamy / Govt Arts",
        "nearest_hospital": "Coimbatore Medical College Hospital",
        "appreciation_catalysts": ["Ukkadam-Aathupalam 3.8km Elevated Flyover", "Ukkadam Lake Eco-Park Promenade", "Coimbatore Metro Phase 1 Hub"],
        "base_cagr_3yr": 10.5, "base_cagr_5yr": 9.2
    },
    "thondamuthur": {
        "display_name": "Thondamuthur",
        "zone": "West Farmlands",
        "category": "Agri-Tourism & Gated Estates",
        "lat": 10.9950, "lon": 76.8350,
        "soil_default": "Red Loam",
        "dist_airport_km": 24.5, "dist_railway_km": 15.5, "dist_gandhipuram_km": 16.0,
        "dist_it_hub_km": 21.0,
        "nearest_college": "Bharathiar University Extension",
        "nearest_hospital": "Thondamuthur Government Hospital",
        "appreciation_catalysts": ["Western Ghats Eco-Tourism Corridor", "Siruvani Water Basin Agriculture", "Luxury Farmhouse & Villa Plots"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "chettipalayam": {
        "display_name": "Chettipalayam",
        "zone": "South Outskirts",
        "category": "Sports & Expressway Suburb",
        "lat": 10.8950, "lon": 77.0450,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 17.0, "dist_railway_km": 15.0, "dist_gandhipuram_km": 16.0,
        "dist_it_hub_km": 13.5,
        "nearest_college": "Kari Motor Speedway Tech Academy / Rathinam",
        "nearest_hospital": "Chettipalayam Health Center",
        "appreciation_catalysts": ["Kari Motor Speedway International Circuit", "Coimbatore Eastern Bypass Link", "Affordable Plot Capital Appreciation"],
        "base_cagr_3yr": 13.8, "base_cagr_5yr": 12.4
    },
    "malumichampatti": {
        "display_name": "Malumichampatti",
        "zone": "South Pollachi Road",
        "category": "Educational & Industrial Belt",
        "lat": 10.9050, "lon": 76.9950,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 16.5, "dist_railway_km": 11.5, "dist_gandhipuram_km": 13.0,
        "dist_it_hub_km": 12.5,
        "nearest_college": "Karpagam Academy of Higher Education (Deemed Univ)",
        "nearest_hospital": "Karpagam Medical College Hospital",
        "appreciation_catalysts": ["Pollachi Road 4-Lane Expressway", "Karpagam University Workforce Demand", "SIDCO Industrial Cluster Expansion"],
        "base_cagr_3yr": 12.8, "base_cagr_5yr": 11.4
    },
    "eachanari": {
        "display_name": "Eachanari",
        "zone": "South Pollachi Road",
        "category": "Industrial SIDCO & Temple Hub",
        "lat": 10.9300, "lon": 76.9800,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 14.5, "dist_railway_km": 8.2, "dist_gandhipuram_km": 10.0,
        "dist_it_hub_km": 10.5,
        "nearest_college": "Rathinam College of Arts & Science / Karpagam",
        "nearest_hospital": "Rathinam Health Center / Sundarapuram Clinic",
        "appreciation_catalysts": ["Rathinam TechZone IT SEZ Expansion", "Pollachi 4-Lane Highway Frontage", "Eachanari Vinayagar Temple Commercial Zone"],
        "base_cagr_3yr": 12.2, "base_cagr_5yr": 10.8
    },
    "kurichi": {
        "display_name": "Kurichi",
        "zone": "South Suburbs",
        "category": "SIDCO Industrial & Residential",
        "lat": 10.9500, "lon": 76.9750,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 13.5, "dist_railway_km": 6.0, "dist_gandhipuram_km": 8.0,
        "dist_it_hub_km": 9.5,
        "nearest_college": "Karpagam Institute",
        "nearest_hospital": "Kurichi ESI Hospital",
        "appreciation_catalysts": ["SIDCO Industrial Estate Demand", "Kurichi Lake Eco Restoration", "High Manufacturing Workforce Rentals"],
        "base_cagr_3yr": 11.0, "base_cagr_5yr": 9.8
    },
    "sundarapuram": {
        "display_name": "Sundarapuram",
        "zone": "South Suburbs",
        "category": "High Density Commercial & Residential",
        "lat": 10.9400, "lon": 76.9750,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 14.0, "dist_railway_km": 7.0, "dist_gandhipuram_km": 9.0,
        "dist_it_hub_km": 10.0,
        "nearest_college": "Rathinam Tech Campus",
        "nearest_hospital": "Sundarapuram Private Hospital",
        "appreciation_catalysts": ["Pollachi Highway Commercial Corridor", "Madukkarai Market Road Connectivity", "Active Rental Inflow"],
        "base_cagr_3yr": 11.2, "base_cagr_5yr": 10.0
    },
    "podanur": {
        "display_name": "Podanur",
        "zone": "South Railway Hub",
        "category": "Railway Junction Suburb",
        "lat": 10.9650, "lon": 76.9950,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 11.5, "dist_railway_km": 5.0, "dist_gandhipuram_km": 7.5,
        "dist_it_hub_km": 8.5,
        "nearest_college": "Podanur Arts & Science College",
        "nearest_hospital": "Railway Divisional Hospital Podanur",
        "appreciation_catalysts": ["Podanur Railway Junction Redevelopment", "Coimbatore Metro Phase 1 Terminal Node", "Affordable Residential Plots"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.8
    },
    "vellalore": {
        "display_name": "Vellalore",
        "zone": "South East",
        "category": "Integrated Transit Corridor",
        "lat": 10.9700, "lon": 77.0300,
        "soil_default": "Black Cotton",
        "dist_airport_km": 8.5, "dist_railway_km": 8.0, "dist_gandhipuram_km": 9.5,
        "dist_it_hub_km": 6.5,
        "nearest_college": "PSG Tech Outreach",
        "nearest_hospital": "Singanallur ESI Hospital Proximity",
        "appreciation_catalysts": ["Vellalore Integrated Bus Terminus Master Plan", "Coimbatore Eastern Ring Road", "High Land Capital Multiplier"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "irugur": {
        "display_name": "Irugur",
        "zone": "East Industrial",
        "category": "Railway Freight & Industrial Suburb",
        "lat": 11.0150, "lon": 77.0650,
        "soil_default": "Black Cotton",
        "dist_airport_km": 4.5, "dist_railway_km": 11.0, "dist_gandhipuram_km": 10.5,
        "dist_it_hub_km": 4.5,
        "nearest_college": "CIT Tech Campus",
        "nearest_hospital": "Shanthi Social Services",
        "appreciation_catalysts": ["Irugur Railway Junction Container Freight Hub", "L&T Bypass Proximity", "Affordable Gated Plots"],
        "base_cagr_3yr": 12.5, "base_cagr_5yr": 11.0
    },
    "karamadai": {
        "display_name": "Karamadai",
        "zone": "North Outskirts",
        "category": "Ooty Foothills Gateway",
        "lat": 11.2400, "lon": 76.9600,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 31.0, "dist_railway_km": 27.0, "dist_gandhipuram_km": 26.0,
        "dist_it_hub_km": 25.0,
        "nearest_college": "United Institute of Technology",
        "nearest_hospital": "Karamadai Taluk Hospital",
        "appreciation_catalysts": ["Coimbatore-Ooty Highway 4-Laning", "Scenic Hill Climate Holiday Homes", "Retirement Community Growth"],
        "base_cagr_3yr": 13.0, "base_cagr_5yr": 11.8
    },
    "kinathukadavu": {
        "display_name": "Kinathukadavu",
        "zone": "Far South Corridor",
        "category": "Pollachi Highway Gateway",
        "lat": 10.8200, "lon": 77.0200,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 27.0, "dist_railway_km": 22.0, "dist_gandhipuram_km": 23.5,
        "dist_it_hub_km": 21.0,
        "nearest_college": "Akshaya College of Engineering & Technology",
        "nearest_hospital": "Kinathukadavu Upgraded Primary Health Center",
        "appreciation_catalysts": ["Coimbatore-Pollachi 4-Lane Tollway", "Railway Station Gauge Conversion", "Agricultural Estate Subdivisions"],
        "base_cagr_3yr": 13.8, "base_cagr_5yr": 12.2
    },
    "alandurai": {
        "display_name": "Alandurai",
        "zone": "West Siruvani Belt",
        "category": "Siruvani River Farmland",
        "lat": 10.9500, "lon": 76.8100,
        "soil_default": "Red Loam",
        "dist_airport_km": 28.0, "dist_railway_km": 19.5, "dist_gandhipuram_km": 20.0,
        "dist_it_hub_km": 24.0,
        "nearest_college": "Karunya Institute of Technology and Sciences",
        "nearest_hospital": "Karunya Rural Hospital",
        "appreciation_catalysts": ["Siruvani Road Widening", "Farmstay & Eco-Resort Investments", "High Organic Soil Fertility"],
        "base_cagr_3yr": 13.0, "base_cagr_5yr": 11.5
    },
    "karunya nagar": {
        "display_name": "Karunya Nagar",
        "zone": "Far West Foothills",
        "category": "University Town & Eco Valley",
        "lat": 10.9350, "lon": 76.7450,
        "soil_default": "Red Loam",
        "dist_airport_km": 34.0, "dist_railway_km": 26.0, "dist_gandhipuram_km": 27.0,
        "dist_it_hub_km": 30.0,
        "nearest_college": "Karunya University Campus",
        "nearest_hospital": "SEESHA Karunya Hospital",
        "appreciation_catalysts": ["Siruvani Water Catchment Foothills", "Institutional Rental Demands", "High Greenery Index"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.8
    },
    "nggo colony": {
        "display_name": "NGGO Colony",
        "zone": "North Mettupalayam Road",
        "category": "Premium Residential Suburb",
        "lat": 11.0950, "lon": 76.9350,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 17.5, "dist_railway_km": 11.5, "dist_gandhipuram_km": 10.2,
        "dist_it_hub_km": 12.0,
        "nearest_college": "Ramakrishna Vidyalaya Polytechnic",
        "nearest_hospital": "Karpagam Health Centre",
        "appreciation_catalysts": ["Western Ring Road Interchange", "Planned Suburban Layouts", "Zero Waterlogging Red/Gravel Soil"],
        "base_cagr_3yr": 11.8, "base_cagr_5yr": 10.5
    },
    "nehru nagar west": {
        "display_name": "Nehru Nagar West",
        "zone": "East Avinashi Road",
        "category": "Airport VIP Residential",
        "lat": 11.0480, "lon": 77.0420,
        "soil_default": "Red Loam",
        "dist_airport_km": 1.8, "dist_railway_km": 9.5, "dist_gandhipuram_km": 8.2,
        "dist_it_hub_km": 2.2,
        "nearest_college": "Coimbatore Medical College",
        "nearest_hospital": "KMCH Avinashi Road",
        "appreciation_catalysts": ["Walking Distance to KMCH & Airport", "Avinashi Road Expressway Connectivity", "High Executive Rental Value"],
        "base_cagr_3yr": 12.5, "base_cagr_5yr": 11.0
    },
    "pappanaickenpalayam": {
        "display_name": "Pappanaickenpalayam",
        "zone": "Central Urban",
        "category": "Textile Heritage & Commercial",
        "lat": 11.0133, "lon": 76.9850,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 7.5, "dist_railway_km": 3.2, "dist_gandhipuram_km": 1.8,
        "dist_it_hub_km": 4.5,
        "nearest_college": "GKNM Nursing College / PSG Arts",
        "nearest_hospital": "GKNM Hospital",
        "appreciation_catalysts": ["Avinashi Road Elevated Corridor Exit", "Brookefields & Lakshmi Mills Mall Access", "Central Commercial Appreciation"],
        "base_cagr_3yr": 10.5, "base_cagr_5yr": 9.2
    },
    "tatabad": {
        "display_name": "Tatabad",
        "zone": "Central Urban",
        "category": "High Density Commercial CBD",
        "lat": 11.0200, "lon": 76.9600,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 10.0, "dist_railway_km": 3.0, "dist_gandhipuram_km": 0.6,
        "dist_it_hub_km": 6.5,
        "nearest_college": "Government Arts College",
        "nearest_hospital": "Kovai Medical Center City Clinic",
        "appreciation_catalysts": ["Gandhipuram Central Market Zone", "High Commercial Office Rents", "Central Retail Footfall"],
        "base_cagr_3yr": 9.0, "base_cagr_5yr": 8.0
    },
    "siddhapudur": {
        "display_name": "Siddhapudur",
        "zone": "Central Urban",
        "category": "Central Residential & Medical",
        "lat": 11.0150, "lon": 76.9750,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 8.5, "dist_railway_km": 2.8, "dist_gandhipuram_km": 1.2,
        "dist_it_hub_km": 5.5,
        "nearest_college": "Sri Ramakrishna Dental College",
        "nearest_hospital": "Sri Ramakrishna Hospital",
        "appreciation_catalysts": ["Ramakrishna Hospital Medical Hub", "Central Location Advantage", "High Doctor & Executive Rentals"],
        "base_cagr_3yr": 9.8, "base_cagr_5yr": 8.6
    },
    "veerakeralam": {
        "display_name": "Veerakeralam",
        "zone": "West Suburbs",
        "category": "Scenic Foothill Residential",
        "lat": 11.0080, "lon": 76.9050,
        "soil_default": "Red Loam",
        "dist_airport_km": 17.0, "dist_railway_km": 7.5, "dist_gandhipuram_km": 8.0,
        "dist_it_hub_km": 13.5,
        "nearest_college": "Government College of Technology (GCT)",
        "nearest_hospital": "Vadavalli Primary Health Center",
        "appreciation_catalysts": ["Western Ring Road Alignment", "Siruvani Water Belt", "Gated Independent Villas Surge"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.6
    },
    "pannimadai": {
        "display_name": "Pannimadai",
        "zone": "North West Foothills",
        "category": "Green Foothill Suburb",
        "lat": 11.0850, "lon": 76.9050,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 18.5, "dist_railway_km": 12.0, "dist_gandhipuram_km": 11.0,
        "dist_it_hub_km": 13.0,
        "nearest_college": "Sri Krishna Adithya College of Arts",
        "nearest_hospital": "Thudiyalur Health Center",
        "appreciation_catalysts": ["Western Ring Road Stage 2", "Marudhamalai-Thadagam Hill Views", "Luxury Eco-Villa Plotting"],
        "base_cagr_3yr": 13.0, "base_cagr_5yr": 11.5
    },
    "kanuvai": {
        "display_name": "Kanuvai",
        "zone": "North West Suburbs",
        "category": "Foothill Scenic Residential",
        "lat": 11.0600, "lon": 76.9050,
        "soil_default": "Red Loam",
        "dist_airport_km": 17.5, "dist_railway_km": 10.0, "dist_gandhipuram_km": 9.2,
        "dist_it_hub_km": 12.5,
        "nearest_college": "Bharathiar University Extension",
        "nearest_hospital": "Thudiyalur Clinic",
        "appreciation_catalysts": ["Thadagam Valley Agro-Tourism", "Western Ring Road Foothill Connection", "Breezy Elevation Premium"],
        "base_cagr_3yr": 12.8, "base_cagr_5yr": 11.2
    },
    "somayampalayam": {
        "display_name": "Somayampalayam",
        "zone": "West Suburbs",
        "category": "University Fringe Residential",
        "lat": 11.0450, "lon": 76.8850,
        "soil_default": "Red Loam",
        "dist_airport_km": 19.0, "dist_railway_km": 10.5, "dist_gandhipuram_km": 10.8,
        "dist_it_hub_km": 15.5,
        "nearest_college": "Bharathiar University Main Campus",
        "nearest_hospital": "Vadavalli Health Center",
        "appreciation_catalysts": ["Bharathiar University Expansion", "Western Ring Road Interchange", "Peaceful Green Environment"],
        "base_cagr_3yr": 12.5, "base_cagr_5yr": 11.0
    },
    "cheran ma nagar": {
        "display_name": "Cheran Ma Nagar",
        "zone": "North East Suburbs",
        "category": "Planned Residential Layout",
        "lat": 11.0480, "lon": 77.0180,
        "soil_default": "Red Loam",
        "dist_airport_km": 5.0, "dist_railway_km": 8.0, "dist_gandhipuram_km": 6.8,
        "dist_it_hub_km": 1.2,
        "nearest_college": "Cheran Arts & Science College",
        "nearest_hospital": "PSG Hospitals",
        "appreciation_catalysts": ["Vilankurichi Road 4-Laning", "TIDEL & ELCOT SEZ Commuter Hub", "Proven Middle-Class Residential Stability"],
        "base_cagr_3yr": 11.8, "base_cagr_5yr": 10.5
    },
    "vedapatti": {
        "display_name": "Vedapatti",
        "zone": "West Farmlands",
        "category": "Noyyal River Agricultural Suburb",
        "lat": 10.9950, "lon": 76.9050,
        "soil_default": "Alluvial/Clay",
        "dist_airport_km": 17.5, "dist_railway_km": 6.8, "dist_gandhipuram_km": 7.5,
        "dist_it_hub_km": 13.5,
        "nearest_college": "Government College of Technology",
        "nearest_hospital": "RS Puram Hospital Proximity",
        "appreciation_catalysts": ["Western Bypass Road Access", "Siruvani-Noyyal Green Belt", "Farmhouse Plot Subdivisions"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.6
    },
    "telungupalayam": {
        "display_name": "Telungupalayam",
        "zone": "West Suburbs",
        "category": "Urban Residential Pocket",
        "lat": 11.0020, "lon": 76.9250,
        "soil_default": "Clayey Loam",
        "dist_airport_km": 15.0, "dist_railway_km": 5.5, "dist_gandhipuram_km": 6.2,
        "dist_it_hub_km": 11.5,
        "nearest_college": "Government College of Technology",
        "nearest_hospital": "Ganga Hospital Proximity",
        "appreciation_catalysts": ["Perur-RS Puram Link Road", "Residential Infill Development", "Low Commute to City Center"],
        "base_cagr_3yr": 10.2, "base_cagr_5yr": 9.0
    },
    "narasimhanaickenpalayam": {
        "display_name": "Narasimhanaickenpalayam",
        "zone": "North Foothills",
        "category": "Industrial & Residential Node",
        "lat": 11.1200, "lon": 76.9350,
        "soil_default": "Hard Rock/Mixed",
        "dist_airport_km": 19.5, "dist_railway_km": 14.0, "dist_gandhipuram_km": 12.8,
        "dist_it_hub_km": 14.5,
        "nearest_college": "Sri Ramakrishna Mission Vidyalaya",
        "nearest_hospital": "Vidyalaya Health Center",
        "appreciation_catalysts": ["Western Ring Road Terminal Interchange", "Mettupalayam 4-Lane Highway", "Industrial Foundry Clusters"],
        "base_cagr_3yr": 12.0, "base_cagr_5yr": 10.8
    },
    "kannanpalayam": {
        "display_name": "Kannampalayam",
        "zone": "East Outskirts",
        "category": "Suburban Gated Community Hub",
        "lat": 11.0050, "lon": 77.0850,
        "soil_default": "Black Cotton",
        "dist_airport_km": 8.0, "dist_railway_km": 14.5, "dist_gandhipuram_km": 14.0,
        "dist_it_hub_km": 8.0,
        "nearest_college": "RVS Educational Trust",
        "nearest_hospital": "RVS Multi Speciality Hospital",
        "appreciation_catalysts": ["Trichy Road-Avinashi Road Link Road", "Gated Villa Projects Inflow", "Affordable Plot Multipliers"],
        "base_cagr_3yr": 13.5, "base_cagr_5yr": 12.0
    },
    "peedampalli": {
        "display_name": "Peedampalli",
        "zone": "South East Outskirts",
        "category": "Logistics & Mega Plotting",
        "lat": 10.9850, "lon": 77.0850,
        "soil_default": "Black Cotton",
        "dist_airport_km": 9.5, "dist_railway_km": 15.5, "dist_gandhipuram_km": 15.0,
        "dist_it_hub_km": 9.0,
        "nearest_college": "RVS College of Engineering",
        "nearest_hospital": "Sulur Taluk Hospital",
        "appreciation_catalysts": ["L&T Bypass Logistics Warehouses", "Noyyal Riverfront Gated Layouts", "High Land Capital Gains"],
        "base_cagr_3yr": 14.0, "base_cagr_5yr": 12.6
    },
    "thirumalayampalayam": {
        "display_name": "Thirumalayampalayam",
        "zone": "South West Outskirts",
        "category": "Highway Border Logistics",
        "lat": 10.8750, "lon": 76.9350,
        "soil_default": "Gravelly Loam",
        "dist_airport_km": 25.0, "dist_railway_km": 16.0, "dist_gandhipuram_km": 18.0,
        "dist_it_hub_km": 21.0,
        "nearest_college": "Nehru College of Aeronautics & Applied Sciences",
        "nearest_hospital": "Madukkarai Taluk Hospital",
        "appreciation_catalysts": ["Salem-Kochi NH544 Toll Corridor", "Nehru Group Educational Hub", "High Land Area Availability"],
        "base_cagr_3yr": 13.0, "base_cagr_5yr": 11.8
    },
    "sirumugai": {
        "display_name": "Sirumugai",
        "zone": "Far North Outskirts",
        "category": "Bhavani River & Silk Agro Belt",
        "lat": 11.3200, "lon": 77.0100,
        "soil_default": "Alluvial/Red",
        "dist_airport_km": 36.0, "dist_railway_km": 38.0, "dist_gandhipuram_km": 35.0,
        "dist_it_hub_km": 32.0,
        "nearest_college": "Bhavani Sagar Agri Tech Institute",
        "nearest_hospital": "Mettupalayam Government Hospital",
        "appreciation_catalysts": ["Sirumugai Silk Saree Weaving Hub", "Bhavani Riverfront Farmlands", "Water Surplus Eco-Properties"],
        "base_cagr_3yr": 12.5, "base_cagr_5yr": 11.0
    },
    "kurumbapalayam": {
        "display_name": "Kurumbapalayam",
        "zone": "North Sathy Road",
        "category": "Educational Corridor Hub",
        "lat": 11.1150, "lon": 77.0300,
        "soil_default": "Red Loam",
        "dist_airport_km": 11.5, "dist_railway_km": 15.5, "dist_gandhipuram_km": 14.0,
        "dist_it_hub_km": 5.2,
        "nearest_college": "SNS College of Technology & Nursing",
        "nearest_hospital": "KMCH Kovilpalayam Outreach",
        "appreciation_catalysts": ["Sathy Road 4-Lane Highway", "College Student & Staff Rental Demand", "Gated Villa Layouts"],
        "base_cagr_3yr": 13.2, "base_cagr_5yr": 11.8
    }
}


def extract_canonical_locality(title: str, raw_loc: str) -> str:
    """Matches locality from title and raw_loc against the canonical 80+ Coimbatore micro-markets."""
    full_text = f"{str(title)} {str(raw_loc)}".lower().replace(",", " ")
    
    # 1. First priority: check against canonical localities
    for loc_key in COIMBATORE_LOCALITIES_KB:
        pattern = r"\b" + re.escape(loc_key) + r"\b"
        if re.search(pattern, full_text):
            return loc_key

    # 2. Check aliases / sub-areas
    alias_map = {
        "koundampalayam": "koundampalayam",
        "kavundampalayam": "kavundampalayam",
        "saravanampatty": "saravanampatti",
        "saravanampatti": "saravanampatti",
        "peelamedu": "peelamedu",
        "r.s. puram": "rs puram",
        "rspuram": "rs puram",
        "saibaba": "saibaba colony",
        "ramnagar": "gandhipuram",
        "cross cut": "gandhipuram",
        "hopes": "peelamedu",
        "hope college": "peelamedu",
        "sitra": "goldwins",
        "civil aerodrome": "peelamedu",
        "elcot": "vilankurichi",
        "tidel": "peelamedu",
        "kct": "saravanampatti",
        "chil sez": "keeranatham",
        "marudhamalai": "vadavalli",
        "perin": "perur",
        "singanallore": "singanallur",
        "kovilpalayam": "kovilpalayam",
        "thudiyalur": "thudiyalur",
        "periyanaickenpalayam": "periyanaickenpalayam",
        "kovaipudur": "kovaipudur",
        "kuniyamuthur": "kuniyamuthur",
        "eachanari": "eachanari",
        "sundarapuram": "sundarapuram",
        "kurichi": "kurichi",
        "madukkarai": "madukkarai",
        "sulur": "sulur",
        "neelambur": "neelambur",
        "arasur": "arasur",
        "karumathampatti": "karumathampatti",
        "kaniyur": "kaniyur",
        "thennampalayam": "thennampalayam",
        "annur": "annur",
        "karamadai": "karamadai",
        "kinathukadavu": "kinathukadavu",
        "podanur": "podanur",
        "vellalore": "vellalore",
        "irugur": "irugur",
        "ondiputhur": "ondipudur",
        "ondipudur": "ondipudur",
        "pappampatti": "pappampatti",
        "pappampatti pirivu": "pappampatti",
        "kannampalayam": "kannanpalayam",
        "peedampalli": "peedampalli",
        "thirumalayampalayam": "thirumalayampalayam",
        "sirumugai": "sirumugai",
        "thondamuthur": "thondamuthur",
        "chettipalayam": "chettipalayam",
        "malumichampatti": "malumichampatti",
        "alandurai": "alandurai",
        "karunya": "karunya nagar",
        "nggo": "nggo colony",
        "nehru nagar": "nehru nagar west",
        "pappanaickenpalayam": "pappanaickenpalayam",
        "tatabad": "tatabad",
        "siddhapudur": "siddhapudur",
        "veerakeralam": "veerakeralam",
        "pannimadai": "pannimadai",
        "kanuvai": "kanuvai",
        "somayampalayam": "somayampalayam",
        "cheran ma nagar": "cheran ma nagar",
        "vedapatti": "vedapatti",
        "telungupalayam": "telungupalayam",
        "narasimhanaickenpalayam": "narasimhanaickenpalayam",
        "kurumbapalayam": "kurumbapalayam",
        "chinnavedampatti": "chinnavedampatti",
        "vellanaipatti": "vellanaipatti",
        "nava india": "nava india",
        "somanur": "somanur",
        "chinniyampalayam": "chinniyampalayam",
        "race course": "race course",
        "mylampatti": "mylampatti",
        "bk pudur": "bk pudur",
        "town hall": "town hall",
        "sihs colony": "sihs colony",
        "selvapuram": "selvapuram",
        "sowripalayam": "sowripalayam",
        "perur": "perur",
        "ukkadam": "ukkadam",
        "ganapathy": "ganapathy",
        "ramanathapuram": "ramanathapuram",
    }
    for alias, standard in alias_map.items():
        if alias in full_text:
            return standard

    # Fallback to general city center if not identified
    return "gandhipuram"


def parse_price_inr(raw_price: str, tx_type: str = "Sale") -> float:
    if pd.isna(raw_price) or not isinstance(raw_price, str):
        return None
    val = raw_price.replace(",", "").strip()
    if "-" in val:
        parts = val.split("-")
        try:
            val = parts[0].strip()
        except Exception:
            pass

    cr_m = re.search(r"([\d\.]+)\s*(?:cr|crore)", val, re.IGNORECASE)
    if cr_m:
        return round(float(cr_m.group(1)) * 10_000_000, 2)
    lac_m = re.search(r"([\d\.]+)\s*(?:lac|lakh|l\b)", val, re.IGNORECASE)
    if lac_m:
        return round(float(lac_m.group(1)) * 100_000, 2)
    month_m = re.search(r"([\d\.]+)\s*(?:/month|per month|k\b)", val, re.IGNORECASE)
    if month_m:
        val_k = float(month_m.group(1))
        return round(val_k * 1000 if val_k < 500 else val_k, 2)
    nums = re.findall(r"[\d\.]+", val)
    if nums:
        parsed = float(nums[0])
        return round(parsed, 2) if parsed > 500 else None
    return None


def parse_area_sqft(raw_area: str, title: str) -> float:
    combined = f"{str(raw_area)} {str(title)}".lower().replace(",", "")
    
    # 1. Cents (Coimbatore primary land measurement) -> 1 cent = 435.6 sqft
    cent_m = re.search(r"([\d\.]+)\s*cents?", combined)
    if cent_m:
        val = float(cent_m.group(1))
        if 0.2 <= val <= 2000:
            return round(val * 435.6, 2)

    # 2. Sqft
    sqft_m = re.search(r"([\d\.]+)(?:\s*-\s*[\d\.]+)?\s*sqft", combined)
    if sqft_m:
        val = float(sqft_m.group(1))
        if 50 <= val <= 1_000_000:
            return round(val, 2)

    # 3. Sqm -> 1 sqm = 10.7639 sqft
    sqm_m = re.search(r"\(([\d\.]+)\s*sqm\)", combined)
    if sqm_m:
        val = float(sqm_m.group(1))
        if 10 <= val <= 100_000:
            return round(val * 10.7639, 2)

    # 4. Sqyd / Yard -> 1 sqyd = 9.0 sqft
    sqyd_m = re.search(r"([\d\.]+)\s*(?:sqyd|sq\.yd|yard)", combined)
    if sqyd_m:
        val = float(sqyd_m.group(1))
        if 10 <= val <= 100_000:
            return round(val * 9.0, 2)

    return None


def classify_property_type(title: str, cat: str) -> str:
    t = str(title).lower()
    c = str(cat).lower()
    if (
        "commercial" in c
        or "shop" in t
        or "office" in t
        or "showroom" in t
        or "warehouse" in t
        or "industrial" in t
        or "factory" in t
        or "godown" in t
        or "shed" in t
    ):
        return "commercial"
    elif (
        "land" in t
        or "plot" in t
        or "farm" in t
        or "agricultural" in t
        or "cent" in t
        or "acres" in t
    ):
        return "land"
    elif (
        "villa" in t
        or "house" in t
        or "independent" in t
        or "duplex" in t
        or "bungalow" in t
        or "row house" in t
    ):
        return "villa"
    else:
        return "apartment"


def extract_bhk(title: str, prop_type: str) -> int:
    if prop_type in ["land", "commercial"]:
        return 0
    t = str(title).lower()
    m = re.search(r"(\d+)\s*(?:bhk|bedroom|bed)", t)
    if m:
        return int(m.group(1))
    if "1 rk" in t or "studio" in t:
        return 1
    return 2 if prop_type == "apartment" else 3


def clean_coimbatore_dataset(
    raw_path: str = "data/raw/coimbatore_raw.csv",
    out_csv: str = "data/processed/coimbatore_cleaned.csv",
    out_kb_json: str = "data/processed/coimbatore_localities.json",
):
    print(f"Loading raw dataset from {raw_path}...")
    df = pd.read_csv(raw_path)
    print(f"Raw listings loaded: {len(df)}")

    valid = df.dropna(subset=["title", "raw_price"]).copy()

    # 1. Parse Micro-Market Locality
    valid["locality"] = valid.apply(
        lambda r: extract_canonical_locality(r["title"], r["locality"]), axis=1
    )

    # 2. Parse Property Type
    valid["property_type"] = valid.apply(
        lambda r: classify_property_type(r["title"], r["category"]), axis=1
    )

    # 3. Parse BHK
    valid["bhk"] = valid.apply(
        lambda r: extract_bhk(r["title"], r["property_type"]), axis=1
    )

    # 4. Standardize Transaction Type (Sale, Rent, Lease)
    def clean_tx(row):
        tx = str(row.get("transaction_type", "Sale")).capitalize()
        t = str(row.get("title", "")).lower()
        if "lease" in t:
            return "Lease"
        elif "rent" in t or tx == "Rent":
            return "Rent"
        return "Sale"

    valid["transaction_type"] = valid.apply(clean_tx, axis=1)

    # 5. Parse Price & Area
    valid["price_inr"] = valid.apply(
        lambda r: parse_price_inr(r["raw_price"], r["transaction_type"]), axis=1
    )
    valid["area_sqft"] = valid.apply(
        lambda r: parse_area_sqft(r["raw_area"], r["title"]), axis=1
    )

    # Filter invalid records
    cleaned = valid.dropna(subset=["price_inr", "area_sqft"]).copy()
    cleaned = cleaned[(cleaned["area_sqft"] >= 100) & (cleaned["area_sqft"] <= 450_000)]
    cleaned = cleaned[cleaned["price_inr"] >= 2500]

    cleaned["price_per_sqft"] = cleaned["price_inr"] / cleaned["area_sqft"]

    # Filter out outliers (e.g. rent vs sale)
    is_sale = cleaned["transaction_type"] == "Sale"
    is_rent = cleaned["transaction_type"].isin(["Rent", "Lease"])

    valid_sale = is_sale & (cleaned["price_per_sqft"] >= 500) & (cleaned["price_per_sqft"] <= 40000)
    valid_rent = is_rent & (cleaned["price_per_sqft"] >= 4) & (cleaned["price_per_sqft"] <= 250)

    cleaned = cleaned[valid_sale | valid_rent].copy()

    # 6. Attach Spatial & Knowledge Base Attributes
    def get_kb_feature(loc, feat):
        kb_entry = COIMBATORE_LOCALITIES_KB.get(loc, COIMBATORE_LOCALITIES_KB["gandhipuram"])
        return kb_entry.get(feat)

    cleaned["locality_display"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "display_name"))
    cleaned["zone"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "zone"))
    cleaned["soil_type"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "soil_default"))
    cleaned["dist_airport_km"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "dist_airport_km"))
    cleaned["dist_railway_km"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "dist_railway_km"))
    cleaned["dist_gandhipuram_km"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "dist_gandhipuram_km"))
    cleaned["dist_it_hub_km"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "dist_it_hub_km"))
    cleaned["base_cagr_3yr"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "base_cagr_3yr"))
    cleaned["base_cagr_5yr"] = cleaned["locality"].apply(lambda l: get_kb_feature(l, "base_cagr_5yr"))

    # Save cleaned dataset
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    cleaned.to_csv(out_csv, index=False)

    # Save Knowledge Base JSON for Mobile Assets
    with open(out_kb_json, "w", encoding="utf-8") as f:
        json.dump(COIMBATORE_LOCALITIES_KB, f, indent=2)

    print(f"\nSuccessfully cleaned and saved dataset to {out_csv}")
    print(f"Total Validated Listings: {len(cleaned)}")
    print(f"Sale Listings: {sum(cleaned['transaction_type'] == 'Sale')}")
    print(f"Rent/Lease Listings: {sum(cleaned['transaction_type'].isin(['Rent', 'Lease']))}")
    print(f"Property Types Breakdown:\n{cleaned['property_type'].value_counts()}")
    print(f"Localities Count in Cleaned Data: {cleaned['locality'].nunique()}")
    print(f"Coimbatore Localities KB Saved to {out_kb_json} ({len(COIMBATORE_LOCALITIES_KB)} micro-markets)")

    return cleaned


if __name__ == "__main__":
    clean_coimbatore_dataset()