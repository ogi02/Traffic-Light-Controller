"""Visualization module for traffic light simulation with matplotlib animation."""

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider
from matplotlib.patches import Rectangle, Circle
import numpy as np
from traffic_simulation import Direction, LightState
import config


class TrafficVisualization:
    """Animated visualization of traffic simulation."""

    def __init__(self, simulation):
        """
        Initialize visualization.

        Args:
            simulation: TrafficSimulation instance
        """
        self.sim = simulation

        # Create figure and subplots
        self.fig = plt.figure(figsize=(16, 12))
        gs = self.fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

        # Main subplots
        self.ax_intersection = self.fig.add_subplot(gs[0:2, 0:2])
        self.ax_fuzzy = self.fig.add_subplot(gs[0, 2])
        self.ax_stats = self.fig.add_subplot(gs[1, 2])
        self.ax_controls = self.fig.add_subplot(gs[2, :])

        # Setup subplots
        self._setup_intersection_view()
        self._setup_fuzzy_view()
        self._setup_stats_view()
        self._setup_controls()

        # Animation
        self.anim = None
        self.paused = False

    def _setup_intersection_view(self):
        """Setup the intersection visualization."""
        self.ax_intersection.set_xlim(-3, 3)
        self.ax_intersection.set_ylim(-3, 3)
        self.ax_intersection.set_aspect('equal')
        self.ax_intersection.set_title('Traffic Intersection (Top View)', fontsize=14, fontweight='bold')
        self.ax_intersection.grid(True, alpha=0.3)

        # Draw road lines
        self._draw_roads()

        # Direction labels
        self.ax_intersection.text(0, 2.7, 'NORTH', ha='center', va='center', fontsize=12, fontweight='bold')
        self.ax_intersection.text(0, -2.7, 'SOUTH', ha='center', va='center', fontsize=12, fontweight='bold')
        self.ax_intersection.text(2.7, 0, 'EAST', ha='center', va='center', fontsize=12, fontweight='bold')
        self.ax_intersection.text(-2.7, 0, 'WEST', ha='center', va='center', fontsize=12, fontweight='bold')

    def _draw_roads(self):
        """Draw the road layout."""
        road_width = 0.8
        road_color = '#555555'

        # Vertical road (North-South)
        self.ax_intersection.add_patch(Rectangle(
            (-road_width/2, -3), road_width, 6,
            facecolor=road_color, edgecolor='white', linewidth=2
        ))

        # Horizontal road (East-West)
        self.ax_intersection.add_patch(Rectangle(
            (-3, -road_width/2), 6, road_width,
            facecolor=road_color, edgecolor='white', linewidth=2
        ))

        # Lane dividers (dashed lines)
        for y in np.arange(-2.5, 2.5, 0.3):
            self.ax_intersection.plot([0, 0], [y, y+0.15], 'y--', linewidth=1, alpha=0.5)
        for x in np.arange(-2.5, 2.5, 0.3):
            self.ax_intersection.plot([x, x+0.15], [0, 0], 'y--', linewidth=1, alpha=0.5)

    def _setup_fuzzy_view(self):
        """Setup fuzzy system dashboard."""
        self.ax_fuzzy.axis('off')
        self.ax_fuzzy.set_title('Fuzzy Controller', fontsize=12, fontweight='bold')

    def _setup_stats_view(self):
        """Setup statistics panel."""
        self.ax_stats.axis('off')
        self.ax_stats.set_title('Statistics', fontsize=12, fontweight='bold')

    def _setup_controls(self):
        """Setup interactive controls."""
        self.ax_controls.axis('off')
        self.ax_controls.set_title('Controls & Time', fontsize=12, fontweight='bold')

    def _update_frame(self, frame):
        """Update animation frame."""
        if not self.paused:
            # Step simulation
            self.sim.step()

        # Clear dynamic elements (keep first 2 patches which are the roads)
        while len(self.ax_intersection.patches) > 2:
            self.ax_intersection.patches[-1].remove()

        self.ax_fuzzy.clear()
        self.ax_stats.clear()
        self.ax_controls.clear()

        # Redraw
        self._draw_traffic_lights()
        self._draw_vehicles()
        self._draw_fuzzy_dashboard()
        self._draw_statistics()
        self._draw_time_info()

        # Restore titles and settings
        self._setup_fuzzy_view()
        self._setup_stats_view()
        self._setup_controls()

        return []

    def _draw_traffic_lights(self):
        """Draw traffic lights based on current state."""
        light_positions = {
            Direction.NORTH: (0.5, 1.2),
            Direction.SOUTH: (-0.5, -1.2),
            Direction.EAST: (1.2, 0.5),
            Direction.WEST: (-1.2, -0.5),
        }

        # Determine colors based on state
        colors = self._get_light_colors()

        for direction, pos in light_positions.items():
            color = colors[direction]
            circle = Circle(pos, 0.15, facecolor=color, edgecolor='black', linewidth=2)
            self.ax_intersection.add_patch(circle)

    def _get_light_colors(self):
        """Get current light colors for each direction."""
        if self.sim.light_state == LightState.NS_GREEN:
            return {
                Direction.NORTH: 'green',
                Direction.SOUTH: 'green',
                Direction.EAST: 'red',
                Direction.WEST: 'red',
            }
        elif self.sim.light_state == LightState.NS_YELLOW:
            return {
                Direction.NORTH: 'yellow',
                Direction.SOUTH: 'yellow',
                Direction.EAST: 'red',
                Direction.WEST: 'red',
            }
        elif self.sim.light_state == LightState.EW_GREEN:
            return {
                Direction.NORTH: 'red',
                Direction.SOUTH: 'red',
                Direction.EAST: 'green',
                Direction.WEST: 'green',
            }
        else:  # EW_YELLOW
            return {
                Direction.NORTH: 'red',
                Direction.SOUTH: 'red',
                Direction.EAST: 'yellow',
                Direction.WEST: 'yellow',
            }

    def _draw_vehicles(self):
        """Draw vehicles in queues."""
        vehicle_positions = {
            Direction.NORTH: (0.25, 1.5),  # x, y starting position
            Direction.SOUTH: (-0.25, -1.5),
            Direction.EAST: (1.5, 0.25),
            Direction.WEST: (-1.5, -0.25),
        }

        offsets = {
            Direction.NORTH: (0, 0.25),  # dx, dy for each vehicle in queue
            Direction.SOUTH: (0, -0.25),
            Direction.EAST: (0.25, 0),
            Direction.WEST: (-0.25, 0),
        }

        car_width = config.VISUALIZATION_CONFIG['car_width']
        car_length = config.VISUALIZATION_CONFIG['car_length']

        for direction, lane in self.sim.lanes.items():
            base_x, base_y = vehicle_positions[direction]
            dx, dy = offsets[direction]

            for i, vehicle in enumerate(lane.queue[:10]):  # Show max 10 vehicles
                x = base_x + i * dx
                y = base_y + i * dy

                # Vehicle color (red for emergency, blue otherwise)
                color = 'red' if vehicle.is_emergency else 'blue'

                # Draw vehicle as rectangle
                if direction in [Direction.NORTH, Direction.SOUTH]:
                    rect = Rectangle((x - car_width/2, y - car_length/2),
                                   car_width, car_length,
                                   facecolor=color, edgecolor='black', linewidth=1)
                else:
                    rect = Rectangle((x - car_length/2, y - car_width/2),
                                   car_length, car_width,
                                   facecolor=color, edgecolor='black', linewidth=1)
                self.ax_intersection.add_patch(rect)

            # Show queue count if more than 10
            if lane.density > 10:
                text_x = base_x + 10 * dx
                text_y = base_y + 10 * dy
                self.ax_intersection.text(text_x, text_y, f'+{lane.density - 10}',
                                        ha='center', va='center', fontsize=8,
                                        bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    def _draw_fuzzy_dashboard(self):
        """Draw fuzzy controller status."""
        self.ax_fuzzy.axis('off')

        # Get current fuzzy inputs/outputs
        green_lanes = [Direction.NORTH, Direction.SOUTH] if 'NS' in self.sim.light_state.name else [Direction.EAST, Direction.WEST]
        total_density = sum(self.sim.lanes[d].density for d in green_lanes)
        max_wait = max(
            (self.sim.current_time - self.sim.lanes[d].queue[0].arrival_time
             if self.sim.lanes[d].queue else 0)
            for d in green_lanes
        )
        emergency = any(self.sim.lanes[d].emergency_present for d in green_lanes)

        # Display text
        y_pos = 0.9
        line_height = 0.15

        self.ax_fuzzy.text(0.05, y_pos, 'Current Inputs:', fontsize=10, fontweight='bold', transform=self.ax_fuzzy.transAxes)
        y_pos -= line_height

        self.ax_fuzzy.text(0.1, y_pos, f'Density: {total_density:.0f} vehicles', fontsize=9, transform=self.ax_fuzzy.transAxes)
        y_pos -= line_height

        self.ax_fuzzy.text(0.1, y_pos, f'Wait Time: {max_wait:.1f}s', fontsize=9, transform=self.ax_fuzzy.transAxes)
        y_pos -= line_height

        self.ax_fuzzy.text(0.1, y_pos, f'Emergency: {"YES" if emergency else "NO"}',
                          fontsize=9, color='red' if emergency else 'black', transform=self.ax_fuzzy.transAxes)
        y_pos -= line_height * 1.5

        self.ax_fuzzy.text(0.05, y_pos, 'Output:', fontsize=10, fontweight='bold', transform=self.ax_fuzzy.transAxes)
        y_pos -= line_height

        self.ax_fuzzy.text(0.1, y_pos, f'Green Duration: {self.sim.green_duration:.1f}s',
                          fontsize=9, color='green', transform=self.ax_fuzzy.transAxes)

    def _draw_statistics(self):
        """Draw simulation statistics."""
        self.ax_stats.axis('off')

        stats = self.sim.get_statistics()

        y_pos = 0.9
        line_height = 0.12

        self.ax_stats.text(0.05, y_pos, f"Time: {stats['current_time']:.0f}s",
                          fontsize=10, fontweight='bold', transform=self.ax_stats.transAxes)
        y_pos -= line_height * 1.2

        self.ax_stats.text(0.05, y_pos, f"Light: {stats['light_state']}",
                          fontsize=9, transform=self.ax_stats.transAxes)
        y_pos -= line_height

        self.ax_stats.text(0.05, y_pos, f"State Time: {stats['time_in_state']:.1f}s",
                          fontsize=9, transform=self.ax_stats.transAxes)
        y_pos -= line_height * 1.5

        self.ax_stats.text(0.05, y_pos, f"Vehicles Processed: {stats['total_vehicles_processed']}",
                          fontsize=9, transform=self.ax_stats.transAxes)
        y_pos -= line_height

        self.ax_stats.text(0.05, y_pos, f"Avg Wait: {stats['average_wait_time']:.1f}s",
                          fontsize=9, transform=self.ax_stats.transAxes)
        y_pos -= line_height * 1.5

        self.ax_stats.text(0.05, y_pos, "Queue Lengths:", fontsize=9, fontweight='bold', transform=self.ax_stats.transAxes)
        y_pos -= line_height

        for direction_name, count in stats['queues'].items():
            self.ax_stats.text(0.1, y_pos, f"{direction_name}: {count}",
                              fontsize=8, transform=self.ax_stats.transAxes)
            y_pos -= line_height * 0.8

    def _draw_time_info(self):
        """Draw time and control info."""
        self.ax_controls.axis('off')

        info_text = f"Simulation Time: {self.sim.current_time:.1f}s | "
        info_text += f"Status: {'PAUSED' if self.paused else 'RUNNING'} | "
        info_text += f"Arrival Rate: {self.sim.config['arrival_rate']:.2f} vehicles/s"

        self.ax_controls.text(0.5, 0.7, info_text,
                             fontsize=12, ha='center', transform=self.ax_controls.transAxes,
                             bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))

        # Instructions
        instructions = "Click on intersection to trigger emergency vehicle | Press 'p' to pause/resume"
        self.ax_controls.text(0.5, 0.3, instructions,
                             fontsize=9, ha='center', style='italic', transform=self.ax_controls.transAxes)

    def _on_click(self, event):
        """Handle mouse click events."""
        if event.inaxes == self.ax_intersection:
            # Determine which quadrant was clicked
            x, y = event.xdata, event.ydata
            if abs(x) < 1 and abs(y) < 1:
                return  # Clicked in intersection center

            # Trigger emergency vehicle in clicked direction
            if abs(y) > abs(x):
                direction = Direction.NORTH if y > 0 else Direction.SOUTH
            else:
                direction = Direction.EAST if x > 0 else Direction.WEST

            self.sim.trigger_emergency(direction)
            print(f"Emergency vehicle triggered in {direction.name}")

    def _on_key(self, event):
        """Handle keyboard events."""
        if event.key == 'p':
            self.paused = not self.paused
            print(f"Simulation {'paused' if self.paused else 'resumed'}")

    def run(self):
        """Start the visualization."""
        # Connect event handlers
        self.fig.canvas.mpl_connect('button_press_event', self._on_click)
        self.fig.canvas.mpl_connect('key_press_event', self._on_key)

        # Create animation
        interval = 1000 // config.VISUALIZATION_CONFIG['fps']  # ms per frame
        self.anim = FuncAnimation(
            self.fig,
            self._update_frame,
            interval=interval,
            blit=False,
            cache_frame_data=False
        )

        plt.show()


if __name__ == '__main__':
    # Test visualization
    from fuzzy_controller import TrafficLightFuzzyController
    from traffic_simulation import TrafficSimulation

    print("Starting traffic light visualization...")
    print("Controls:")
    print("  - Click on intersection to trigger emergency vehicle")
    print("  - Press 'p' to pause/resume")
    print("-" * 50)

    controller = TrafficLightFuzzyController()
    simulation = TrafficSimulation(controller, config.TRAFFIC_CONFIG)
    viz = TrafficVisualization(simulation)
    viz.run()
