#!/usr/bin/env python3
"""
Complete 5G NR simulation and analysis runner
Runs all scenarios and generates required plots
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def run_simulation_scenario(ns3_dir: str, n_ues: int, is_multi_user: bool) -> bool:
    """Run a single simulation scenario"""
    try:
        scenario_type = "MU" if is_multi_user else "SU"
        print(f"\n🔄 Running {scenario_type} simulation with {n_ues} UEs...")
        
        # Run simulation
        multi_user_flag = "1" if is_multi_user else "0"
        sim_cmd = f"cd {ns3_dir} && ./ns3 run scratch/5g_nr_simulation -- --nUes={n_ues} --multiUser={multi_user_flag}"
        
        start_time = time.time()
        result = subprocess.run(sim_cmd, shell=True, capture_output=True, text=True)
        end_time = time.time()
        
        if result.returncode == 0:
            print(f"✅ {scenario_type} simulation completed in {end_time - start_time:.2f} seconds")
            return True
        else:
            print(f"❌ {scenario_type} simulation failed")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error running {scenario_type} simulation: {e}")
        return False

def run_all_scenarios(ns3_dir: str = "../ns-3.45"):
    """Run all simulation scenarios"""
    print("🚀 Starting comprehensive 5G NR simulation...")
    
    # UE counts to simulate
    ue_counts = [5, 10, 15, 20, 25, 30]
    successful_scenarios = 0
    total_scenarios = len(ue_counts) * 2  # SU and MU for each UE count
    
    for n_ues in ue_counts:
        # Single User scenario
        if run_simulation_scenario(ns3_dir, n_ues, False):
            successful_scenarios += 1
        
        # Multi User scenario  
        if run_simulation_scenario(ns3_dir, n_ues, True):
            successful_scenarios += 1
        
        # Small delay between simulations
        time.sleep(2)
    
    print(f"\n📊 Simulation Summary: {successful_scenarios}/{total_scenarios} scenarios successful")
    return successful_scenarios == total_scenarios

def generate_analysis_plots():
    """Generate all analysis plots"""
    print("\n📈 Generating analysis plots...")
    
    try:
        # Run data analysis
        analysis_cmd = "python analysis/data_analysis.py"
        result = subprocess.run(analysis_cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Analysis plots generated successfully!")
            print("📁 Plots saved in: results/plots/")
            return True
        else:
            print(f"❌ Analysis failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error generating analysis: {e}")
        return False

def main():
    """Main function"""
    print("=" * 60)
    print("5G NR Complete Simulation and Analysis")
    print("=" * 60)
    
    # Check if NS-3 directory exists
    ns3_dir = "../ns-3.45"
    if not Path(ns3_dir).exists():
        print(f"❌ NS-3 directory not found: {ns3_dir}")
        print("Please update the ns3_dir path in this script")
        sys.exit(1)
    
    # Check if NS-3 is built
    build_dir = Path(ns3_dir) / "build"
    if not build_dir.exists():
        print(f"❌ NS-3 build directory not found: {build_dir}")
        print("Please build NS-3 first: cd {ns3_dir} && ./ns3 build")
        sys.exit(1)
    
    # Check if simulation file exists
    sim_file = Path("simulation/5g_nr_simulation.cc")
    if not sim_file.exists():
        print(f"❌ Simulation file not found: {sim_file}")
        sys.exit(1)
    
    # Copy simulation file to NS-3 scratch directory
    print("📁 Copying simulation file to NS-3 scratch directory...")
    scratch_dir = Path(ns3_dir) / "scratch"
    import shutil
    shutil.copy2(sim_file, scratch_dir / "5g_nr_simulation.cc")
    
    # Build simulation
    print("🔨 Building simulation...")
    build_cmd = f"cd {ns3_dir} && ./ns3 build"
    result = subprocess.run(build_cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Build failed: {result.stderr}")
        sys.exit(1)
    
    print("✅ Build completed successfully!")
    
    # Run all scenarios
    if run_all_scenarios(ns3_dir):
        print("\n🎉 All simulations completed successfully!")
        
        # Generate analysis plots
        if generate_analysis_plots():
            print("\n🎯 Complete analysis finished!")
            print("\n📋 Generated plots:")
            print("  1. Total throughput vs UEs (SU vs MU)")
            print("  2. Average throughput per UE")
            print("  3. SU vs MU comparison")
            print("  4. Jain's Fairness Index")
            print("  5. CDF throughput distribution")
            print("  6. Performance dashboard")
            print("\n📁 Results available in:")
            print("  - Simulation results: results/*.txt")
            print("  - Analysis plots: results/plots/*.png")
            print("  - NetAnim file: 5g_nr_animation.xml")
        else:
            print("\n⚠️  Simulations completed but analysis failed")
    else:
        print("\n❌ Some simulations failed. Check the output above for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
