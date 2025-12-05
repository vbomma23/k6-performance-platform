# Better Data Organization Structure for 314+ APIs

data/api_test_data/
├── 📁 config/                    # Framework configuration
│   ├── organization_schema.json
│   ├── category_index.json
│   ├── performance_config.json
│   └── bulk_api_template.json
│
├── 📁 profiles/                  # Load testing profiles
│   ├── load_profiles.json
│   ├── load_test_profiles.json
│   └── custom_scenarios.json
│
├── 📁 core_apis/                 # Priority 1 - Business Critical (50% load weight)
│   ├── appointments.json
│   ├── patients.json
│   └── doctors.json
│
├── 📁 business_apis/             # Priority 2 - Standard Operations (35% load weight)
│   ├── billing.json
│   ├── prescriptions.json
│   ├── medical_records.json
│   └── insurance.json
│
├── 📁 support_apis/              # Priority 3 - Administrative (15% load weight)
│   ├── reports.json
│   └── authentication.json
│
├── 📁 variations/                # API test variations
│   ├── core_variations.json
│   ├── business_variations.json
│   └── load_test_variations.json
│
├── 📁 generated/                 # Auto-generated test data
│   ├── timestamps.json
│   ├── healthcare_ids.json
│   └── realistic_data.json
│
└── 📁 backup/                    # Backup files (existing)
