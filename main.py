"""Main entry point for traffic light controller simulation."""

from fuzzy_controller import TrafficLightFuzzyController
from traffic_simulation import TrafficSimulation
from visualization import TrafficVisualization
import config


def main():
    """Run the traffic light simulation with visualization."""
    print("=" * 60)
    print(" Traffic Light Controller with Fuzzy Logic")
    print("=" * 60)
    print()
    print("This simulation demonstrates a fuzzy logic controller for")
    print("managing traffic light timing at a 4-way intersection.")
    print()
    print("Features:")
    print("  - Adaptive green light duration based on traffic density")
    print("  - Priority handling for emergency vehicles")
    print("  - Real-time visualization and statistics")
    print()
    print("Controls:")
    print("  - Click on any direction to trigger emergency vehicle")
    print("  - Press 'p' to pause/resume simulation")
    print("  - Close window to exit")
    print()
    print("=" * 60)
    print()

    # Initialize components
    print("Initializing fuzzy controller...")
    controller = TrafficLightFuzzyController()

    print("Setting up traffic simulation...")
    simulation = TrafficSimulation(controller, config.TRAFFIC_CONFIG)

    print("Starting visualization...")
    print()
    visualization = TrafficVisualization(simulation)

    # Run the simulation
    visualization.run()

    print()
    print("Simulation ended.")
    print("=" * 60)


if __name__ == '__main__':
    main()
