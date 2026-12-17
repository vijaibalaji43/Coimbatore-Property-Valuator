import 'dart:convert';
import 'dart:math';
import 'package:flutter/services.dart';

class LocalityInfo {
  final String key;
  final String displayName;
  final String zone;
  final String category;
  final String defaultSoil;
  final double distAirportKm;
  final double distRailwayKm;
  final double distGandhipuramKm;
  final double distItHubKm;
  final String nearestCollege;
  final String nearestHospital;
  final List<String> appreciationCatalysts;
  final double baseCagr3Yr;
  final double baseCagr5Yr;

  LocalityInfo({
    required this.key,
    required this.displayName,
    required this.zone,
    required this.category,
    required this.defaultSoil,
    required this.distAirportKm,
    required this.distRailwayKm,
    required this.distGandhipuramKm,
    required this.distItHubKm,
    required this.nearestCollege,
    required this.nearestHospital,
    required this.appreciationCatalysts,
    required this.baseCagr3Yr,
    required this.baseCagr5Yr,
  });

  factory LocalityInfo.fromJson(String key, Map<String, dynamic> json) {
    return LocalityInfo(
      key: key,
      displayName: json['display_name'] ?? key,
      zone: json['zone'] ?? 'Coimbatore',
      category: json['category'] ?? 'Residential',
      defaultSoil: json['soil_default'] ?? 'Red Loam',
      distAirportKm: (json['dist_airport_km'] as num?)?.toDouble() ?? 10.0,
      distRailwayKm: (json['dist_railway_km'] as num?)?.toDouble() ?? 8.0,
      distGandhipuramKm: (json['dist_gandhipuram_km'] as num?)?.toDouble() ?? 6.0,
      distItHubKm: (json['dist_it_hub_km'] as num?)?.toDouble() ?? 5.0,
      nearestCollege: json['nearest_college'] ?? 'Government Arts / PSG Tech',
      nearestHospital: json['nearest_hospital'] ?? 'KMCH / PSG Hospital',
      appreciationCatalysts: (json['appreciation_catalysts'] as List<dynamic>?)
              ?.map((e) => e.toString())
              .toList() ??
          ['Metro Phase 1 Corridor', 'Western Ring Road'],
      baseCagr3Yr: (json['base_cagr_3yr'] as num?)?.toDouble() ?? 11.5,
      baseCagr5Yr: (json['base_cagr_5yr'] as num?)?.toDouble() ?? 10.0,
    );
  }
}

class AssessmentResult {
  final double estimatedPrice;
  final double minRange;
  final double maxRange;
  final String status;
  final String statusColor;
  final double diffPercent;
  final double pricePerSqft;
  final double askingRatePerSqft;
  final List<String> reasons;
  final List<String> advantages;
  final List<String> disadvantages;
  final double futureValuation3Yr;
  final double futureValuation5Yr;
  final double cagr3Yr;
  final double cagr5Yr;
  final List<String> appreciationCatalysts;
  final double distAirportKm;
  final double distRailwayKm;
  final double distGandhipuramKm;
  final double distItHubKm;
  final String nearestCollege;
  final String nearestHospital;
  final String soilSuitabilityNote;

  AssessmentResult({
    required this.estimatedPrice,
    required this.minRange,
    required this.maxRange,
    required this.status,
    required this.statusColor,
    required this.diffPercent,
    required this.pricePerSqft,
    required this.askingRatePerSqft,
    required this.reasons,
    required this.advantages,
    required this.disadvantages,
    required this.futureValuation3Yr,
    required this.futureValuation5Yr,
    required this.cagr3Yr,
    required this.cagr5Yr,
    required this.appreciationCatalysts,
    required this.distAirportKm,
    required this.distRailwayKm,
    required this.distGandhipuramKm,
    required this.distItHubKm,
    required this.nearestCollege,
    required this.nearestHospital,
    required this.soilSuitabilityNote,
  });
}

class OfflineValuationEngine {
  bool _isInitialized = false;
  Map<String, LocalityInfo> _localities = {};
  Map<String, double> _saleRates = {};
  Map<String, double> _rentRates = {};
  Map<String, double> _saleLocRates = {};
  Map<String, double> _rentLocRates = {};
  double _saleGlobalMedian = 4600.0;
  double _rentGlobalMedian = 22.0;

  final Map<String, double> _soilMultipliers = {
    'Red Loam': 1.00,
    'Black Cotton': 0.96,
    'Clayey Loam': 0.98,
    'Gravelly/Sandy': 1.02,
    'Hard Rock/Mixed': 1.04,
  };

  final Map<String, String> _soilDescriptions = {
    'Red Loam':
        'Prime Western/Northern Coimbatore soil. High percolation, superior bearing capacity (200+ kN/m2), low foundation costs, zero waterlogging, ideal for independent houses and farming.',
    'Black Cotton':
        'High shrink-swell clay in Eastern plains (Sulur/Palladam/Karumathampatti). Requires under-reamed pile or raft foundation (+Rs.250-400/sqft cost). Very fertile for crops.',
    'Clayey Loam':
        'Central & waterbody basin soil (Ramanathapuram/Ukkadam/Singanallur). Moderate bearing capacity (150 kN/m2), standard isolated footing required.',
    'Gravelly/Sandy':
        'Hard rock-gravel subbase (Kovaipudur/Madukkarai/Chettipalayam). High stability (300+ kN/m2), minimal settlement risk.',
    'Hard Rock/Mixed':
        'Granite & gneiss foothill base (Periyanaickenpalayam/Thudiyalur). Maximum structural load bearing for commercial and multi-story structures.',
  };

  final Map<String, double> _ageDepreciation = {
    '0': 1.00,
    '1-5': 0.94,
    '5-10': 0.86,
    '10-20': 0.74,
    '20+': 0.58,
  };

  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      final rawJson = await rootBundle.loadString('assets/coimbatore_engine_data.json');
      final Map<String, dynamic> data = jsonDecode(rawJson);

      final kbMap = data['localities_kb'] as Map<String, dynamic>? ?? {};
      _localities = kbMap.map(
        (key, value) => MapEntry(key, LocalityInfo.fromJson(key, value as Map<String, dynamic>)),
      );

      final saleMap = data['sale_rates'] as Map<String, dynamic>? ?? {};
      _saleRates = saleMap.map((k, v) => MapEntry(k, (v as num).toDouble()));

      final rentMap = data['rent_rates'] as Map<String, dynamic>? ?? {};
      _rentRates = rentMap.map((k, v) => MapEntry(k, (v as num).toDouble()));

      final saleLocMap = data['sale_loc_rates'] as Map<String, dynamic>? ?? {};
      _saleLocRates = saleLocMap.map((k, v) => MapEntry(k, (v as num).toDouble()));

      final rentLocMap = data['rent_loc_rates'] as Map<String, dynamic>? ?? {};
      _rentLocRates = rentLocMap.map((k, v) => MapEntry(k, (v as num).toDouble()));

      _saleGlobalMedian = (data['sale_global_median'] as num?)?.toDouble() ?? 4600.0;
      _rentGlobalMedian = (data['rent_global_median'] as num?)?.toDouble() ?? 22.0;

      _isInitialized = true;
    } catch (e) {
      _isInitialized = true;
    }
  }

  List<LocalityInfo> getLocalities() {
    final list = _localities.values.toList();
    list.sort((a, b) => a.displayName.compareTo(b.displayName));
    return list;
  }

  LocalityInfo? getLocalityInfo(String key) => _localities[key.toLowerCase()];

  List<String> getSoilTypes() => _soilMultipliers.keys.toList();

  String getSoilDescription(String soilType) =>
      _soilDescriptions[soilType] ?? 'Standard soil profile.';

  AssessmentResult evaluateProperty({
    required String localityKey,
    required String propertyType,
    required String transactionType,
    required double areaSqft,
    required int bhk,
    required String soilType,
    required bool isNearMainRoad,
    required double distanceFromMainRoadKm,
    required String buildingAgeYears,
    required double askingPrice,
  }) {
    final cleanLoc = localityKey.trim().toLowerCase();
    final cleanType = propertyType.trim().toLowerCase();
    final cleanTx = transactionType.trim().toLowerCase();

    final locInfo = _localities[cleanLoc] ??
        LocalityInfo(
          key: cleanLoc,
          displayName: cleanLoc.toUpperCase(),
          zone: 'Coimbatore',
          category: 'Residential',
          defaultSoil: soilType,
          distAirportKm: 10.0,
          distRailwayKm: 8.0,
          distGandhipuramKm: 6.0,
          distItHubKm: 5.0,
          nearestCollege: 'PSG Tech / Govt Arts',
          nearestHospital: 'KMCH / PSG Hospitals',
          appreciationCatalysts: ['Metro Phase 1 Corridor', 'Western Ring Road'],
          baseCagr3Yr: 11.5,
          baseCagr5Yr: 10.0,
        );

    double baseRatePerSqft;
    final lookupKey = '$cleanLoc|$cleanType';

    if (cleanTx == 'buy') {
      baseRatePerSqft = _saleRates[lookupKey] ??
          _saleLocRates[cleanLoc] ??
          _getFallbackSaleRate(cleanType);
    } else {
      baseRatePerSqft = _rentRates[lookupKey] ??
          _rentLocRates[cleanLoc] ??
          _getFallbackRentRate(cleanType);
    }

    final double soilMultiplier = _soilMultipliers[soilType] ?? 1.0;

    double roadMultiplier = 1.0;
    if (isNearMainRoad) {
      if (cleanType == 'commercial') {
        roadMultiplier += 0.18;
      } else if (cleanType == 'land') {
        roadMultiplier += 0.12;
      } else {
        roadMultiplier += 0.05;
      }
    } else {
      final double distKm = max(0.1, distanceFromMainRoadKm);
      double penaltyPerKm;
      if (cleanType == 'commercial') {
        penaltyPerKm = 0.035;
      } else if (cleanType == 'land') {
        penaltyPerKm = 0.025;
      } else {
        penaltyPerKm = 0.018;
      }
      final double totalPenalty = min(0.25, distKm * penaltyPerKm);
      roadMultiplier -= totalPenalty;
    }

    double ageMultiplier = 1.0;
    if (cleanType != 'land') {
      ageMultiplier = _ageDepreciation[buildingAgeYears] ?? 0.94;
    }

    double bhkMultiplier = 1.0;
    if (cleanType == 'apartment' || cleanType == 'villa') {
      if (bhk >= 3) {
        bhkMultiplier = 1.03;
      } else if (bhk == 1) {
        bhkMultiplier = 0.98;
      }
    }

    double adjustedRatePerSqft =
        baseRatePerSqft * soilMultiplier * roadMultiplier * ageMultiplier * bhkMultiplier;

    double estimatedFairPrice;
    if (cleanTx == 'buy') {
      estimatedFairPrice = areaSqft * adjustedRatePerSqft;
    } else if (cleanTx == 'rent') {
      estimatedFairPrice = areaSqft * adjustedRatePerSqft;
    } else {
      final monthlyRental = areaSqft * adjustedRatePerSqft;
      estimatedFairPrice = monthlyRental * 33.0;
    }

    final double minRange = estimatedFairPrice * 0.95;
    final double maxRange = estimatedFairPrice * 1.05;

    String status;
    String statusColor;
    double diffPercent;

    if (askingPrice < minRange) {
      status = 'Great Deal';
      statusColor = 'Green';
      diffPercent = ((estimatedFairPrice - askingPrice) / estimatedFairPrice) * 100;
    } else if (askingPrice <= maxRange) {
      status = 'Fair Market Deal';
      statusColor = 'Blue';
      diffPercent = ((askingPrice - estimatedFairPrice) / estimatedFairPrice) * 100;
    } else {
      status = 'Overpriced';
      statusColor = 'Red';
      diffPercent = ((askingPrice - estimatedFairPrice) / estimatedFairPrice) * 100;
    }

    final double askingRatePerSqft = askingPrice / areaSqft;

    final List<String> reasons = [];
    reasons.add(
      'Micro-market baseline for ${locInfo.displayName} averages Rs.${baseRatePerSqft.toStringAsFixed(0)}/sq ft based on real Coimbatore brokerage transaction data.',
    );

    if (askingPrice < minRange) {
      reasons.add(
        'Seller asking price is ${diffPercent.abs().toStringAsFixed(1)}% below the 5% fair market boundary, representing a lucrative acquisition discount.',
      );
    } else if (askingPrice <= maxRange) {
      reasons.add(
        'Seller asking price aligns strictly within the 5% fair market variance band (Rs.${formatCompactInr(minRange)} - Rs.${formatCompactInr(maxRange)}).',
      );
    } else {
      reasons.add(
        'Seller asking price is inflated by ${diffPercent.abs().toStringAsFixed(1)}% above fair market value; negotiation towards Rs.${formatCompactInr(estimatedFairPrice)} is strongly advised.',
      );
    }

    if (isNearMainRoad) {
      reasons.add('Property enjoys prime main-road arterial visibility with zero transit access friction.');
    } else {
      reasons.add('Located ${distanceFromMainRoadKm.toStringAsFixed(1)} km into interior roads, incurring an accessibility adjustment of ${((1 - roadMultiplier) * 100).toStringAsFixed(1)}%.');
    }

    final List<String> advantages = [];
    final List<String> disadvantages = [];

    if (soilType == 'Red Loam') {
      advantages.add('Red loam soil offers superior load bearing (200+ kN/m2) and zero waterlogging, minimizing foundation expenses.');
    } else if (soilType == 'Gravelly/Sandy' || soilType == 'Hard Rock/Mixed') {
      advantages.add('Rocky subbase provides exceptional structural bedrock stability with zero foundation settlement risk.');
    } else {
      advantages.add('Soil profile is fertile and well-suited for landscaping and groundwater recharge.');
    }

    if (isNearMainRoad) {
      advantages.add('Direct arterial frontage maximizes commercial footfall, rental demand, and resale liquidity.');
    } else {
      advantages.add('Interior setting provides reduced vehicular noise, cleaner air, and a tranquil residential ambiance.');
    }

    advantages.add(
      'Strategic transit: ${locInfo.distAirportKm.toStringAsFixed(1)} km to Coimbatore Airport & ${locInfo.distRailwayKm.toStringAsFixed(1)} km to Coimbatore Junction.',
    );
    advantages.add(
      'Academic & Healthcare corridor: Conveniently proximal to ${locInfo.nearestCollege} and ${locInfo.nearestHospital}.',
    );

    if (soilType == 'Black Cotton') {
      disadvantages.add(
        'Black cotton soil exhibits high shrinkage/swelling; requires deep pile/raft foundations adding Rs.250-400/sqft to structural costs.',
      );
    }

    if (!isNearMainRoad && distanceFromMainRoadKm > 1.5) {
      disadvantages.add(
        'Located ${distanceFromMainRoadKm.toStringAsFixed(1)} km deep into interior access roads; may impact heavy vehicle approach and customer footfall.',
      );
    }

    if (buildingAgeYears == '10-20' || buildingAgeYears == '20+') {
      disadvantages.add(
        'Building age indicates physical depreciation; budget for impending plumbing, electrical, and aesthetic renovation costs.',
      );
    }

    if (cleanType == 'commercial' && !isNearMainRoad) {
      disadvantages.add('Commercial properties away from arterial roads face lower walk-in footfall and extended lease vacancies.');
    }

    if (disadvantages.isEmpty) {
      disadvantages.add('High local demand in ${locInfo.displayName} may lead to firm seller negotiation resistance.');
    }

    final double cagr3 = locInfo.baseCagr3Yr;
    final double cagr5 = locInfo.baseCagr5Yr;
    final double futureVal3Yr = estimatedFairPrice * pow(1 + (cagr3 / 100.0), 3);
    final double futureVal5Yr = estimatedFairPrice * pow(1 + (cagr5 / 100.0), 5);

    final String soilNote = _soilDescriptions[soilType] ?? 'Standard soil profile.';

    return AssessmentResult(
      estimatedPrice: estimatedFairPrice,
      minRange: minRange,
      maxRange: maxRange,
      status: status,
      statusColor: statusColor,
      diffPercent: diffPercent,
      pricePerSqft: adjustedRatePerSqft,
      askingRatePerSqft: askingRatePerSqft,
      reasons: reasons,
      advantages: advantages,
      disadvantages: disadvantages,
      futureValuation3Yr: futureVal3Yr,
      futureValuation5Yr: futureVal5Yr,
      cagr3Yr: cagr3,
      cagr5Yr: cagr5,
      appreciationCatalysts: locInfo.appreciationCatalysts,
      distAirportKm: locInfo.distAirportKm,
      distRailwayKm: locInfo.distRailwayKm,
      distGandhipuramKm: locInfo.distGandhipuramKm,
      distItHubKm: locInfo.distItHubKm,
      nearestCollege: locInfo.nearestCollege,
      nearestHospital: locInfo.nearestHospital,
      soilSuitabilityNote: soilNote,
    );
  }

  double _getFallbackSaleRate(String type) {
    switch (type) {
      case 'commercial':
        return 7200.0;
      case 'villa':
        return 5800.0;
      case 'land':
        return 3600.0;
      case 'apartment':
      default:
        return _saleGlobalMedian;
    }
  }

  double _getFallbackRentRate(String type) {
    switch (type) {
      case 'commercial':
        return 38.0;
      case 'villa':
        return 22.0;
      case 'land':
        return 12.0;
      case 'apartment':
      default:
        return _rentGlobalMedian;
    }
  }

  static String formatCompactInr(double amount) {
    if (amount >= 10000000) {
      return '${(amount / 10000000).toStringAsFixed(2)} Cr';
    } else if (amount >= 100000) {
      return '${(amount / 100000).toStringAsFixed(2)} L';
    } else {
      return amount.toStringAsFixed(0);
    }
  }
}
