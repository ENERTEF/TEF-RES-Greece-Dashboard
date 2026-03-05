import os
import sys
import warnings
from pathlib import Path
warnings.filterwarnings('ignore')

# Add project root to path
current_dir = os.path.dirname(os.path.realpath(__file__))
sys.path.append(str(Path(current_dir).parent))

from config import (
    HPP_DATA_PATHS, 
    HPP_PREPROCESSING_CONFIGS, 
    WIND_PREPROCESSING_CONFIG,
    PV_PREPROCESSING_CONFIG,
)
from preprocessing.utils import process_hpp
from preprocessing.wind import process_wind_data
from preprocessing.pv import process_pv_data

def process_hpp_data():
    """Process all HPP (Hydroelectric Power Plant) data."""
    print("="*80)
    print("HPP DATA CONSOLIDATION")
    print("="*80)
    
    hpp_list = list(HPP_PREPROCESSING_CONFIGS.keys())
    print(f"\nConfigured HPPs: {', '.join(hpp_list)}")
    print()
    
    successful = []
    failed = []
    
    for hpp_name in hpp_list:
        # Check if HPP is in data paths configuration
        if hpp_name not in HPP_DATA_PATHS:
            print(f"\nSkipping {hpp_name} - not found in HPP_DATA_PATHS configuration")
            failed.append(hpp_name)
            continue
        
        # Process the HPP
        success = process_hpp(hpp_name, HPP_PREPROCESSING_CONFIGS[hpp_name], HPP_DATA_PATHS[hpp_name])
        
        if success:
            successful.append(hpp_name)
        else:
            failed.append(hpp_name)
    
    return successful, failed


def process_wind_farm_data():
    """Process wind farm data."""
    print("\n" + "="*80)
    print("WIND FARM DATA PROCESSING")
    print("="*80)
    
    # Process wind data
    success = process_wind_data(WIND_PREPROCESSING_CONFIG)
    
    return success


def process_pv_system_data():
    """Process photovoltaic system data."""
    print("\n" + "="*80)
    print("PHOTOVOLTAIC SYSTEM DATA PROCESSING")
    print("="*80)
    
    # Process PV data
    success = process_pv_data(PV_PREPROCESSING_CONFIG)
    
    return success


def main():
    """Main execution function."""
    print("\n" + "="*80)
    print("RES DATA PREPROCESSING PIPELINE")
    print("="*80)
    print("\nProcessing renewable energy system data:")
    print("  - Hydroelectric Power Plants (HPPs)")
    print("  - Wind Farms")
    print("  - Photovoltaic Systems")
    print()
    
    results = {
        'hpp': {'successful': [], 'failed': []},
        'wind': {'successful': [], 'failed': []},
        'pv': {'successful': [], 'failed': []},
    }
    
    # ========================================
    # 1. Process HPP Data
    # ========================================
    print("\n" + "─"*80)
    print("PHASE 1: HYDROELECTRIC POWER PLANTS")
    print("─"*80)
    
    hpp_success, hpp_failed = process_hpp_data()
    results['hpp']['successful'] = hpp_success
    results['hpp']['failed'] = hpp_failed
    
    # ========================================
    # 2. Process Wind Data
    # ========================================
    print("\n" + "─"*80)
    print("PHASE 2: WIND FARMS")
    print("─"*80)
    
    wind_success = process_wind_farm_data()
    if wind_success:
        results['wind']['successful'].append('wind_farm')
    else:
        results['wind']['failed'].append('wind_farm')
    
    # ========================================
    # 3. Process PV Data
    # ========================================
    print("\n" + "─"*80)
    print("PHASE 3: PHOTOVOLTAIC SYSTEMS")
    print("─"*80)
    
    pv_success = process_pv_system_data()
    if pv_success:
        results['pv']['successful'].append('pv_system')
    else:
        results['pv']['failed'].append('pv_system')
    
    # ========================================
    # Final Summary
    # ========================================
    print("\n" + "="*80)
    print("PROCESSING COMPLETE - SUMMARY")
    print("="*80)
    
    # HPP Summary
    print("\n Hydroelectric Power Plants:")
    print(f"    Successfully processed: {len(results['hpp']['successful'])} HPPs")
    if results['hpp']['successful']:
        for hpp in results['hpp']['successful']:
            print(f"      - {hpp}")
    
    if results['hpp']['failed']:
        print(f"   - Failed to process: {len(results['hpp']['failed'])} HPPs")
        for hpp in results['hpp']['failed']:
            print(f"      - {hpp}")
    
    # Wind Summary
    print("\n  Wind Farms:")
    if results['wind']['successful']:
        print(f"    Successfully processed: {len(results['wind']['successful'])} farm(s)")
        for farm in results['wind']['successful']:
            print(f"      - {farm}")
    elif results['wind']['failed']:
        print(f"   - Failed to process: {len(results['wind']['failed'])} farm(s)")
        for farm in results['wind']['failed']:
            print(f"      - {farm}")
    else:
        print("    - No wind farms processed")
    
    # PV Summary
    print("\n  Photovoltaic Systems:")
    if results['pv']['successful']:
        print(f"    Successfully processed: {len(results['pv']['successful'])} system(s)")
        for system in results['pv']['successful']:
            print(f"      - {system}")
    elif results['pv']['failed']:
        print(f"    Failed to process: {len(results['pv']['failed'])} system(s)")
        for system in results['pv']['failed']:
            print(f"      - {system}")
    else:
        print("    - No PV systems processed")
    
    # Overall status
    total_success = len(results['hpp']['successful']) + len(results['wind']['successful']) + len(results['pv']['successful'])
    total_failed = len(results['hpp']['failed']) + len(results['wind']['failed']) + len(results['pv']['failed'])
    
    print("\n" + "─"*80)
    print(f"Overall: {total_success} successful, {total_failed} failed")
    print("="*80 + "\n")
    
    return total_failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)