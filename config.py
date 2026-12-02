"""Configuration values for the EcoSphere predator-prey simulation.

The rates below are intentionally simple classroom-model assumptions. They
are not calibrated ecological measurements. Keep the model parameters in this
file so the team can tune the simulation without changing its logic.
"""

# The simulation performs no more than this many population updates.
MAX_STEPS = 100

# Prey growth slows as the prey population approaches this limit.
CARRYING_CAPACITY = 1_000

# Per-step rates used by the simplified deterministic model.
PREY_BIRTH_RATE = 0.20
PREY_NATURAL_DEATH_RATE = 0.02
PREDATION_RATE = 0.001
PREDATOR_BIRTH_RATE = 0.05
PREDATOR_NATURAL_DEATH_RATE = 0.05
STARVATION_RATE = 0.10

# A predator population is considered fully supplied when there are at least
# this many prey per predator. Below that ratio, predator reproduction slows
# and starvation increases.
MIN_PREY_PER_PREDATOR = 3

# Status is evaluated using the latest BALANCE_WINDOW simulation intervals.
# A species is considered stable when its recent population range is no more
# than this fraction of its recent mean population.
BALANCE_WINDOW = 5
BALANCE_TOLERANCE = 0.10
