#!/usr/bin/env python3
"""
Data analysis and visualization for 5G NR simulation results
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to prevent hanging
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional
import json
import glob
from pathlib import Path

# Set style for better plots
try:
    plt.style.use('seaborn-v0_8')
except:
    plt.style.use('default')  # Fallback to default style
sns.set_palette("husl")

class NrDataAnalyzer:
    """Analyzer for 5G NR simulation data"""
    
    def __init__(self, results_dir: str = "results/"):
        self.results_dir = results_dir
        self.data = {}
        self.loaded = False
        
    def load_results(self) -> bool:
        """Load all simulation results from the results directory"""
        try:
            # Find all result files - fix pattern to match actual file names
            result_files = glob.glob(os.path.join(self.results_dir, "results_*.txt"))
            
            if not result_files:
                print(f"No result files found in {self.results_dir}")
                return False
            
            for file_path in result_files:
                scenario_name = os.path.basename(file_path).replace(".txt", "")
                self.data[scenario_name] = self._parse_result_file(file_path)
            
            self.loaded = True
            print(f"Loaded {len(self.data)} simulation scenarios")
            return True
            
        except Exception as e:
            print(f"Error loading results: {e}")
            return False
    
    def _parse_result_file(self, file_path: str) -> Dict:
        """Parse individual result file"""
        results = {}
        
        try:
            with open(file_path, 'r') as f:
                lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Parse numeric values
                    if key.startswith('UE ') and 'Mbps' in value:
                        try:
                            # Extract UE number and throughput - handle "UE X:" format
                            ue_part = key[3:]  # Remove "UE " prefix
                            if ue_part.isdigit():
                                ue_num = int(ue_part)
                                throughput = float(value.replace(' Mbps', ''))
                                if 'throughput_per_ue' not in results:
                                    results['throughput_per_ue'] = {}
                                results['throughput_per_ue'][ue_num] = throughput
                        except (ValueError, IndexError):
                            # Skip malformed lines
                            continue
                    elif 'Total Throughput' in key:
                        try:
                            results['total_throughput'] = float(value.replace(' Mbps', ''))
                        except ValueError:
                            continue
                    elif 'Average Throughput per UE' in key:
                        try:
                            results['avg_throughput_per_ue'] = float(value.replace(' Mbps', ''))
                        except ValueError:
                            continue
                    elif 'Jain\'s Fairness Index' in key:
                        try:
                            results['jain_fairness_index'] = float(value)
                        except ValueError:
                            continue
                    elif 'Number of UEs' in key:
                        try:
                            results['n_ues'] = int(value)
                        except ValueError:
                            continue
                    elif 'Simulation Type' in key:
                        results['simulation_type'] = value
            
            return results
            
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")
            return {}
    
    def calculate_metrics(self) -> Dict:
        """Calculate comprehensive metrics from loaded data"""
        if not self.loaded:
            print("Please load results first")
            return {}
        
        metrics = {
            'scenarios': [],
            'total_throughput': [],
            'avg_throughput_per_ue': [],
            'jain_fairness_index': [],
            'n_ues': [],
            'simulation_type': []
        }
        
        for scenario_name, data in self.data.items():
            if data:
                metrics['scenarios'].append(scenario_name)
                metrics['total_throughput'].append(data.get('total_throughput', 0))
                metrics['avg_throughput_per_ue'].append(data.get('avg_throughput_per_ue', 0))
                metrics['jain_fairness_index'].append(data.get('jain_fairness_index', 0))
                metrics['n_ues'].append(data.get('n_ues', 0))
                metrics['simulation_type'].append(data.get('simulation_type', 'Unknown'))
        
        return metrics
    
    def plot_total_throughput_vs_ues(self, save_path: Optional[str] = None):
        """Plot 1: Total throughput per cell vs number of UEs (SU vs MU)"""
        if not self.loaded:
            print("Please load results first")
            return
        
        metrics = self.calculate_metrics()
        
        # Separate SU and MU data
        su_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'SU' in t]
        mu_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'MU' in t]
        
        su_ues = [metrics['n_ues'][i] for i in su_indices]
        su_throughput = [metrics['total_throughput'][i] for i in su_indices]
        mu_ues = [metrics['n_ues'][i] for i in mu_indices]
        mu_throughput = [metrics['total_throughput'][i] for i in mu_indices]
        
        plt.figure(figsize=(10, 6))
        plt.plot(su_ues, su_throughput, 'o-', label='Single User (SU)', linewidth=2, markersize=8)
        plt.plot(mu_ues, mu_throughput, 's-', label='Multi User (MU)', linewidth=2, markersize=8)
        
        plt.xlabel('Number of UEs', fontsize=12)
        plt.ylabel('Total Throughput (Mbps)', fontsize=12)
        plt.title('Total Throughput per Cell vs Number of UEs (SU vs MU)', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")
        
        plt.close()  # Close figure to free memory
    
    def plot_avg_throughput_per_ue(self, save_path: Optional[str] = None):
        """Plot 2: Average throughput per UE vs number of UEs"""
        if not self.loaded:
            print("Please load results first")
            return
        
        metrics = self.calculate_metrics()
        
        # Separate SU and MU data
        su_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'SU' in t]
        mu_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'MU' in t]
        
        su_ues = [metrics['n_ues'][i] for i in su_indices]
        su_throughput = [metrics['avg_throughput_per_ue'][i] for i in su_indices]
        mu_ues = [metrics['n_ues'][i] for i in mu_indices]
        mu_throughput = [metrics['avg_throughput_per_ue'][i] for i in mu_indices]
        
        plt.figure(figsize=(10, 6))
        plt.plot(su_ues, su_throughput, 'o-', label='Single User (SU)', linewidth=2, markersize=8)
        plt.plot(mu_ues, mu_throughput, 's-', label='Multi User (MU)', linewidth=2, markersize=8)
        
        plt.xlabel('Number of UEs', fontsize=12)
        plt.ylabel('Average Throughput per UE (Mbps)', fontsize=12)
        plt.title('Average Throughput per UE vs Number of UEs', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")
        
        plt.close()  # Close figure to free memory
    
    def plot_su_vs_mu_comparison(self, save_path: Optional[str] = None):
        """Plot 3: Bar chart comparison between SU and MU"""
        if not self.loaded:
            print("Please load results first")
            return
        
        metrics = self.calculate_metrics()
        
        # Group by UE count
        ue_counts = sorted(list(set(metrics['n_ues'])))
        
        su_data = []
        mu_data = []
        
        for n_ues in ue_counts:
            su_idx = next((i for i, (t, n) in enumerate(zip(metrics['simulation_type'], metrics['n_ues'])) 
                         if 'SU' in t and n == n_ues), None)
            mu_idx = next((i for i, (t, n) in enumerate(zip(metrics['simulation_type'], metrics['n_ues'])) 
                         if 'MU' in t and n == n_ues), None)
            
            su_data.append(metrics['total_throughput'][su_idx] if su_idx is not None else 0)
            mu_data.append(metrics['total_throughput'][mu_idx] if mu_idx is not None else 0)
        
        x = np.arange(len(ue_counts))
        width = 0.35
        
        plt.figure(figsize=(12, 6))
        plt.bar(x - width/2, su_data, width, label='Single User (SU)', alpha=0.8)
        plt.bar(x + width/2, mu_data, width, label='Multi User (MU)', alpha=0.8)
        
        plt.xlabel('Number of UEs', fontsize=12)
        plt.ylabel('Total Throughput (Mbps)', fontsize=12)
        plt.title('SU vs MU Performance Comparison', fontsize=14, fontweight='bold')
        plt.xticks(x, ue_counts)
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")
        
        plt.close()  # Close figure to free memory
    
    def plot_jain_fairness_index(self, save_path: Optional[str] = None):
        """Plot 4: Jain's Fairness Index vs number of UEs"""
        if not self.loaded:
            print("Please load results first")
            return
        
        metrics = self.calculate_metrics()
        
        # Separate SU and MU data
        su_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'SU' in t]
        mu_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'MU' in t]
        
        su_ues = [metrics['n_ues'][i] for i in su_indices]
        su_fairness = [metrics['jain_fairness_index'][i] for i in su_indices]
        mu_ues = [metrics['n_ues'][i] for i in mu_indices]
        mu_fairness = [metrics['jain_fairness_index'][i] for i in mu_indices]
        
        plt.figure(figsize=(10, 6))
        plt.plot(su_ues, su_fairness, 'o-', label='Single User (SU)', linewidth=2, markersize=8)
        plt.plot(mu_ues, mu_fairness, 's-', label='Multi User (MU)', linewidth=2, markersize=8)
        
        # Add fairness threshold line
        plt.axhline(y=0.8, color='r', linestyle='--', alpha=0.7, label='Fairness Threshold (0.8)')
        
        plt.xlabel('Number of UEs', fontsize=12)
        plt.ylabel('Jain\'s Fairness Index', fontsize=12)
        plt.title('Jain\'s Fairness Index vs Number of UEs', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.ylim(0, 1.1)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")
        
        plt.close()  # Close figure to free memory
    
    def plot_cdf_throughput(self, save_path: Optional[str] = None):
        """Plot 5: CDF of throughput between UEs"""
        if not self.loaded:
            print("Please load results first")
            return
        
        # Collect all throughput values
        all_throughputs = []
        scenario_labels = []
        
        for scenario_name, data in self.data.items():
            if 'throughput_per_ue' in data:
                throughputs = list(data['throughput_per_ue'].values())
                all_throughputs.extend(throughputs)
                scenario_labels.extend([scenario_name] * len(throughputs))
        
        if not all_throughputs:
            print("No throughput data available for CDF plot")
            return
        
        # Sort for CDF
        sorted_throughputs = np.sort(all_throughputs)
        cdf = np.arange(1, len(sorted_throughputs) + 1) / len(sorted_throughputs)
        
        plt.figure(figsize=(10, 6))
        plt.plot(sorted_throughputs, cdf, 'b-', linewidth=2, label='All UEs')
        
        # Add mean line
        mean_throughput = np.mean(all_throughputs)
        plt.axvline(x=mean_throughput, color='r', linestyle='--', alpha=0.7, 
                   label=f'Mean: {mean_throughput:.2f} Mbps')
        
        plt.xlabel('Throughput (Mbps)', fontsize=12)
        plt.ylabel('Cumulative Distribution Function', fontsize=12)
        plt.title('CDF of Throughput Distribution Across UEs', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")
        
        plt.close()  # Close figure to free memory
    
    def plot_performance_dashboard(self, save_path: Optional[str] = None):
        """Plot 6: Performance dashboard combining key metrics"""
        if not self.loaded:
            print("Please load results first")
            return
        
        metrics = self.calculate_metrics()
        
        # Create subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('5G NR Performance Dashboard', fontsize=16, fontweight='bold')
        
        # Plot 1: Total Throughput vs UEs
        su_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'SU' in t]
        mu_indices = [i for i, t in enumerate(metrics['simulation_type']) if 'MU' in t]
        
        su_ues = [metrics['n_ues'][i] for i in su_indices]
        su_throughput = [metrics['total_throughput'][i] for i in su_indices]
        mu_ues = [metrics['n_ues'][i] for i in mu_indices]
        mu_throughput = [metrics['total_throughput'][i] for i in mu_indices]
        
        ax1.plot(su_ues, su_throughput, 'o-', label='SU', linewidth=2, markersize=6)
        ax1.plot(mu_ues, mu_throughput, 's-', label='MU', linewidth=2, markersize=6)
        ax1.set_xlabel('Number of UEs')
        ax1.set_ylabel('Total Throughput (Mbps)')
        ax1.set_title('Total Throughput vs UEs')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Average Throughput per UE
        su_avg = [metrics['avg_throughput_per_ue'][i] for i in su_indices]
        mu_avg = [metrics['avg_throughput_per_ue'][i] for i in mu_indices]
        
        ax2.plot(su_ues, su_avg, 'o-', label='SU', linewidth=2, markersize=6)
        ax2.plot(mu_ues, mu_avg, 's-', label='MU', linewidth=2, markersize=6)
        ax2.set_xlabel('Number of UEs')
        ax2.set_ylabel('Avg Throughput per UE (Mbps)')
        ax2.set_title('Average Throughput per UE')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Jain's Fairness Index
        su_fairness = [metrics['jain_fairness_index'][i] for i in su_indices]
        mu_fairness = [metrics['jain_fairness_index'][i] for i in mu_indices]
        
        ax3.plot(su_ues, su_fairness, 'o-', label='SU', linewidth=2, markersize=6)
        ax3.plot(mu_ues, mu_fairness, 's-', label='MU', linewidth=2, markersize=6)
        ax3.axhline(y=0.8, color='r', linestyle='--', alpha=0.7, label='Threshold (0.8)')
        ax3.set_xlabel('Number of UEs')
        ax3.set_ylabel('Jain\'s Fairness Index')
        ax3.set_title('Fairness Index vs UEs')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        ax3.set_ylim(0, 1.1)
        
        # Plot 4: Performance Summary Table
        ax4.axis('off')
        
        # Calculate summary statistics
        su_throughput_avg = np.mean(su_throughput) if su_throughput else 0
        mu_throughput_avg = np.mean(mu_throughput) if mu_throughput else 0
        su_fairness_avg = np.mean(su_fairness) if su_fairness else 0
        mu_fairness_avg = np.mean(mu_fairness) if mu_fairness else 0
        
        summary_text = f"""
Performance Summary

SU Average Throughput: {su_throughput_avg:.4f} Mbps
MU Average Throughput: {mu_throughput_avg:.4f} Mbps
Improvement: {((mu_throughput_avg/su_throughput_avg-1)*100):.1f}%

SU Average Fairness: {su_fairness_avg:.3f}
MU Average Fairness: {mu_fairness_avg:.3f}

Total Scenarios: {len(metrics['scenarios'])}
UE Range: {min(metrics['n_ues'])} - {max(metrics['n_ues'])}
        """
        
        ax4.text(0.1, 0.9, summary_text, transform=ax4.transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Dashboard saved to: {save_path}")
        
        plt.close()
    
    def generate_all_plots(self, output_dir: str = "results/plots/"):
        """Generate all analysis plots"""
        os.makedirs(output_dir, exist_ok=True)
        
        print("Generating all analysis plots...")
        
        # Plot 1: Total throughput vs UEs
        self.plot_total_throughput_vs_ues(
            save_path=os.path.join(output_dir, "1_total_throughput_vs_ues.png")
        )
        
        # Plot 2: Average throughput per UE
        self.plot_avg_throughput_per_ue(
            save_path=os.path.join(output_dir, "2_avg_throughput_per_ue.png")
        )
        
        # Plot 3: SU vs MU comparison
        self.plot_su_vs_mu_comparison(
            save_path=os.path.join(output_dir, "3_su_vs_mu_comparison.png")
        )
        
        # Plot 4: Jain's Fairness Index
        self.plot_jain_fairness_index(
            save_path=os.path.join(output_dir, "4_jain_fairness_index.png")
        )
        
        # Plot 5: CDF throughput
        self.plot_cdf_throughput(
            save_path=os.path.join(output_dir, "5_cdf_throughput.png")
        )
        
        # Plot 6: Performance dashboard
        self.plot_performance_dashboard(
            save_path=os.path.join(output_dir, "6_performance_dashboard.png")
        )
        
        print(f"All plots generated and saved to: {output_dir}")
    
    def export_results_csv(self, output_file: str = "results/simulation_results.csv"):
        """Export results to CSV format"""
        if not self.loaded:
            print("Please load results first")
            return
        
        metrics = self.calculate_metrics()
        
        df = pd.DataFrame(metrics)
        df.to_csv(output_file, index=False)
        print(f"Results exported to: {output_file}")
        
        return df

def main():
    """Main function for demonstration"""
    analyzer = NrDataAnalyzer()
    
    # Load results
    if analyzer.load_results():
        # Generate all plots
        analyzer.generate_all_plots()
        
        # Export to CSV
        analyzer.export_results_csv()
        
        print("Analysis completed successfully!")
    else:
        print("Failed to load results. Please run simulation first.")

if __name__ == "__main__":
    main()
