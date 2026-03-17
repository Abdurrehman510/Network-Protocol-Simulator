"""
Network Protocol Simulator - Network Scenarios Module
Author: Abdur Rehman  
Date: February 2026

Pre-configured network scenarios simulating real-world conditions.
"""


class NetworkScenarios:
    """Pre-configured network scenarios with realistic parameters."""
    
    SCENARIOS = {
        "WiFi - Excellent": {
            "description": "High-quality WiFi connection with minimal packet loss",
            "packets": 20,
            "loss_probability": 0.02,
            "window_size": 12,
            "timeout": 0.3,
            "min_delay": 0.005,
            "max_delay": 0.015
        },
        
        "WiFi - Good": {
            "description": "Normal WiFi connection with occasional drops",
            "packets": 20,
            "loss_probability": 0.05,
            "window_size": 8,
            "timeout": 0.5,
            "min_delay": 0.01,
            "max_delay": 0.03
        },
        
        "WiFi - Poor": {
            "description": "Congested WiFi with higher packet loss",
            "packets": 20,
            "loss_probability": 0.3,
            "window_size": 4,
            "timeout": 1.0,
            "min_delay": 0.02,
            "max_delay": 0.1
        },
        
        "Satellite Link": {
            "description": "Satellite connection with high latency",
            "packets": 15,
            "loss_probability": 0.15,
            "window_size": 6,
            "timeout": 2.0,
            "min_delay": 0.2,
            "max_delay": 0.5
        },
        
        "Mobile 4G - Good": {
            "description": "Good 4G mobile connection",
            "packets": 25,
            "loss_probability": 0.08,
            "window_size": 10,
            "timeout": 0.8,
            "min_delay": 0.02,
            "max_delay": 0.05
        },
        
        "Mobile 4G - Poor": {
            "description": "4G connection with weak signal",
            "packets": 25,
            "loss_probability": 0.25,
            "window_size": 5,
            "timeout": 1.5,
            "min_delay": 0.05,
            "max_delay": 0.15
        },
        
        "Mobile 5G": {
            "description": "High-speed 5G mobile connection",
            "packets": 30,
            "loss_probability": 0.03,
            "window_size": 16,
            "timeout": 0.4,
            "min_delay": 0.003,
            "max_delay": 0.01
        },
        
        "Ethernet LAN": {
            "description": "Reliable wired Ethernet connection",
            "packets": 30,
            "loss_probability": 0.01,
            "window_size": 12,
            "timeout": 0.3,
            "min_delay": 0.001,
            "max_delay": 0.005
        },
        
        "Internet - Residential": {
            "description": "Typical home internet connection",
            "packets": 20,
            "loss_probability": 0.1,
            "window_size": 8,
            "timeout": 1.0,
            "min_delay": 0.01,
            "max_delay": 0.05
        },
        
        "Internet - Enterprise": {
            "description": "High-quality business internet",
            "packets": 30,
            "loss_probability": 0.02,
            "window_size": 16,
            "timeout": 0.5,
            "min_delay": 0.005,
            "max_delay": 0.02
        },
        
        "Congested Network": {
            "description": "Heavily congested network conditions",
            "packets": 15,
            "loss_probability": 0.4,
            "window_size": 3,
            "timeout": 2.0,
            "min_delay": 0.1,
            "max_delay": 0.3
        },
        
        "Perfect Channel (Testing)": {
            "description": "Ideal conditions with no packet loss",
            "packets": 20,
            "loss_probability": 0.0,
            "window_size": 10,
            "timeout": 0.5,
            "min_delay": 0.01,
            "max_delay": 0.02
        }
    }
    
    @staticmethod
    def get_scenario(name):
        """Get scenario parameters by name."""
        return NetworkScenarios.SCENARIOS.get(name, None)
    
    @staticmethod
    def get_all_scenarios():
        """Get all available scenarios."""
        return NetworkScenarios.SCENARIOS
    
    @staticmethod
    def get_scenario_names():
        """Get list of scenario names."""
        return list(NetworkScenarios.SCENARIOS.keys())
