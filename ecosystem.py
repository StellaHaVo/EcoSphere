"""Population calculations for the EcoSphere ecosystem model.

All calculation functions are deterministic and work with whole-number
populations. They calculate changes from the populations at the beginning of
a time step; update_populations() then applies both species' changes together.
"""

from config import (
    CARRYING_CAPACITY,
    MIN_PREY_PER_PREDATOR,
    PREDATION_RATE,
    PREDATOR_BIRTH_RATE,
    PREDATOR_NATURAL_DEATH_RATE,
    PREY_BIRTH_RATE,
    PREY_NATURAL_DEATH_RATE,
    STARVATION_RATE,
)


def _require_population(value, name):
    """Reject values that are not non-negative integers."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be a whole-number integer.")
    if value < 0:
        raise ValueError(f"{name} cannot be negative.")
    return value


def calc_prey_birth(prey):
    """Calculate prey births using logistic growth and carrying capacity."""
    prey = _require_population(prey, "prey")
    if prey == 0 or prey >= CARRYING_CAPACITY:
        return 0

    available_capacity = max(0.0, 1 - (prey / CARRYING_CAPACITY))
    births = round(prey * PREY_BIRTH_RATE * available_capacity)
    return max(0, births)


def calc_prey_death(prey, predators):
    """Calculate total prey deaths from natural causes and predation."""
    prey = _require_population(prey, "prey")
    predators = _require_population(predators, "predators")
    if prey == 0:
        return 0

    # A positive population experiences at least one natural death per step;
    # this avoids tiny populations surviving forever due only to rounding.
    natural_deaths = max(1, round(prey * PREY_NATURAL_DEATH_RATE))
    predation_deaths = round(PREDATION_RATE * prey * predators)
    total_deaths = natural_deaths + predation_deaths
    return min(prey, total_deaths)


def calc_predator_birth(predators, prey):
    """Calculate predator births, reducing reproduction when prey is scarce."""
    predators = _require_population(predators, "predators")
    prey = _require_population(prey, "prey")
    if predators == 0 or prey == 0:
        return 0

    food_needed = MIN_PREY_PER_PREDATOR * predators
    food_support = min(1.0, prey / food_needed)
    expected_births = predators * PREDATOR_BIRTH_RATE * food_support
    births = round(expected_births)

    # With adequate food, allow a small predator group to reproduce even when
    # rounding a fractional expected value would otherwise produce zero.
    if food_support >= 0.75 and expected_births > 0:
        births = max(1, births)
    return max(0, births)


def calc_predator_death(predators, prey):
    """Calculate predator deaths from natural causes and food scarcity."""
    predators = _require_population(predators, "predators")
    prey = _require_population(prey, "prey")
    if predators == 0:
        return 0

    natural_deaths = max(1, round(predators * PREDATOR_NATURAL_DEATH_RATE))

    food_needed = MIN_PREY_PER_PREDATOR * predators
    food_shortage = max(0.0, 1 - (prey / food_needed))
    starvation_deaths = 0
    if food_shortage > 0 and STARVATION_RATE > 0:
        # At least one predator dies when food is insufficient, including
        # when a small population would otherwise round down to zero deaths.
        starvation_deaths = max(
            1, round(predators * STARVATION_RATE * food_shortage)
        )

    return min(predators, natural_deaths + starvation_deaths)


def update_populations(prey, predators):
    """Return the next (prey, predator) populations after one time step.

    Births and deaths for both species are calculated from the same starting
    populations. This avoids updating one species early and unintentionally
    using a mixture of old and new population values.
    """
    prey = _require_population(prey, "prey")
    predators = _require_population(predators, "predators")

    prey_births = calc_prey_birth(prey)
    prey_deaths = calc_prey_death(prey, predators)
    predator_births = calc_predator_birth(predators, prey)
    predator_deaths = calc_predator_death(predators, prey)

    next_prey = prey + prey_births - prey_deaths
    next_predators = predators + predator_births - predator_deaths

    # Populations cannot be negative, and prey cannot exceed its carrying
    # capacity. Predators have no separate carrying-capacity parameter.
    next_prey = min(CARRYING_CAPACITY, max(0, next_prey))
    next_predators = max(0, next_predators)
    return next_prey, next_predators
