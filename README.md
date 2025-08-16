# 5G NR Simulation Project

A comprehensive 5G New Radio (NR) simulation framework built with NS-3, featuring Single User (SU) and Multi User (MU) scenarios with advanced analysis and visualization capabilities.

## 🚀 Features

- **5G NR Simulation**: Complete simulation environment using NS-3
- **SU vs MU Analysis**: Compare Single User and Multi User performance
- **Comprehensive Metrics**: Throughput, fairness, and CDF analysis
- **Advanced Visualization**: NetAnim integration with enhanced node coloring
- **Automated Analysis**: Python-based data processing and plot generation
- **Scalable Scenarios**: Support for 5-30 UEs with configurable parameters

## 📊 Analysis Capabilities

1. **Total Throughput vs UEs** - Cell throughput comparison between SU and MU
2. **Average Throughput per UE** - Per-user performance analysis
3. **SU vs MU Comparison** - Direct performance benchmarking
4. **Jain's Fairness Index** - Resource allocation fairness evaluation
5. **CDF Throughput Distribution** - Statistical throughput analysis across UEs
6. **Performance Dashboard** - Comprehensive overview of all metrics

## 🏗️ Project Structure

```
5g/
├── analysis/              # Data analysis and visualization
│   └── data_analysis.py   # Main analysis engine
├── config/                # Simulation configuration
│   └── simulation_config.py
├── simulation/            # NS-3 simulation code
│   └── 5g_nr_simulation.cc
├── results/               # Simulation results and plots
│   ├── plots/            # Generated analysis plots
│   └── *.txt             # Raw simulation results
├── run_simulation.py      # Main simulation runner
├── run_complete_analysis.py # Complete automation script
└── requirements.txt       # Python dependencies
```

## 🛠️ Prerequisites

- **NS-3.45**: Network simulator framework
- **Python 3.8+**: For analysis and automation
- **Required Python packages**: See `requirements.txt`

## 📦 Installation

1. **Clone the repository**:
   ```bash
   git clone <your-github-repo-url>
   cd ns3
   ```

2. **Install Python dependencies**:
   ```bash
   cd 5g
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Build NS-3** (if not already built):
   ```bash
   cd ../ns-3.45
   ./ns3 configure
   ./ns3 build
   ```

## 🚀 Usage

### Quick Start

Run the complete simulation and analysis:
```bash
cd 5g
source venv/bin/activate
python run_complete_analysis.py
```

### Individual Components

**Run simulations only**:
```bash
python run_simulation.py
```

**Generate analysis plots**:
```bash
python analysis/data_analysis.py
```

**Run specific scenario**:
```bash
python run_simulation.py --ues 15 --multi-user
```

### Configuration

Modify simulation parameters in `config/simulation_config.py`:
- UE counts: [5, 10, 15, 20, 25, 30]
- Simulation time
- Channel parameters
- Traffic patterns

## 📈 Results

The simulation generates:
- **Raw results**: Text files with detailed metrics per scenario
- **Analysis plots**: PNG files with comprehensive visualizations
- **NetAnim files**: XML files for network topology visualization
- **CSV exports**: Structured data for further analysis

## 🔧 Customization

### Adding New Metrics

1. Modify `5g_nr_simulation.cc` to collect new data
2. Update `data_analysis.py` to parse and visualize new metrics
3. Add new plot functions as needed

### New Scenarios

1. Update `simulation_config.py` with new parameters
2. Modify simulation logic in the C++ code
3. Update analysis scripts to handle new data formats

## 📝 Output Files

- **`results_*_*UEs.txt`**: Raw simulation results
- **`1_total_throughput_vs_ues.png`**: Total throughput comparison
- **`2_avg_throughput_per_ue.png`**: Per-UE throughput analysis
- **`3_su_vs_mu_comparison.png`**: SU vs MU benchmarking
- **`4_jain_fairness_index.png`**: Fairness analysis
- **`5_cdf_throughput.png`**: Throughput distribution
- **`6_performance_dashboard.png`**: Comprehensive overview
- **`5g_nr_animation.xml`**: NetAnim visualization file

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- NS-3 development team for the simulation framework
- 5G NR standardization bodies for technical specifications
- Open source community for analysis and visualization tools

## 📞 Support

For questions or issues:
- Create an issue on GitHub
- Check the documentation in the `doc/` folder
- Review the simulation configuration options

---

**Note**: This project requires NS-3.45 to be installed and built separately. The simulation code is automatically copied to the NS-3 scratch directory during execution.
