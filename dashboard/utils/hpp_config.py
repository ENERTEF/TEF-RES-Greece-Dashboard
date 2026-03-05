
class HPPConfig:
    """Configuration class for HPP-specific settings."""
    
    # Define which tabs are available for each HPP
    AVAILABLE_TABS = {
        'asomata': ['production', 'water_management', 'units', 'efficiency', 'data'],
        'ilarionas': ['production', 'reservoir', 'inflow', 'balance', 'data'],
        'makrochori': ['production', 'units', 'flow', 'performance', 'data']
    }
    
    # Define column mappings for common metrics
    COLUMN_MAPPINGS = {
        'asomata': {
            'production_total': 'production_hpp_total_mwh',
            'peak_power': 'peak_mw',
            'unit_1_production': 'production_unit_i_mwh',
            'unit_2_production': 'production_unit_ii_mwh',
            'unit_3_production': None,
            'unit_1_hours': 'hours_operation_unit_i',
            'unit_2_hours': 'hours_operation_unit_ii',
            'unit_3_hours': None,
            'unit_1_starts': 'starts_unit_i',
            'unit_2_starts': 'starts_unit_ii',
            'unit_3_starts': None,
            'reservoir_level': 'reservoir_water_level_m',
            'has_efficiency_data': True,
            'has_water_management': True,
        },
        'ilarionas': {
            'production_total': None,
            'peak_power': None,
            'unit_1_production': None,
            'unit_2_production': None,
            'unit_3_production': None,
            'reservoir_level': 'reservoir_water_level_m',
            'has_efficiency_data': False,
            'has_water_management': False,
        },
        'makrochori': {
            'production_total': 'production_hpp_total_mwh',
            'peak_power': 'peak_mw',
            'unit_1_production': 'production_unit_i_mwh',
            'unit_2_production': 'production_unit_ii_mwh',
            'unit_3_production': 'production_unit_iii_mwh',
            'unit_1_hours': 'hours_operation_unit_i',
            'unit_2_hours': 'hours_operation_unit_ii',
            'unit_3_hours': 'hours_operation_unit_iii',
            'unit_1_starts': 'starts_unit_i',
            'unit_2_starts': 'starts_unit_ii',
            'unit_3_starts': 'starts_unit_iii',
            'reservoir_level': None,
            'has_efficiency_data': False,
            'has_water_management': False,
        }
    }

    # Display information for the HPPs
    DISPLAY_INFO = {
        'asomata': {
            'full_name': 'Asomata Hydroelectric Power Station Analytics',
            'title': 'Asomata Hydroelectric Power Plant',
            'subtitle': '2-Unit Pumped Storage Plant with Reservoir',
            'plant_type': '2 Units | Pumped Storage | Reservoir & Regulating Lake | Sfikia System',
            'kpi_config': [
                {
                    'label': 'Total Production',
                    'key': 'total_production',
                    'format': '{:.1f} GWh',
                    'help': 'Total energy production in gigawatt-hours'
                },
                {
                    'label': 'Avg Production per Year',
                    'key': 'avg_yearly_production',
                    'format': '{:.1f} GWh',
                    'help': 'Average annual production'
                },
                {
                    'label': 'Avg Peak Power',
                    'key': 'avg_peak',
                    'format': '{:.1f} MW',
                    'help': 'Average peak power capacity'
                },
                {
                    'label': 'Avg Turbine Efficiency',
                    'key': 'avg_efficiency',
                    'format': '{:.1f}%',
                    'help': 'Average turbine efficiency percentage'
                }
            ]
        },
        'ilarionas': {
            'full_name': 'Ilarionas Hydroelectric Power Station Analytics',
            'title': 'Ilarionas Hydroelectric Power Plant',
            'subtitle': 'Single-Unit Plant with Hydrological Monitoring',
            'plant_type': '1 Unit | Reservoir Management | Hydrological Monitoring',
            'kpi_config': [
                {
                    'label': 'Avg Reservoir Level',
                    'key': 'avg_water_level',
                    'format': '{:.1f} m',
                    'help': 'Average reservoir water level'
                },
                {
                    'label': 'Total Natural Inflow',
                    'key': 'total_inflow',
                    'format': '{:.1f} M m³',
                    'help': 'Total natural water inflow in million cubic meters'
                },
                {
                    'label': 'Total Production Water',
                    'key': 'total_production_water',
                    'format': '{:.1f} M m³',
                    'help': 'Total water used for production in million cubic meters'
                },
                {
                    'label': 'Total Overflow',
                    'key': 'total_overflow',
                    'format': '{:.1f} M m³',
                    'help': 'Total water overflow in million cubic meters'
                }
            ]
        },
        'makrochori': {
            'full_name': 'Makrochori Hydroelectric Power Station Analytics',
            'title': 'Makrochori Hydroelectric Power Station',
            'subtitle': '3-Unit Run-of-River Plant with Flow Control',
            'plant_type': '3 Units | Run-of-River | Flow Regulation',
            'kpi_config': [
                {
                    'label': 'Total Production',
                    'key': 'total_production_gwh',
                    'format': '{:.1f} GWh',
                    'help': 'Total energy production in gigawatt-hours'
                },
                {
                    'label': 'Avg Production per Year',
                    'key': 'avg_yearly_production',
                    'format': '{:.1f} GWh',
                    'help': 'Average annual production'
                },
                {
                    'label': 'Avg Peak Power',
                    'key': 'avg_peak',
                    'format': '{:.1f} MW',
                    'help': 'Average peak power capacity'
                }
            ]
        }
    }

    @staticmethod
    def get_display_info(hpp_name):
        """Get display configuration for an HPP."""
        return HPPConfig.DISPLAY_INFO.get(hpp_name.lower(), {})
    
    @staticmethod
    def get_tabs(hpp_name):
        """Get available tabs for an HPP."""
        return HPPConfig.AVAILABLE_TABS.get(hpp_name.lower(), [])
    
    @staticmethod
    def get_column(hpp_name, metric):
        """Get the actual column name for a metric."""
        mappings = HPPConfig.COLUMN_MAPPINGS.get(hpp_name.lower(), {})
        return mappings.get(metric)
    
    @staticmethod
    def has_column(hpp_name, metric):
        """Check if HPP has data for a metric."""
        col = HPPConfig.get_column(hpp_name, metric)
        return col is not None
