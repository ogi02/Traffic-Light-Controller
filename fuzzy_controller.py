"""Fuzzy logic controller for traffic light timing."""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import config


class TrafficLightFuzzyController:
    """Fuzzy logic controller that determines green light duration."""

    def __init__(self):
        """Initialize fuzzy control system with antecedents, consequents, and rules."""
        # Define input variables (Antecedents)
        self.density = ctrl.Antecedent(
            np.arange(0, 51, 1), 'density'
        )
        self.wait_time = ctrl.Antecedent(
            np.arange(0, 181, 1), 'wait_time'
        )
        self.emergency = ctrl.Antecedent(
            np.arange(0, 1.1, 0.1), 'emergency'
        )

        # Define output variable (Consequent)
        self.duration = ctrl.Consequent(
            np.arange(5, 121, 1), 'duration'
        )

        # Define membership functions
        self._define_membership_functions()

        # Create rules
        rules = self._create_rules()

        # Build control system
        self.control_system = ctrl.ControlSystem(rules)
        self.simulation = ctrl.ControlSystemSimulation(self.control_system)

    def _define_membership_functions(self):
        """Define fuzzy membership functions for all variables."""
        # Traffic Density membership functions
        self.density['low'] = fuzz.trimf(self.density.universe, [0, 0, 15])
        self.density['medium'] = fuzz.trimf(self.density.universe, [10, 20, 30])
        self.density['high'] = fuzz.trimf(self.density.universe, [25, 50, 50])

        # Waiting Time membership functions
        self.wait_time['short'] = fuzz.trimf(self.wait_time.universe, [0, 0, 30])
        self.wait_time['moderate'] = fuzz.trimf(self.wait_time.universe, [20, 60, 100])
        self.wait_time['long'] = fuzz.trimf(self.wait_time.universe, [80, 180, 180])

        # Emergency Vehicle membership functions
        self.emergency['absent'] = fuzz.trimf(self.emergency.universe, [0, 0, 0.3])
        self.emergency['present'] = fuzz.trimf(self.emergency.universe, [0.7, 1, 1])

        # Green Duration membership functions (output)
        self.duration['very_short'] = fuzz.trimf(self.duration.universe, [5, 5, 20])
        self.duration['short'] = fuzz.trimf(self.duration.universe, [15, 30, 45])
        self.duration['medium'] = fuzz.trimf(self.duration.universe, [35, 60, 85])
        self.duration['long'] = fuzz.trimf(self.duration.universe, [70, 90, 110])
        self.duration['very_long'] = fuzz.trimf(self.duration.universe, [100, 120, 120])

    def _create_rules(self):
        """Create fuzzy rules for the control system."""
        rules = []

        # Rule 1: Emergency override
        rules.append(ctrl.Rule(
            self.emergency['present'],
            self.duration['very_long']
        ))

        # High density scenarios
        # Rule 2
        rules.append(ctrl.Rule(
            self.density['high'] & self.wait_time['long'],
            self.duration['very_long']
        ))
        # Rule 3
        rules.append(ctrl.Rule(
            self.density['high'] & self.wait_time['moderate'],
            self.duration['long']
        ))
        # Rule 4
        rules.append(ctrl.Rule(
            self.density['high'] & self.wait_time['short'],
            self.duration['medium']
        ))

        # Medium density scenarios
        # Rule 5
        rules.append(ctrl.Rule(
            self.density['medium'] & self.wait_time['long'],
            self.duration['long']
        ))
        # Rule 6
        rules.append(ctrl.Rule(
            self.density['medium'] & self.wait_time['moderate'],
            self.duration['medium']
        ))
        # Rule 7
        rules.append(ctrl.Rule(
            self.density['medium'] & self.wait_time['short'],
            self.duration['short']
        ))

        # Low density scenarios
        # Rule 8
        rules.append(ctrl.Rule(
            self.density['low'] & self.wait_time['long'],
            self.duration['medium']
        ))
        # Rule 9
        rules.append(ctrl.Rule(
            self.density['low'] & self.wait_time['moderate'],
            self.duration['short']
        ))
        # Rule 10
        rules.append(ctrl.Rule(
            self.density['low'] & self.wait_time['short'],
            self.duration['very_short']
        ))

        # Mixed scenarios
        # Rule 11
        rules.append(ctrl.Rule(
            self.density['high'] & self.wait_time['short'] & self.emergency['absent'],
            self.duration['medium']
        ))
        # Rule 12
        rules.append(ctrl.Rule(
            self.density['low'] & self.emergency['absent'],
            self.duration['very_short']
        ))

        return rules

    def compute_green_duration(self, density, wait_time, emergency):
        """
        Compute green light duration based on fuzzy inputs.

        Args:
            density: Number of vehicles in queue (0-50)
            wait_time: Maximum waiting time in seconds (0-180)
            emergency: Emergency vehicle present (0=no, 1=yes)

        Returns:
            Green light duration in seconds (5-120)
        """
        # Emergency override - deterministic response
        if emergency > 0.5:
            return 120.0

        # Clamp inputs to valid ranges
        density = np.clip(density, 0, 50)
        wait_time = np.clip(wait_time, 0, 180)
        emergency = np.clip(emergency, 0, 1)

        # Set fuzzy inputs
        self.simulation.input['density'] = density
        self.simulation.input['wait_time'] = wait_time
        self.simulation.input['emergency'] = emergency

        # Compute fuzzy output
        self.simulation.compute()

        return self.simulation.output['duration']

    def visualize_membership_functions(self):
        """Display membership function plots for all variables."""
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(2, 2, figsize=(12, 10))

        # Density
        self.density.view(ax=axes[0, 0])
        axes[0, 0].set_title('Traffic Density')

        # Wait Time
        self.wait_time.view(ax=axes[0, 1])
        axes[0, 1].set_title('Waiting Time')

        # Emergency
        self.emergency.view(ax=axes[1, 0])
        axes[1, 0].set_title('Emergency Vehicle')

        # Duration (output)
        self.duration.view(ax=axes[1, 1])
        axes[1, 1].set_title('Green Light Duration (Output)')

        plt.tight_layout()
        plt.savefig('membership_functions.png', dpi=150)
        print("Membership functions saved to membership_functions.png")
        plt.show()


if __name__ == '__main__':
    # Test the fuzzy controller
    controller = TrafficLightFuzzyController()

    # Test scenarios
    print("Testing Fuzzy Controller:")
    print("-" * 50)

    test_cases = [
        (5, 10, 0, "Low traffic, short wait"),
        (30, 90, 0, "High traffic, long wait"),
        (15, 45, 0, "Medium traffic, moderate wait"),
        (20, 60, 1, "Emergency vehicle"),
        (40, 120, 0, "Very high traffic, very long wait"),
    ]

    for density, wait, emerg, description in test_cases:
        duration = controller.compute_green_duration(density, wait, emerg)
        print(f"{description}:")
        print(f"  Inputs: density={density}, wait={wait}s, emergency={emerg}")
        print(f"  Output: green_duration={duration:.1f}s\n")

    # Visualize membership functions
    controller.visualize_membership_functions()
