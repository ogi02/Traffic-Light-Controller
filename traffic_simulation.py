"""Traffic simulation engine with discrete time-step vehicle modeling."""

import random
from dataclasses import dataclass, field
from typing import List, Dict
from enum import Enum
import config


class Direction(Enum):
    """Traffic directions."""
    NORTH = 0
    SOUTH = 1
    EAST = 2
    WEST = 3


class LightState(Enum):
    """Traffic light states."""
    NS_GREEN = 0  # North-South green
    NS_YELLOW = 1  # North-South yellow
    EW_GREEN = 2  # East-West green
    EW_YELLOW = 3  # East-West yellow


@dataclass
class Vehicle:
    """Represents a single vehicle in the simulation."""
    arrival_time: float
    is_emergency: bool = False
    direction: Direction = Direction.NORTH

    @property
    def wait_time(self):
        """Current waiting time will be calculated externally."""
        return 0


@dataclass
class Lane:
    """Represents a lane of traffic."""
    direction: Direction
    queue: List[Vehicle] = field(default_factory=list)
    total_arrivals: int = 0
    total_departures: int = 0

    @property
    def density(self):
        """Number of vehicles waiting."""
        return len(self.queue)

    @property
    def waiting_time(self):
        """Maximum waiting time in queue."""
        if not self.queue:
            return 0.0
        return max(0, self.queue[0].arrival_time)  # Will be calculated with current time

    @property
    def emergency_present(self):
        """Check if any emergency vehicle is in queue."""
        return any(v.is_emergency for v in self.queue)

    def add_vehicle(self, vehicle: Vehicle):
        """Add a vehicle to the queue."""
        self.queue.append(vehicle)
        self.total_arrivals += 1

    def remove_vehicle(self):
        """Remove and return the first vehicle from queue."""
        if self.queue:
            self.total_departures += 1
            return self.queue.pop(0)
        return None


class TrafficSimulation:
    """Discrete time-step traffic simulation."""

    def __init__(self, fuzzy_controller, traffic_config):
        """
        Initialize traffic simulation.

        Args:
            fuzzy_controller: Instance of TrafficLightFuzzyController
            traffic_config: Configuration dictionary for traffic parameters
        """
        self.controller = fuzzy_controller
        self.config = traffic_config

        # Initialize lanes for all directions
        self.lanes = {
            Direction.NORTH: Lane(Direction.NORTH),
            Direction.SOUTH: Lane(Direction.SOUTH),
            Direction.EAST: Lane(Direction.EAST),
            Direction.WEST: Lane(Direction.WEST),
        }

        # Traffic light state machine
        self.light_state = LightState.NS_GREEN
        self.time_in_state = 0.0
        self.green_duration = 60.0  # Initial green duration

        # Simulation time
        self.current_time = 0.0
        self.timestep = config.VISUALIZATION_CONFIG['simulation_timestep']

        # Statistics
        self.total_vehicles_processed = 0
        self.total_wait_time = 0.0

    def step(self):
        """Advance simulation by one timestep."""
        # Generate new vehicle arrivals (Poisson process)
        self._generate_arrivals()

        # Update traffic light state
        self._update_traffic_lights()

        # Process vehicle departures (if light is green)
        self._process_departures()

        # Update simulation time
        self.current_time += self.timestep
        self.time_in_state += self.timestep

    def _generate_arrivals(self):
        """Generate vehicle arrivals using Poisson process."""
        for direction, lane in self.lanes.items():
            # Probability of arrival in this timestep
            if random.random() < self.config['arrival_rate'] * self.timestep:
                is_emergency = random.random() < self.config['emergency_probability']
                vehicle = Vehicle(
                    arrival_time=self.current_time,
                    is_emergency=is_emergency,
                    direction=direction
                )
                lane.add_vehicle(vehicle)

    def _process_departures(self):
        """Process vehicles leaving the intersection when light is green."""
        # Determine which lanes have green light
        green_lanes = self._get_green_lanes()

        for direction in green_lanes:
            lane = self.lanes[direction]
            # Probability of departure in this timestep
            if lane.queue and random.random() < self.config['departure_rate'] * self.timestep:
                vehicle = lane.remove_vehicle()
                if vehicle:
                    # Update statistics
                    wait_time = self.current_time - vehicle.arrival_time
                    self.total_wait_time += wait_time
                    self.total_vehicles_processed += 1

    def _get_green_lanes(self):
        """Get list of lanes that currently have green light."""
        if self.light_state == LightState.NS_GREEN:
            return [Direction.NORTH, Direction.SOUTH]
        elif self.light_state == LightState.EW_GREEN:
            return [Direction.EAST, Direction.WEST]
        else:
            return []

    def _update_traffic_lights(self):
        """Update traffic light state machine."""
        yellow_duration = config.INTERSECTION_CONFIG['yellow_duration']

        if self.light_state == LightState.NS_GREEN:
            if self.time_in_state >= self.green_duration:
                self._transition_to(LightState.NS_YELLOW)

        elif self.light_state == LightState.NS_YELLOW:
            if self.time_in_state >= yellow_duration:
                # Compute green duration for EW using fuzzy controller
                self.green_duration = self._compute_fuzzy_duration([Direction.EAST, Direction.WEST])
                self._transition_to(LightState.EW_GREEN)

        elif self.light_state == LightState.EW_GREEN:
            if self.time_in_state >= self.green_duration:
                self._transition_to(LightState.EW_YELLOW)

        elif self.light_state == LightState.EW_YELLOW:
            if self.time_in_state >= yellow_duration:
                # Compute green duration for NS using fuzzy controller
                self.green_duration = self._compute_fuzzy_duration([Direction.NORTH, Direction.SOUTH])
                self._transition_to(LightState.NS_GREEN)

    def _transition_to(self, new_state):
        """Transition to a new traffic light state."""
        self.light_state = new_state
        self.time_in_state = 0.0

    def _compute_fuzzy_duration(self, directions):
        """
        Compute green light duration using fuzzy controller for given directions.

        Args:
            directions: List of directions to consider

        Returns:
            Green light duration in seconds
        """
        # Aggregate traffic data from both lanes in this direction
        total_density = sum(self.lanes[d].density for d in directions)
        max_wait_time = max(
            (self.current_time - self.lanes[d].queue[0].arrival_time
             if self.lanes[d].queue else 0)
            for d in directions
        )
        emergency_present = any(self.lanes[d].emergency_present for d in directions)

        # Convert to fuzzy inputs
        emergency_val = 1.0 if emergency_present else 0.0

        # Compute duration
        duration = self.controller.compute_green_duration(
            density=total_density,
            wait_time=max_wait_time,
            emergency=emergency_val
        )

        return duration

    def get_statistics(self):
        """Get current simulation statistics."""
        avg_wait_time = (
            self.total_wait_time / self.total_vehicles_processed
            if self.total_vehicles_processed > 0
            else 0
        )

        return {
            'current_time': self.current_time,
            'total_vehicles_processed': self.total_vehicles_processed,
            'average_wait_time': avg_wait_time,
            'queues': {
                direction.name: lane.density
                for direction, lane in self.lanes.items()
            },
            'light_state': self.light_state.name,
            'time_in_state': self.time_in_state,
            'green_duration': self.green_duration,
        }

    def trigger_emergency(self, direction):
        """Manually trigger an emergency vehicle in specified direction."""
        vehicle = Vehicle(
            arrival_time=self.current_time,
            is_emergency=True,
            direction=direction
        )
        self.lanes[direction].add_vehicle(vehicle)


if __name__ == '__main__':
    # Test the simulation
    from fuzzy_controller import TrafficLightFuzzyController

    print("Testing Traffic Simulation:")
    print("-" * 50)

    controller = TrafficLightFuzzyController()
    sim = TrafficSimulation(controller, config.TRAFFIC_CONFIG)

    # Run simulation for 120 seconds
    for _ in range(120):
        sim.step()

        # Print stats every 30 seconds
        if sim.current_time % 30 == 0:
            stats = sim.get_statistics()
            print(f"\nTime: {stats['current_time']:.0f}s")
            print(f"Light State: {stats['light_state']}")
            print(f"Total Processed: {stats['total_vehicles_processed']}")
            print(f"Average Wait: {stats['average_wait_time']:.1f}s")
            print(f"Queues: {stats['queues']}")

    print("\nSimulation test completed successfully!")
