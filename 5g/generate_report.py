#!/usr/bin/env python3
"""
Generate comprehensive report for 5G NR simulation results
"""

import os
import glob
import pandas as pd
from datetime import datetime

def parse_result_file(file_path):
    """Parse a single result file"""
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
                
                if 'Total Throughput' in key:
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

def generate_report():
    """Generate comprehensive analysis report"""
    print("Generating 5G NR Simulation Analysis Report...")
    
    # Find all result files
    result_files = glob.glob("results/results_*.txt")
    
    if not result_files:
        print("No result files found!")
        return
    
    # Parse all results
    data = []
    for file_path in result_files:
        scenario_name = os.path.basename(file_path).replace(".txt", "")
        result = parse_result_file(file_path)
        if result:
            result['scenario'] = scenario_name
            data.append(result)
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Create output directory
    os.makedirs("results/reports", exist_ok=True)
    
    # Generate summary statistics
    print("\n=== SIMULATION SUMMARY ===")
    print(f"Total scenarios: {len(df)}")
    print(f"UE counts tested: {sorted(df['n_ues'].unique())}")
    print(f"Simulation types: {df['simulation_type'].unique()}")
    
    # Performance analysis
    print("\n=== PERFORMANCE ANALYSIS ===")
    
    # SU vs MU comparison
    su_data = df[df['simulation_type'] == 'SU']
    mu_data = df[df['simulation_type'] == 'MU']
    
    if not su_data.empty and not mu_data.empty:
        print(f"SU scenarios: {len(su_data)}")
        print(f"MU scenarios: {len(mu_data)}")
        
        # Average performance
        su_avg_throughput = su_data['total_throughput'].mean()
        mu_avg_throughput = mu_data['total_throughput'].mean()
        print(f"Average SU throughput: {su_avg_throughput:.6f} Mbps")
        print(f"Average MU throughput: {mu_avg_throughput:.6f} Mbps")
        
        if su_avg_throughput > 0:
            performance_ratio = mu_avg_throughput / su_avg_throughput
            print(f"MU/SU performance ratio: {performance_ratio:.2f}x")
    
    # Fairness analysis
    print("\n=== FAIRNESS ANALYSIS ===")
    if 'jain_fairness_index' in df.columns:
        avg_fairness = df['jain_fairness_index'].mean()
        print(f"Average Jain's Fairness Index: {avg_fairness:.4f}")
        
        # Categorize fairness
        if avg_fairness >= 0.9:
            fairness_level = "Excellent"
        elif avg_fairness >= 0.8:
            fairness_level = "Good"
        elif avg_fairness >= 0.6:
            fairness_level = "Fair"
        else:
            fairness_level = "Poor"
        print(f"Fairness level: {fairness_level}")
    
    # Scalability analysis
    print("\n=== SCALABILITY ANALYSIS ===")
    for n_ues in sorted(df['n_ues'].unique()):
        ue_data = df[df['n_ues'] == n_ues]
        if len(ue_data) >= 2:  # Both SU and MU
            su_throughput = ue_data[ue_data['simulation_type'] == 'SU']['total_throughput'].iloc[0]
            mu_throughput = ue_data[ue_data['simulation_type'] == 'MU']['total_throughput'].iloc[0]
            print(f"{n_ues} UEs: SU={su_throughput:.6f} Mbps, MU={mu_throughput:.6f} Mbps")
    
    # Generate detailed CSV report
    csv_path = "results/reports/simulation_results.csv"
    df.to_csv(csv_path, index=False)
    print(f"\nDetailed results saved to: {csv_path}")
    
    # Generate HTML report
    html_path = "results/reports/simulation_report.html"
    generate_html_report(df, html_path)
    print(f"HTML report saved to: {html_path}")
    
    print("\n=== REPORT GENERATION COMPLETED ===")

def generate_html_report(df, output_path):
    """Generate HTML report"""
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>5G NR Simulation Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #2c3e50; text-align: center; }}
        h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        .summary {{ background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #e8f4fd; border-radius: 5px; }}
        .metric-value {{ font-size: 24px; font-weight: bold; color: #2980b9; }}
        .metric-label {{ font-size: 14px; color: #7f8c8d; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        .plots {{ text-align: center; margin: 20px 0; }}
        .plot-img {{ max-width: 100%; height: auto; margin: 10px; border: 1px solid #ddd; }}
    </style>
</head>
<body>
    <h1>5G NR Simulation Analysis Report</h1>
    <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="summary">
        <h2>Executive Summary</h2>
        <div class="metric">
            <div class="metric-value">{len(df)}</div>
            <div class="metric-label">Total Scenarios</div>
        </div>
        <div class="metric">
            <div class="metric-value">{len(df['n_ues'].unique())}</div>
            <div class="metric-label">UE Counts Tested</div>
        </div>
        <div class="metric">
            <div class="metric-value">{len(df['simulation_type'].unique())}</div>
            <div class="metric-label">Simulation Types</div>
        </div>
    </div>
    
    <h2>Performance Analysis</h2>
    <table>
        <tr>
            <th>Scenario</th>
            <th>UEs</th>
            <th>Type</th>
            <th>Total Throughput (Mbps)</th>
            <th>Avg per UE (Mbps)</th>
            <th>Fairness Index</th>
        </tr>
"""
    
    for _, row in df.iterrows():
        html_content += f"""
        <tr>
            <td>{row['scenario']}</td>
            <td>{row['n_ues']}</td>
            <td>{row['simulation_type']}</td>
            <td>{row.get('total_throughput', 'N/A'):.6f}</td>
            <td>{row.get('avg_throughput_per_ue', 'N/A'):.6f}</td>
            <td>{row.get('jain_fairness_index', 'N/A'):.4f}</td>
        </tr>
"""
    
    html_content += """
    </table>
    
    <h2>Generated Plots</h2>
    <div class="plots">
        <img src="../plots/1_total_throughput_vs_ues.png" alt="Total Throughput vs UEs" class="plot-img">
        <img src="../plots/2_su_vs_mu_comparison.png" alt="SU vs MU Comparison" class="plot-img">
        <img src="../plots/3_jain_fairness_index.png" alt="Jain's Fairness Index" class="plot-img">
        <img src="../plots/4_summary_statistics.png" alt="Summary Statistics" class="plot-img">
    </div>
    
    <h2>Key Findings</h2>
    <ul>
        <li><strong>Scalability:</strong> Performance analysis across different UE densities</li>
        <li><strong>Efficiency:</strong> Comparison between Single User (SU) and Multi User (MU) approaches</li>
        <li><strong>Fairness:</strong> Resource allocation fairness using Jain's Fairness Index</li>
        <li><strong>Throughput:</strong> Total and per-UE throughput measurements</li>
    </ul>
    
    <h2>Recommendations</h2>
    <ul>
        <li>Analyze the trade-off between SU and MU performance for different UE densities</li>
        <li>Consider fairness optimization for resource allocation</li>
        <li>Evaluate scalability limits for the current system configuration</li>
        <li>Investigate performance bottlenecks in high-density scenarios</li>
    </ul>
    
</body>
</html>
"""
    
    with open(output_path, 'w') as f:
        f.write(html_content)

if __name__ == "__main__":
    generate_report()
