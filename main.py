"""Entry point for EcoSphere: the predator-prey ecosystem simulator."""

from config import CARRYING_CAPACITY, MAX_STEPS
from simulation import run_simulation
from user_interface import begPreyPop, begPredatorPop
from visualization import plot_population_graph


def main():
    """Collect starting populations, run the model, print results, and graph."""
    print("=" * 58)
    print("                 ECOSPHERE SIMULATOR")
    print("      Explore how prey and predator populations change")
    print("=" * 58)
    print(f"The model supports up to {MAX_STEPS} simulation steps.")
    print(f"The prey carrying capacity is {CARRYING_CAPACITY:,}.\n")

    try:
        starting_prey = begPreyPop()
        starting_predators = begPredatorPop()

        if starting_prey > CARRYING_CAPACITY:
            print(
                f"The starting prey population exceeds the carrying capacity. "
                f"It will be set to {CARRYING_CAPACITY:,}."
            )

        prey_list, predator_list, time_list, status = run_simulation(
            starting_prey, starting_predators
        )

        print("\nSIMULATION RESULTS")
        print("-" * 58)
        print(f"Simulation steps completed: {time_list[-1]}")
        print(f"Starting prey: {prey_list[0]:,}")
        print(f"Final prey: {prey_list[-1]:,}")
        print(f"Starting predators: {predator_list[0]:,}")
        print(f"Final predators: {predator_list[-1]:,}")
        print(f"Ecosystem status: {status}")

        if status == "Collapsed":
            print("Both species became extinct. The ecosystem has collapsed.")
        elif status == "Unstable" and (
            prey_list[-1] == 0 or predator_list[-1] == 0
        ):
            print("At least one species became extinct; the ecosystem is unstable.")
        elif status == "Balanced":
            print("Both populations met the model's stability threshold over the most recent observation window.")
        else:
            print("The populations have not reached the model's balance threshold.")

        # The argument order matches Member C's visualization module exactly.
        plot_population_graph(time_list, prey_list, predator_list, status)

    except KeyboardInterrupt:
        print("\nSimulation cancelled by the user.")
    except (TypeError, ValueError) as error:
        # The UI validates normal entries; this also protects direct calls to
        # the simulation if an invalid value reaches this entry point.
        print(f"Unable to run the simulation: {error}")


if __name__ == "__main__":
    main()
