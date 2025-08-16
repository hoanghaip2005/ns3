#!/usr/bin/env python3
"""
Automated 5G NR simulation runner
"""

import os
import sys
import subprocess
import time
import argparse
from pathlib import Path
from config.simulation_config import get_config, SimulationConfig

class SimulationRunner:
    """Automated runner for 5G NR simulations"""
    
    def __init__(self, ns3_dir: str = "../ns-3.45"):
        self.ns3_dir = Path(ns3_dir).resolve()
        self.current_dir = Path.cwd()
        self.config = get_config('comprehensive')
        
        # Check if NS-3 directory exists
        if not self.ns3_dir.exists():
            raise FileNotFoundError(f"NS-3 directory not found: {self.ns3_dir}")
        
        # Check if NS-3 is built
        self.build_dir = self.ns3_dir / "build"
        if not self.build_dir.exists():
            raise FileNotFoundError(f"NS-3 build directory not found: {self.build_dir}")
    
    def build_simulation(self) -> bool:
        """Build the simulation executable"""
        try:
            print("Building 5G NR simulation...")
            
            # Copy simulation file to NS-3 scratch directory
            scratch_dir = self.ns3_dir / "scratch"
            sim_file = self.current_dir / "simulation" / "5g_nr_simulation.cc"
            
            if not sim_file.exists():
                print(f"Simulation file not found: {sim_file}")
                return False
            
            # Copy to scratch directory
            import shutil
            shutil.copy2(sim_file, scratch_dir / "5g_nr_simulation.cc")
            
            # Build using NS-3 build system
            build_cmd = f"cd {self.ns3_dir} && ./ns3 build"
            print(f"Running: {build_cmd}")
            
            result = subprocess.run(build_cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("Build completed successfully!")
                return True
            else:
                print(f"Build failed with error: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error during build: {e}")
            return False
    
    def run_simulation_scenario(self, n_ues: int, is_multi_user: bool) -> bool:
        """Run a single simulation scenario"""
        try:
            scenario_type = "MU" if is_multi_user else "SU"
            print(f"\nRunning {scenario_type} simulation with {n_ues} UEs...")
            
            # Run simulation with proper command line arguments
            multi_user_flag = "1" if is_multi_user else "0"
            sim_cmd = f"cd {self.ns3_dir} && ./ns3 run scratch/5g_nr_simulation -- --nUes={n_ues} --multiUser={multi_user_flag}"
            print(f"Command: {sim_cmd}")
            
            start_time = time.time()
            result = subprocess.run(sim_cmd, shell=True, capture_output=True, text=True)
            end_time = time.time()
            
            if result.returncode == 0:
                print(f"{scenario_type} simulation completed in {end_time - start_time:.2f} seconds")
                return True
            else:
                print(f"{scenario_type} simulation failed with error: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error running {scenario_type} simulation: {e}")
            return False
    
    def run_all_scenarios(self) -> bool:
        """Run all configured simulation scenarios"""
        try:
            print("Starting comprehensive 5G NR simulation...")
            print(f"Configuration: {self.config}")
            
            # Build first
            if not self.build_simulation():
                return False
            
            # Run scenarios
            scenarios = self.config.get_simulation_scenarios()
            successful_scenarios = 0
            total_scenarios = len(scenarios)
            
            for scenario in scenarios:
                success = self.run_simulation_scenario(
                    scenario['n_ues'], 
                    scenario['is_multi_user']
                )
                
                if success:
                    successful_scenarios += 1
                
                # Small delay between simulations
                time.sleep(1)
            
            print(f"\nSimulation completed: {successful_scenarios}/{total_scenarios} scenarios successful")
            return successful_scenarios == total_scenarios
            
        except Exception as e:
            print(f"Error running simulations: {e}")
            return False
    
    def run_specific_scenario(self, n_ues: int, is_multi_user: bool) -> bool:
        """Run a specific simulation scenario"""
        try:
            # Build first
            if not self.build_simulation():
                return False
            
            # Run specific scenario
            return self.run_simulation_scenario(n_ues, is_multi_user)
            
        except Exception as e:
            print(f"Error running specific scenario: {e}")
            return False
    
    def cleanup(self):
        """Clean up temporary files"""
        try:
            # Remove simulation file from scratch
            scratch_file = self.ns3_dir / "scratch" / "5g_nr_simulation.cc"
            if scratch_file.exists():
                scratch_file.unlink()
                print("Cleaned up scratch directory")
        except Exception as e:
            print(f"Error during cleanup: {e}")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="5G NR Simulation Runner")
    parser.add_argument("--ns3-dir", default="../ns-3.45", help="Path to NS-3 directory")
    parser.add_argument("--config", default="comprehensive", choices=["basic", "comprehensive", "performance_test"], 
                       help="Simulation configuration")
    parser.add_argument("--ues", type=int, help="Specific number of UEs to simulate")
    parser.add_argument("--multi-user", action="store_true", help="Run multi-user simulation")
    parser.add_argument("--single-user", action="store_true", help="Run single-user simulation")
    parser.add_argument("--cleanup", action="store_true", help="Clean up after simulation")
    
    args = parser.parse_args()
    
    try:
        # Initialize runner
        runner = SimulationRunner(args.ns3_dir)
        
        if args.ues:
            # Run specific scenario
            is_multi_user = args.multi_user if args.multi_user else (not args.single_user)
            success = runner.run_specific_scenario(args.ues, is_multi_user)
        else:
            # Run all scenarios
            success = runner.run_all_scenarios()
        
        if success:
            print("\n🎉 All simulations completed successfully!")
            print("📊 Results are available in the 'results/' directory")
            print("📈 Run 'python analysis/data_analysis.py' to generate plots")
        else:
            print("\n❌ Some simulations failed. Check the output above for details.")
            sys.exit(1)
        
        # Cleanup if requested
        if args.cleanup:
            runner.cleanup()
            
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
