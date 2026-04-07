"""Configuration constants for traffic light controller simulation."""

INTERSECTION_CONFIG = {
    'yellow_duration': 3,  # seconds
    'all_red_duration': 1,  # seconds (safety buffer)
}

FUZZY_CONFIG = {
    'density_range': (0, 50),  # vehicles
    'wait_time_range': (0, 180),  # seconds
    'duration_range': (5, 120),  # seconds
    'defuzzification_method': 'centroid',
}

TRAFFIC_CONFIG = {
    'arrival_rate': 0.1,  # vehicles per second
    'emergency_probability': 0.02,  # 2% chance of emergency vehicle
    'departure_rate': 0.3,  # vehicles per second (when green)
}

VISUALIZATION_CONFIG = {
    'fps': 5,  # frames per second (slower for better visibility)
    'simulation_timestep': 1.0,  # seconds
    'car_width': 0.3,  # visual size
    'car_length': 0.6,  # visual size
}
