#!/usr/bin/env python3
"""
Configuration file for 5G NR simulation parameters
"""

import os
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class SimulationConfig:
    """Configuration class for 5G NR simulation"""
    
    # Simulation parameters
    simulation_time: float = 11.0  # seconds
    warmup_time: float = 1.0      # seconds
    
    # Network topology
    gnb_position: tuple = (0.0, 0.0, 0.0)
    ue_radius: float = 100.0      # meters
    remote_host_distance: float = 1000.0  # meters
    
    # UE configurations
    ue_counts: List[int] = None
    ue_mobility_model: str = "ConstantPosition"
    
    # Channel parameters
    channel_bandwidth: float = 100.0  # MHz
    carrier_frequency: float = 3.5    # GHz
    path_loss_model: str = "Friis"
    
    # Traffic parameters
    packet_size: int = 1024       # bytes
    inter_packet_interval: float = 0.001  # seconds (1ms)
    max_packets: int = 1000000
    
    # Multi-user vs Single-user
    su_interval: float = 0.001    # seconds
    mu_interval: float = 0.0001   # seconds (100 microseconds)
    
    # Output configuration
    output_directory: str = "results/"
    animation_file: str = "5g_nr_animation.xml"
    results_file_prefix: str = "results"
    
    # Analysis parameters
    throughput_unit: str = "Mbps"
    fairness_threshold: float = 0.8
    
    def __post_init__(self):
        if self.ue_counts is None:
            self.ue_counts = [5, 10, 15, 20, 25]
        
        # Create output directory
        os.makedirs(self.output_directory, exist_ok=True)
    
    def get_simulation_scenarios(self) -> List[Dict[str, Any]]:
        """Generate simulation scenarios for different UE counts"""
        scenarios = []
        
        for n_ues in self.ue_counts:
            # Single User scenario
            scenarios.append({
                'name': f'SU_{n_ues}UEs',
                'n_ues': n_ues,
                'is_multi_user': False,
                'interval': self.su_interval,
                'description': f'Single User with {n_ues} UEs'
            })
            
            # Multi User scenario
            scenarios.append({
                'name': f'MU_{n_ues}UEs',
                'n_ues': n_ues,
                'is_multi_user': True,
                'interval': self.mu_interval,
                'description': f'Multi User with {n_ues} UEs'
            })
        
        return scenarios
    
    def get_output_paths(self, scenario_name: str) -> Dict[str, str]:
        """Get output file paths for a given scenario"""
        base_path = os.path.join(self.output_directory, scenario_name)
        
        return {
            'results': f"{base_path}_results.txt",
            'throughput': f"{base_path}_throughput.csv",
            'fairness': f"{base_path}_fairness.csv",
            'animation': f"{base_path}_{self.animation_file}",
            'plots': f"{base_path}_plots.png"
        }
    
    def validate(self) -> bool:
        """Validate configuration parameters"""
        if self.simulation_time <= 0:
            print("Error: simulation_time must be positive")
            return False
        
        if self.ue_radius <= 0:
            print("Error: ue_radius must be positive")
            return False
        
        if self.packet_size <= 0:
            print("Error: packet_size must be positive")
            return False
        
        if self.inter_packet_interval <= 0:
            print("Error: inter_packet_interval must be positive")
            return False
        
        return True

# Default configuration instance
default_config = SimulationConfig()

# Configuration for different simulation types
configs = {
    'basic': SimulationConfig(
        ue_counts=[5, 10, 15],
        simulation_time=10.0
    ),
    
    'comprehensive': SimulationConfig(
        ue_counts=[5, 10, 15, 20, 25, 30],
        simulation_time=15.0,
        channel_bandwidth=200.0,
        carrier_frequency=28.0
    ),
    
    'performance_test': SimulationConfig(
        ue_counts=[10, 20, 30, 40, 50],
        simulation_time=20.0,
        packet_size=2048,
        inter_packet_interval=0.0005
    )
}

def get_config(config_name: str = 'basic') -> SimulationConfig:
    """Get configuration by name"""
    return configs.get(config_name, default_config)

if __name__ == "__main__":
    # Test configuration
    config = get_config('comprehensive')
    print("Configuration loaded successfully!")
    print(f"UE counts: {config.ue_counts}")
    print(f"Simulation time: {config.simulation_time}s")
    
    scenarios = config.get_simulation_scenarios()
    print(f"Generated {len(scenarios)} scenarios")
    
    for scenario in scenarios[:3]:  # Show first 3 scenarios
        print(f"  - {scenario['name']}: {scenario['description']}")
