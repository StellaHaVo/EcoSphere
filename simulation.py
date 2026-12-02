"""Simulation loop, population history, and ecosystem status evaluation."""

from config import (
    BALANCE_TOLERANCE,
    BALANCE_WINDOW,
    CARRYING_CAPACITY,
    MAX_STEPS,
)
from ecosystem import update_populations


def _validate_initial_population(value, name):
    """Ensure an initial population is a non-negative whole number."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be a whole-number integer.")
    if value < 0:
        raise ValueError(f"{name} cannot be negative.")
    return value


def _relative_range(values):
    """Measure recent variation as (maximum - minimum) / mean."""
    mean_population = sum(values) / len(values)
    if mean_population == 0:
        return float("inf")
    return (max(values) - min(values)) / mean_population


def evaluate_ecosystem_status(prey_list, predator_list):
    """Return 'Balanced', 'Unstable', or 'Collapsed' for population history.

    'Collapsed' means both species have reached zero. If only one species is
    extinct, the ecosystem is 'Unstable'. Otherwise, the latest five intervals
    are considered 'Balanced' only when each species' relative population
    range is at most BALANCE_TOLERANCE. Short histories are classified as
    'Unstable' because there is not yet enough data to establish stability.
    """
    if not isinstance(prey_list, (list, tuple)) or not isinstance(
        predator_list, (list, tuple)
    ):
        raise TypeError("Population histories must be lists or tuples.")
    if not prey_list or not predator_list:
        raise ValueError("Population histories cannot be empty.")
    if len(prey_list) != len(predator_list):
        raise ValueError("Prey and predator histories must have equal length.")

    for value in prey_list:
        _validate_initial_population(value, "prey history value")
    for value in predator_list:
        _validate_initial_population(value, "predator history value")

    final_prey = prey_list[-1]
    final_predators = predator_list[-1]

    if final_prey == 0 and final_predators == 0:
        return "Collapsed"
    if final_prey == 0 or final_predators == 0:
        return "Unstable"

    # BALANCE_WINDOW is the number of intervals, so inspect one additional
    # value to include both endpoints of those intervals.
    recent_count = BALANCE_WINDOW + 1
    # Require the full configured observation window before calling a system
    # balanced; a short history is not enough evidence of stability.
    if len(prey_list) < recent_count:
        return "Unstable"
    recent_prey = prey_list[-recent_count:]
    recent_predators = predator_list[-recent_count:]

    prey_variation = _relative_range(recent_prey)
    predator_variation = _relative_range(recent_predators)
    if (
        prey_variation <= BALANCE_TOLERANCE
        and predator_variation <= BALANCE_TOLERANCE
    ):
        return "Balanced"
    return "Unstable"


def run_simulation(initial_prey, initial_predators):
    """Run up to MAX_STEPS and return histories plus the final status.

    Return order is (prey_list, predator_list, time_list, status). The initial
    state is stored at time step 0. Consequently, a full 100-step simulation
    contains up to 101 values in each history list.
    """
    initial_prey = _validate_initial_population(initial_prey, "initial_prey")
    initial_predators = _validate_initial_population(
        initial_predators, "initial_predators"
    )

    # Enforce carrying capacity from the first recorded state, not only after
    # the first update.
    initial_prey = min(initial_prey, CARRYING_CAPACITY)

    prey_list = [initial_prey]
    predator_list = [initial_predators]
    time_list = [0]

    # If the user starts with neither species present, the ecosystem is
    # already collapsed. Do not record a meaningless extra simulation step.
    if initial_prey == 0 and initial_predators == 0:
        return prey_list, predator_list, time_list, "Collapsed"

    for step in range(1, MAX_STEPS + 1):
        next_prey, next_predators = update_populations(
            prey_list[-1], predator_list[-1]
        )

        prey_list.append(next_prey)
        predator_list.append(next_predators)
        time_list.append(step)

        # Once both species are extinct, no further updates can change the
        # ecosystem, so stop early and preserve the collapse in the history.
        if next_prey == 0 and next_predators == 0:
            break

    status = evaluate_ecosystem_status(prey_list, predator_list)
    return prey_list, predator_list, time_list, status
