import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'valuation_engine.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const CoimbatoreValuationApp());
}

class CoimbatoreValuationApp extends StatelessWidget {
  const CoimbatoreValuationApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Coimbatore Property Valuator',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF0D9488),
          primary: const Color(0xFF0F766E),
          secondary: const Color(0xFF0284C7),
          surface: Colors.white,
        ),
        scaffoldBackgroundColor: const Color(0xFFF8FAFC),
        cardTheme: CardThemeData(
          elevation: 2,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          color: Colors.white,
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: const Color(0xFFF1F5F9),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(12),
            borderSide: BorderSide.none,
          ),
          contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
        ),
      ),
      home: const ValuationHomeScreen(),
    );
  }
}

class ValuationHomeScreen extends StatefulWidget {
  const ValuationHomeScreen({super.key});

  @override
  State<ValuationHomeScreen> createState() => _ValuationHomeScreenState();
}

class _ValuationHomeScreenState extends State<ValuationHomeScreen> {
  final OfflineValuationEngine _engine = OfflineValuationEngine();
  final NumberFormat _inrFormatter = NumberFormat('#,##,##0', 'en_IN');

  bool _isLoading = true;
  List<LocalityInfo> _localities = [];
  List<String> _soilTypes = [];

  LocalityInfo? _selectedLocality;
  String _propertyType = 'apartment';
  String _transactionType = 'buy';
  String _soilType = 'Red Loam';
  int _bhk = 2;
  String _buildingAge = '1-5';
  bool _isNearMainRoad = true;
  double _distanceFromMainRoadKm = 0.5;

  bool _isAreaInCents = false;
  final TextEditingController _areaController = TextEditingController(text: '1200');
  final TextEditingController _askingPriceController = TextEditingController(text: '5500000');

  AssessmentResult? _result;
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    _initEngine();
  }

  Future<void> _initEngine() async {
    await _engine.initialize();
    setState(() {
      _localities = _engine.getLocalities();
      _soilTypes = _engine.getSoilTypes();
      if (_localities.isNotEmpty) {
        _selectedLocality = _localities.firstWhere(
          (l) => l.key == 'saravanampatti',
          orElse: () => _localities.first,
        );
        _soilType = _selectedLocality!.defaultSoil;
      }
      _isLoading = false;
    });
  }

  @override
  void dispose() {
    _areaController.dispose();
    _askingPriceController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _onLocalityChanged(LocalityInfo? loc) {
    if (loc == null) return;
    setState(() {
      _selectedLocality = loc;
      _soilType = loc.defaultSoil;
    });
  }

  void _toggleAreaUnit(bool inCents) {
    if (_isAreaInCents == inCents) return;
    final double currentVal = double.tryParse(_areaController.text) ?? 0;
    setState(() {
      _isAreaInCents = inCents;
      if (currentVal > 0) {
        if (_isAreaInCents) {
          _areaController.text = (currentVal / 435.6).toStringAsFixed(2);
        } else {
          _areaController.text = (currentVal * 435.6).toStringAsFixed(0);
        }
      }
    });
  }

  void _evaluateProperty() {
    final double rawArea = double.tryParse(_areaController.text) ?? 1000.0;
    final double areaSqft = _isAreaInCents ? (rawArea * 435.6) : rawArea;
    final double askingPrice = double.tryParse(_askingPriceController.text) ?? 0.0;

    if (_selectedLocality == null || areaSqft <= 0 || askingPrice <= 0) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter valid property area and asking price.')),
      );
      return;
    }

    final res = _engine.evaluateProperty(
      localityKey: _selectedLocality!.key,
      propertyType: _propertyType,
      transactionType: _transactionType,
      areaSqft: areaSqft,
      bhk: (_propertyType == 'land' || _propertyType == 'commercial') ? 0 : _bhk,
      soilType: _soilType,
      isNearMainRoad: _isNearMainRoad,
      distanceFromMainRoadKm: _distanceFromMainRoadKm,
      buildingAgeYears: _propertyType == 'land' ? '0' : _buildingAge,
      askingPrice: askingPrice,
    );

    setState(() {
      _result = res;
    });

    Future.delayed(const Duration(milliseconds: 150), () {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 500),
          curve: Curves.easeOutCubic,
        );
      }
    });
  }

  String _formatIndianCurrency(double amount) {
    if (amount >= 10000000) {
      return 'Rs. ${(amount / 10000000).toStringAsFixed(2)} Cr';
    } else if (amount >= 100000) {
      return 'Rs. ${(amount / 100000).toStringAsFixed(2)} Lakhs';
    } else {
      return 'Rs. ${_inrFormatter.format(amount)}';
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Column(
          children: [
            Text(
              'Coimbatore Property Valuator',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.white),
            ),
            Text(
              '100% Offline Engine • 75+ Micro-Markets',
              style: TextStyle(fontSize: 11, color: Color(0xFFCCFBF1)),
            ),
          ],
        ),
        backgroundColor: const Color(0xFF0F766E),
        centerTitle: true,
        elevation: 0,
      ),
      body: _isLoading
          ? const Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  CircularProgressIndicator(),
                  SizedBox(height: 16),
                  Text('Initializing Coimbatore Offline ML Models...'),
                ],
              ),
            )
          : SingleChildScrollView(
              controller: _scrollController,
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  _buildHeaderCard(),
                  const SizedBox(height: 16),
                  _buildLocalityCard(),
                  const SizedBox(height: 16),
                  _buildPropertySpecsCard(),
                  const SizedBox(height: 16),
                  _buildSiteAndRoadCard(),
                  const SizedBox(height: 16),
                  _buildFinancialsCard(),
                  const SizedBox(height: 24),
                  ElevatedButton(
                    onPressed: _evaluateProperty,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xFF0F766E),
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(vertical: 18),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                      elevation: 3,
                    ),
                    child: const Text(
                      'Cross-Check Market Value & Worth',
                      style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                    ),
                  ),
                  if (_result != null) ...[
                    const SizedBox(height: 24),
                    _buildResultDashboard(),
                  ],
                  const SizedBox(height: 32),
                ],
              ),
            ),
    );
  }

  Widget _buildHeaderCard() {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFFE6FFFA),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFF99F6E4)),
      ),
      child: const Row(
        children: [
          Icon(Icons.offline_bolt_rounded, color: Color(0xFF0F766E), size: 28),
          SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'On-Site Offline Field Valuation',
                  style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13, color: Color(0xFF115E59)),
                ),
                Text(
                  'Trained on 5,700+ verified 99acres listings. Runs entirely without internet.',
                  style: TextStyle(fontSize: 11, color: Color(0xFF134E4A)),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildLocalityCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.location_on, color: Color(0xFF0F766E), size: 20),
                SizedBox(width: 8),
                Text('1. Choose Coimbatore Locality', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 12),
            DropdownButtonFormField<LocalityInfo>(
              initialValue: _selectedLocality,
              decoration: const InputDecoration(
                labelText: 'Select Micro-Market (75+ Available)',
                prefixIcon: Icon(Icons.apartment),
              ),
              isExpanded: true,
              items: _localities.map((loc) {
                return DropdownMenuItem<LocalityInfo>(
                  value: loc,
                  child: Text('${loc.displayName} (${loc.zone})', overflow: TextOverflow.ellipsis),
                );
              }).toList(),
              onChanged: _onLocalityChanged,
            ),
            if (_selectedLocality != null) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: const Color(0xFFF8FAFC),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: const Color(0xFFE2E8F0)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Chip(
                          label: Text(_selectedLocality!.category, style: const TextStyle(fontSize: 10)),
                          visualDensity: VisualDensity.compact,
                          backgroundColor: const Color(0xFFE0F2FE),
                        ),
                        const SizedBox(width: 6),
                        Chip(
                          label: Text('Soil: ${_selectedLocality!.defaultSoil}', style: const TextStyle(fontSize: 10)),
                          visualDensity: VisualDensity.compact,
                          backgroundColor: const Color(0xFFFEF3C7),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'Distances: Airport: ${_selectedLocality!.distAirportKm.toStringAsFixed(1)}km | Railway: ${_selectedLocality!.distRailwayKm.toStringAsFixed(1)}km | Bus: ${_selectedLocality!.distGandhipuramKm.toStringAsFixed(1)}km',
                      style: const TextStyle(fontSize: 11, color: Color(0xFF475569)),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildPropertySpecsCard() {
    final bool isLandOrCommercial = _propertyType == 'land' || _propertyType == 'commercial';

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.home_work_rounded, color: Color(0xFF0F766E), size: 20),
                SizedBox(width: 8),
                Text('2. Property Details & Type', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 14),
            const Text('Property Type', style: TextStyle(fontSize: 12, color: Colors.grey)),
            const SizedBox(height: 6),
            Wrap(
              spacing: 8,
              children: [
                ChoiceChip(
                  label: const Text('Apartment'),
                  selected: _propertyType == 'apartment',
                  onSelected: (val) => setState(() => _propertyType = 'apartment'),
                ),
                ChoiceChip(
                  label: const Text('Villa / House'),
                  selected: _propertyType == 'villa',
                  onSelected: (val) => setState(() => _propertyType = 'villa'),
                ),
                ChoiceChip(
                  label: const Text('Land / Farmland'),
                  selected: _propertyType == 'land',
                  onSelected: (val) => setState(() => _propertyType = 'land'),
                ),
                ChoiceChip(
                  label: const Text('Commercial'),
                  selected: _propertyType == 'commercial',
                  onSelected: (val) => setState(() => _propertyType = 'commercial'),
                ),
              ],
            ),
            const SizedBox(height: 14),
            const Text('Transaction Mode', style: TextStyle(fontSize: 12, color: Colors.grey)),
            const SizedBox(height: 6),
            Wrap(
              spacing: 8,
              children: [
                ChoiceChip(
                  label: const Text('Buying (Sale)'),
                  selected: _transactionType == 'buy',
                  onSelected: (val) => setState(() => _transactionType = 'buy'),
                ),
                ChoiceChip(
                  label: const Text('Renting (Monthly)'),
                  selected: _transactionType == 'rent',
                  onSelected: (val) => setState(() => _transactionType = 'rent'),
                ),
                ChoiceChip(
                  label: const Text('Leasing (3-Yr Term)'),
                  selected: _transactionType == 'lease',
                  onSelected: (val) => setState(() => _transactionType = 'lease'),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  _isAreaInCents ? 'Area in Cents (1 cent = 435.6 sqft)' : 'Area in Sq Ft',
                  style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13),
                ),
                Row(
                  children: [
                    ChoiceChip(
                      label: const Text('Sq Ft', style: TextStyle(fontSize: 11)),
                      selected: !_isAreaInCents,
                      visualDensity: VisualDensity.compact,
                      onSelected: (val) => _toggleAreaUnit(false),
                    ),
                    const SizedBox(width: 4),
                    ChoiceChip(
                      label: const Text('Cents', style: TextStyle(fontSize: 11)),
                      selected: _isAreaInCents,
                      visualDensity: VisualDensity.compact,
                      onSelected: (val) => _toggleAreaUnit(true),
                    ),
                  ],
                ),
              ],
            ),
            const SizedBox(height: 8),
            TextField(
              controller: _areaController,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: InputDecoration(
                labelText: _isAreaInCents ? 'Enter Cents (e.g. 2.5 cents)' : 'Enter Built-up / Plot Sq Ft',
                prefixIcon: const Icon(Icons.square_foot),
                suffixText: _isAreaInCents ? 'cents' : 'sq ft',
              ),
            ),
            if (!isLandOrCommercial) ...[
              const SizedBox(height: 14),
              const Text('BHK Configuration', style: TextStyle(fontSize: 12, color: Colors.grey)),
              const SizedBox(height: 6),
              Row(
                children: [1, 2, 3, 4, 5].map((count) {
                  return Padding(
                    padding: const EdgeInsets.only(right: 8.0),
                    child: ChoiceChip(
                      label: Text('$count BHK'),
                      selected: _bhk == count,
                      onSelected: (val) => setState(() => _bhk = count),
                    ),
                  );
                }).toList(),
              ),
            ],
            if (_propertyType != 'land') ...[
              const SizedBox(height: 14),
              DropdownButtonFormField<String>(
                initialValue: _buildingAge,
                decoration: const InputDecoration(
                  labelText: 'Age of Building',
                  prefixIcon: Icon(Icons.history_rounded),
                ),
                items: const [
                  DropdownMenuItem(value: '0', child: Text('Brand New / Under Construction (0 yrs)')),
                  DropdownMenuItem(value: '1-5', child: Text('1 - 5 Years Old')),
                  DropdownMenuItem(value: '5-10', child: Text('5 - 10 Years Old')),
                  DropdownMenuItem(value: '10-20', child: Text('10 - 20 Years Old')),
                  DropdownMenuItem(value: '20+', child: Text('20+ Years Old')),
                ],
                onChanged: (val) {
                  if (val != null) setState(() => _buildingAge = val);
                },
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildSiteAndRoadCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.terrain_rounded, color: Color(0xFF0F766E), size: 20),
                SizedBox(width: 8),
                Text('3. Soil & Road Proximity', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 12),
            DropdownButtonFormField<String>(
              key: ValueKey(_soilType),
              initialValue: _soilType,
              decoration: const InputDecoration(
                labelText: 'Soil Type of Property',
                prefixIcon: Icon(Icons.landscape),
              ),
              items: _soilTypes.map((st) {
                return DropdownMenuItem<String>(value: st, child: Text(st));
              }).toList(),
              onChanged: (val) {
                if (val != null) setState(() => _soilType = val);
              },
            ),
            const SizedBox(height: 8),
            Text(
              _engine.getSoilDescription(_soilType),
              style: const TextStyle(fontSize: 11, color: Color(0xFF64748B)),
            ),
            const Divider(height: 24),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: const Text('Nearby Main Road & Arterial Frontage?', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              subtitle: Text(
                _isNearMainRoad
                    ? 'Direct road frontage with high footfall & accessibility.'
                    : 'Located into interior roads from the main highway.',
                style: const TextStyle(fontSize: 11),
              ),
              value: _isNearMainRoad,
              activeThumbColor: const Color(0xFF0F766E),
              onChanged: (val) => setState(() => _isNearMainRoad = val),
            ),
            if (!_isNearMainRoad) ...[
              const SizedBox(height: 6),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text('Approx Distance from Main Road:', style: TextStyle(fontSize: 13)),
                  Text(
                    '${_distanceFromMainRoadKm.toStringAsFixed(1)} km',
                    style: const TextStyle(fontWeight: FontWeight.bold, color: Color(0xFF0F766E)),
                  ),
                ],
              ),
              Slider(
                value: _distanceFromMainRoadKm,
                min: 0.1,
                max: 5.0,
                divisions: 49,
                label: '${_distanceFromMainRoadKm.toStringAsFixed(1)} km',
                activeColor: const Color(0xFF0F766E),
                onChanged: (val) => setState(() => _distanceFromMainRoadKm = val),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildFinancialsCard() {
    final double asking = double.tryParse(_askingPriceController.text) ?? 0;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.currency_rupee, color: Color(0xFF0F766E), size: 20),
                SizedBox(width: 8),
                Text('4. Seller Asking Price', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _askingPriceController,
              keyboardType: TextInputType.number,
              onChanged: (val) => setState(() {}),
              decoration: const InputDecoration(
                labelText: 'Seller Claimed Price in Rupees (INR)',
                prefixIcon: Icon(Icons.price_change_outlined),
                hintText: 'e.g. 5800000',
              ),
            ),
            const SizedBox(height: 8),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text('Formatted Price:', style: TextStyle(fontSize: 12, color: Colors.grey)),
                Text(
                  _formatIndianCurrency(asking),
                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13, color: Color(0xFF0F766E)),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 6,
              children: [
                ActionChip(
                  label: const Text('+Rs.5L', style: TextStyle(fontSize: 11)),
                  onPressed: () => setState(() => _askingPriceController.text = (asking + 500000).toStringAsFixed(0)),
                ),
                ActionChip(
                  label: const Text('+Rs.10L', style: TextStyle(fontSize: 11)),
                  onPressed: () => setState(() => _askingPriceController.text = (asking + 1000000).toStringAsFixed(0)),
                ),
                ActionChip(
                  label: const Text('+Rs.25L', style: TextStyle(fontSize: 11)),
                  onPressed: () => setState(() => _askingPriceController.text = (asking + 2500000).toStringAsFixed(0)),
                ),
                ActionChip(
                  label: const Text('+Rs.1Cr', style: TextStyle(fontSize: 11)),
                  onPressed: () => setState(() => _askingPriceController.text = (asking + 10000000).toStringAsFixed(0)),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildResultDashboard() {
    final res = _result!;
    final Color bannerColor = res.statusColor == 'Green'
        ? const Color(0xFF10B981)
        : (res.statusColor == 'Red' ? const Color(0xFFEF4444) : const Color(0xFF0284C7));

    final IconData statusIcon = res.statusColor == 'Green'
        ? Icons.verified_rounded
        : (res.statusColor == 'Red' ? Icons.warning_amber_rounded : Icons.thumb_up_alt_rounded);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(vertical: 18, horizontal: 16),
          decoration: BoxDecoration(
            color: bannerColor,
            borderRadius: BorderRadius.circular(16),
            boxShadow: [
              BoxShadow(
                color: bannerColor.withValues(alpha: 0.35),
                blurRadius: 10,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: Column(
            children: [
              Icon(statusIcon, color: Colors.white, size: 36),
              const SizedBox(height: 6),
              Text(
                res.status.toUpperCase(),
                style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.white),
              ),
              const SizedBox(height: 4),
              Text(
                res.statusColor == 'Green'
                    ? '${res.diffPercent.abs().toStringAsFixed(1)}% Below Fair Market Value'
                    : (res.statusColor == 'Red'
                        ? '${res.diffPercent.abs().toStringAsFixed(1)}% Overpriced Compared to Local Market'
                        : 'Aligned within 5% Fair Market Variance Range'),
                style: const TextStyle(fontSize: 13, color: Colors.white, fontWeight: FontWeight.w500),
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(18.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text('Benchmark Fair Value:', style: TextStyle(color: Colors.grey, fontSize: 13)),
                    Chip(
                      label: Text('5% Range Variance', style: TextStyle(fontSize: 10, color: Color(0xFF0F766E))),
                      backgroundColor: Color(0xFFCCFBF1),
                      visualDensity: VisualDensity.compact,
                    ),
                  ],
                ),
                Text(
                  _formatIndianCurrency(res.estimatedPrice),
                  style: const TextStyle(fontSize: 26, fontWeight: FontWeight.bold, color: Color(0xFF0F172A)),
                ),
                const SizedBox(height: 8),
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: const Color(0xFFF1F5F9),
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Lower Bound (-5%)', style: TextStyle(fontSize: 11, color: Colors.grey)),
                          Text(_formatIndianCurrency(res.minRange), style: const TextStyle(fontWeight: FontWeight.bold)),
                        ],
                      ),
                      const Icon(Icons.arrow_forward_rounded, color: Colors.grey, size: 18),
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.end,
                        children: [
                          const Text('Upper Bound (+5%)', style: TextStyle(fontSize: 11, color: Colors.grey)),
                          Text(_formatIndianCurrency(res.maxRange), style: const TextStyle(fontWeight: FontWeight.bold)),
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text('Fair Rate: Rs.${res.pricePerSqft.toStringAsFixed(0)} / sq ft', style: const TextStyle(fontSize: 12, color: Color(0xFF475569))),
                    Text('Asking Rate: Rs.${res.askingRatePerSqft.toStringAsFixed(0)} / sq ft', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: bannerColor)),
                  ],
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.psychology_alt_rounded, color: Color(0xFF0F766E), size: 20),
                    SizedBox(width: 8),
                    Text('Valuation Analysis & Rationale', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
                  ],
                ),
                const SizedBox(height: 10),
                for (String r in res.reasons)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 4.0),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('• ', style: TextStyle(fontWeight: FontWeight.bold, color: Color(0xFF0F766E))),
                        Expanded(child: Text(r, style: const TextStyle(fontSize: 13, height: 1.35))),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.check_circle_outline_rounded, color: Color(0xFF10B981), size: 20),
                    SizedBox(width: 8),
                    Text('Key Advantages (Pros)', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold, color: Color(0xFF065F46))),
                  ],
                ),
                const SizedBox(height: 8),
                for (String adv in res.advantages)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 3.0),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Icon(Icons.add_circle, color: Color(0xFF10B981), size: 14),
                        const SizedBox(width: 8),
                        Expanded(child: Text(adv, style: const TextStyle(fontSize: 12, height: 1.3))),
                      ],
                    ),
                  ),
                const Divider(height: 24),
                const Row(
                  children: [
                    Icon(Icons.cancel_outlined, color: Color(0xFFEF4444), size: 20),
                    SizedBox(width: 8),
                    Text('Disadvantages & Risks (Cons)', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold, color: Color(0xFF991B1B))),
                  ],
                ),
                const SizedBox(height: 8),
                for (String dis in res.disadvantages)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 3.0),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Icon(Icons.remove_circle, color: Color(0xFFEF4444), size: 14),
                        const SizedBox(width: 8),
                        Expanded(child: Text(dis, style: const TextStyle(fontSize: 12, height: 1.3))),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.alt_route_rounded, color: Color(0xFF0F766E), size: 20),
                    SizedBox(width: 8),
                    Text('Connectivity & Key Hubs', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
                  ],
                ),
                const SizedBox(height: 12),
                _buildTransitTile(Icons.flight_takeoff_rounded, 'Coimbatore International Airport', '${res.distAirportKm.toStringAsFixed(1)} km'),
                _buildTransitTile(Icons.train_rounded, 'Coimbatore Junction Railway Station', '${res.distRailwayKm.toStringAsFixed(1)} km'),
                _buildTransitTile(Icons.directions_bus_rounded, 'Gandhipuram Central Bus Stand', '${res.distGandhipuramKm.toStringAsFixed(1)} km'),
                _buildTransitTile(Icons.business_center_rounded, 'Nearest Major IT Park / TIDEL Hub', '${res.distItHubKm.toStringAsFixed(1)} km'),
                const Divider(height: 16),
                Text('Nearby Top College: ${res.nearestCollege}', style: const TextStyle(fontSize: 12, color: Color(0xFF334155))),
                const SizedBox(height: 4),
                Text('Nearby Top Hospital: ${res.nearestHospital}', style: const TextStyle(fontSize: 12, color: Color(0xFF334155))),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Card(
          color: const Color(0xFFF0FDF4),
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.trending_up_rounded, color: Color(0xFF15803D), size: 22),
                    SizedBox(width: 8),
                    Text('Future Appreciation Forecast', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold, color: Color(0xFF14532D))),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: const Color(0xFFBBF7D0)),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('3-Yr Forecast (+${res.cagr3Yr.toStringAsFixed(1)}% CAGR)', style: const TextStyle(fontSize: 10, color: Color(0xFF15803D), fontWeight: FontWeight.bold)),
                            const SizedBox(height: 4),
                            Text(_formatIndianCurrency(res.futureValuation3Yr), style: const TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: const Color(0xFFBBF7D0)),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('5-Yr Forecast (+${res.cagr5Yr.toStringAsFixed(1)}% CAGR)', style: const TextStyle(fontSize: 10, color: Color(0xFF15803D), fontWeight: FontWeight.bold)),
                            const SizedBox(height: 4),
                            Text(_formatIndianCurrency(res.futureValuation5Yr), style: const TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                const Text('Surrounding Infrastructure Growth Catalysts:', style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: Color(0xFF166534))),
                const SizedBox(height: 6),
                Wrap(
                  spacing: 6,
                  runSpacing: 4,
                  children: res.appreciationCatalysts.map((cat) {
                    return Chip(
                      label: Text(cat, style: const TextStyle(fontSize: 10, color: Color(0xFF14532D))),
                      backgroundColor: Colors.white,
                      visualDensity: VisualDensity.compact,
                      side: const BorderSide(color: Color(0xFF86EFAC)),
                    );
                  }).toList(),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildTransitTile(IconData icon, String title, String dist) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4.0),
      child: Row(
        children: [
          Icon(icon, size: 16, color: const Color(0xFF0F766E)),
          const SizedBox(width: 8),
          Expanded(child: Text(title, style: const TextStyle(fontSize: 12))),
          Text(dist, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 12)),
        ],
      ),
    );
  }
}
