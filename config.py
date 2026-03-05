import os

ROOT_DIR = os.path.dirname(os.path.realpath(__file__))
DATA_DIR = os.path.join(ROOT_DIR, 'data')
PPC_DATA_DIR = os.path.join(DATA_DIR, 'PPC')
REPORT_DIR = os.path.join(DATA_DIR, 'report')

HPP_DATA_PATHS = {
    'asomata': {
        'input': os.path.join(PPC_DATA_DIR, 'HPP', 'Ασωματα'),
        'output': os.path.join(DATA_DIR, 'consolidated', 'hpp', 'asomata.csv'),
        'type': 'hpp',
        'name': 'Asomata HPP',
        'description': '2-unit hydroelectric plant with reservoir and regulating lake'
    },
    'makrochori': {
        'input': os.path.join(PPC_DATA_DIR, 'HPP', 'Μαρκοχώρι'),
        'output': os.path.join(DATA_DIR, 'consolidated', 'hpp', 'makrochori.csv'),
        'type': 'hpp',
        'name': 'Makrochori HPP',
        'description': '3-unit hydroelectric plant with flow regulation'
    },
    'ilarionas': {
        'input': os.path.join(PPC_DATA_DIR, 'HPP', 'Ιλαρίωνας'),
        'output': os.path.join(DATA_DIR, 'consolidated', 'hpp', 'ilarionas.csv'),
        'type': 'hpp',
        'name': 'Ilarionas HPP',
        'description': 'Single-unit hydroelectric plant with multi-sheet Excel data format'
    }
}

HPP_PREPROCESSING_CONFIGS = {
    'asomata': {
        'num_units': 2,
        'unit_names': ['unit_i', 'unit_ii'],
        'has_reservoir': True,
        'has_regulating_lake': True,
        'has_original_data_folder': True,
        'has_sfikia': True,
        'column_mapping': {
            # Production columns (units + total)
            'production': [1, 2, 3],  # Unit I, Unit II, Total
            # Auxiliaries consumption
            'aux_consumption': [4, 5, 6],  # Unit I, Unit II, Grid
            # Net production and operation
            'net_production': 7,
            'peak_mw': 8,
            'hours_operation': [9, 10],  # Unit I, Unit II
            # Downtime (maintenance + failure, plant + outside)
            'downtime': {
                'unit_i': [11, 12, 13, 14],  # Maint plant, Maint outside, Fail plant, Fail outside
                'unit_ii': [15, 16, 17, 18],
            },
            # Number of starts
            'starts': [19, 20],  # Unit I, Unit II
            # Reservoir data
            'reservoir': [23, 24],  # Level (m), Content (1000m³)
            # Regulating lake
            'regulating_lake': [25, 26],  # Level (m), Content (1000m³)
            # Water management
            'water_management': [27, 28, 29, 30, 31],  # Saved, Catchment, Consumption, Specific, Efficiency
            # Sfikia
            'sfikia': [32, 33, 34, 35],  # Production, Pumped, Natural inflow, Losses
            # Additional metrics
            'additional': [37, 38],  # Flow (m³/s), Total water (1000m³)
        }
    },
    'makrochori': {
        'num_units': 3,
        'unit_names': ['unit_i', 'unit_ii', 'unit_iii'],
        'has_reservoir': False,
        'has_regulating_lake': False,
        'has_original_data_folder': False,
        'has_sfikia': False,
        'column_mapping': {
            # Production columns (units + total + station + grid)
            'production': [1, 2, 3, 4, 5, 6],  # Unit I, II, III, Station, Auxiliary, Grid
            # Net production and peak
            'net_production': 6,
            'peak_mw': 7,
            # Hours of operation
            'hours_operation': [8, 9, 10],  # Unit I, II, III
            # Downtime hours (maintenance + failure for each unit)
            'downtime': {
                'unit_i': [11, 12, 13, 14],  # Maint plant, Maint outside, Fail plant, Fail outside
                'unit_ii': [15, 16, 17, 18],
                'unit_iii': [19, 20, 21, 22],
            },
            # Number of starts
            'starts': [23, 24, 25],  # Unit I, II, III
            # Water levels and flow
            'water_levels': [26, 27, 28],  # Upstream level, Downstream level, Net head
            # Flow data
            'flow_data': [29, 30, 31, 32],  # Average flow, Min flow, Max flow, Total volume
        }
    },
    'ilarionas': {
        'num_units': 1,
        'unit_names': ['unit_i'],
        'has_reservoir': True,
        'has_regulating_lake': False,
        'has_original_data_folder': False,
        'has_sfikia': False,
        'file_format': 'multi_sheet_xlsx',  # Special format: years as sheets, months as columns
        'column_mapping': {
            # Column structure: Two months side by side (0-7 for month 1, 8-15 for month 2)
            # Within each month block (offsets are added to base column per month):
            'day': 0,  # Day number (Α/Α)
            'water_level': 1,  # ΣΤΑΘΜΗ (m)
            'avg_natural_inflow': 2,  # ΜΕΣΗ ΦΥΣΙΚΗ ΕΙΣΡΟΗ m3/s
            'daily_natural_inflow': 3,  # ΗΜΕΡΗΣΙΑ ΦΥΣΙΚΗ ΕΙΣΡΟΗ m3
            'hpp_production_water': 4,  # ΝΕΡΑ ΠΑΡΑΓΩΓΗΣ ΥΗΣ m3 x 103
            'small_hpp_production_water': 5,  # ΝΕΡΑ ΠΑΡΑΓΩΓΗΣ ΜΥΗΣ m3
            'overflow_outflow': 6,  # ΕΚΡΟΗ ΝΕΡΟΥ Χ.Π.Ε.
            'overflow': 7,  # ΥΠΕΡΧΕΙΛΙΣΗ m3 x 103
        }
    }
}

WIND_PREPROCESSING_CONFIG = {
    'source_dir': os.path.join(PPC_DATA_DIR, 'Wind'),
    'output_dir': os.path.join(DATA_DIR, 'consolidated', 'wind'),
    'report_dir': os.path.join(REPORT_DIR, 'wind'),
    
    # File patterns
    'scada_pattern': 'SCADA_DATA_*.xlsx',
    'alarm_pattern': 'PPC ALARM LOG.xlsx',
    
    # Turbine identifiers in data
    'turbine_prefixes': ['KR01', 'KR02', 'KR03', 'KR04'],
    
    # SCADA column patterns (turbine-specific format: KR01_, KR02_, etc.)
    # Pattern will be: turbine_prefix + pattern_string
    'scada_column_patterns': {
        # Wind measurements
        'wind_direction': '_Ambient WindDir Absolute Avg.',
        'wind_speed': '_Ambient WindSpeed Avg.',
        'temperature': '_Ambient Temp. Avg.',
        
        # Blade and rotor
        'pitch_angle': '_Blades PitchAngle Avg.',
        'rotor_rpm': '_Rotor RPM Avg.',
        'nacelle_direction': '_Avg. direction',
        
        # Generator
        'generator_phase1_temp': '_Generator Phase1 Temp. Avg.',
        'generator_phase2_temp': '_Generator Phase2 Temp. Avg.',
        'generator_phase3_temp': '_Generator Phase3 Temp. Avg.',
        'generator_rpm': '_Generator RPM Avg.',
        'generator_bearing_temp': '_Generator Bearing Temp. Avg.',
        'generator_bearing2_temp': '_Generator Bearing2 Temp. Avg.',
        
        # Power
        'active_power': '_Total Active power',
        'reactive_power': '_Total reactive power',
        'power_reference': '_ProductionProductionManagerActivePowerReference',
        'possible_power': '_Grid Production PossiblePower Avg.',
        
        # Grid
        'grid_frequency': '_Grid Production Frequency Avg.',
        'grid_cosphi': '_Grid Production CosPhi Avg.',
        
        # Grid - Phase 1
        'grid_current_phase1': '_Grid Production CurrentPhase1 Avg.',
        'grid_voltage_phase1': '_Grid Production VoltagePhase1 Avg.',
        
        # Grid - Phase 2
        'grid_current_phase2': '_Grid Production CurrentPhase2 Avg.',
        'grid_voltage_phase2': '_Grid Production VoltagePhase2 Avg.',
        
        # Grid - Phase 3
        'grid_current_phase3': '_Grid Production CurrentPhase3 Avg.',
        'grid_voltage_phase3': '_Grid Production VoltagePhase3 Avg.',
        
        # Gearbox
        'gear_bearing_temp': '_Gear Bearing Temp. Avg.',
        'gear_oil_temp': '_Gear Oil Temp. Avg.',
    },
    
    # Alarm log columns
    'alarm_columns': {
        'turbine_id': ['Turbine'],
        'category': ['Category'],
        'duration': ['Duration'],
        'total': ['Total'],
        'event': ['Event'],
        'event_text': ['Event text'],
        'lost_kwh': ['Lost kWh'],
        'total_kwh': ['Total kWh'],
        'comment': ['Comment'],
        'parameter1': ['Parameter1'],
        'parameter2': ['Parameter2'],
        'responsible_source': ['ResponsibleSourceTitle'],
        'timestamp_start': ['Time from'],
        'timestamp_end': ['Time to'],
        'source_year': ['source_year'],
    },
    
    # Data processing rules
    'processing': {
        'resample_frequency': '10T',  # 10 minutes (typical SCADA interval)
        
        # Derived calculations
        'calculated_fields': {
            'capacity_factor': True,  # (actual_power / rated_power) * 100
            'availability_factor': True,  # time available / total time
            'power_curve_deviation': True,  # actual vs theoretical power
        },
    },
    
    # Output configuration
    'output': {
        'consolidated_file': 'wind_farm_consolidated.csv',
        'turbine_summary_file': 'wind_farm_turbine_summary.csv',
        'alarm_file': 'wind_farm_alarms.csv',
        'daily_aggregate_file': 'wind_farm_daily.csv',
    }
}

# PV Farm Configuration for Bitakos
PV_PREPROCESSING_CONFIG = {
    'source_dir': os.path.join(PPC_DATA_DIR, 'PV'),
    'output_dir': os.path.join(DATA_DIR, 'consolidated', 'pv'),
    '15min_dirname': '15min_resolution',
    'hourly_dirname': 'hourly_resolution',
    'daily_dirname': 'daily_resolution',
    'report_dir': os.path.join(REPORT_DIR, 'pv'),
    
    # File patterns for different data types
    'inverter_pattern': 'Inverter*.csv',
    'sensor_pattern': 'Sensor*.csv',
    'site_pattern': 'Site*.csv',
    'string_current_pattern': 'String*Current*.csv',
    'string_energy_pattern': 'String*Energy*.csv',
    'soiling_pattern': '*oiling*.csv',
    
    'output': {
        'consolidated_file': 'pv_farm_consolidated.csv',
        'daily_aggregate_file': 'pv_farm_daily.csv',
        'inverter_summary_file': 'pv_farm_inverter_summary.csv',
    },
}
