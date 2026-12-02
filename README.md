# EcoSphere — Ecosystem Balance Simulator

## Project Overview

EcoSphere is a Python predator-prey ecosystem simulator. The user enters starting populations for prey and predators. The program models births, natural deaths, predation, food scarcity, and prey carrying capacity over a series of simulation steps. It stores the population history, reports an ecosystem status, and displays a Matplotlib graph after the simulation finishes. Clicking a plotted line or its legend label displays information about that species.

EcoSphere is designed as an educational demonstration of simplified predator-prey relationships. It is not intended to predict the population of a real ecosystem.

## Installation and Execution

The project uses Python and Matplotlib. The testing record for this project lists Python 3.13.5 and Matplotlib 3.10.8 as the test environment.

Install Matplotlib:

```bash
python -m pip install matplotlib
```

From the directory containing the six Python modules, run:

```bash
python main.py
```

Enter a non-negative whole-number starting population when prompted for prey and predators. After the simulation completes, the program prints the final populations and ecosystem status, then opens the population graph. The graph is displayed after the simulation; the program does not provide real-time population animation.

## Project Files

| File | Responsibility |
|---|---|
| `config.py` | Stores model rates, carrying capacity, maximum steps, and status thresholds. |
| `ecosystem.py` | Calculates prey and predator births and deaths, then updates both populations. |
| `simulation.py` | Runs the simulation, records history lists, handles early collapse, and evaluates ecosystem status. |
| `user_interface.py` | Prompts for and validates the initial prey and predator populations. |
| `visualization.py` | Builds the Matplotlib graph and handles clickable species information. |
| `main.py` | Connects user input, simulation, printed results, and graph display. |

## Main Features

- Accepts initial prey and predator populations.
- Rejects negative values, decimal values, and text that cannot be converted to a whole number.
- Simulates births, natural deaths, predation, and starvation.
- Applies a carrying capacity to the prey population.
- Records `prey_list`, `predator_list`, and `time_list`.
- Stops when both species become extinct or after a maximum of 100 updates.
- Classifies the final state as `Balanced`, `Unstable`, or `Collapsed`.
- Displays both population histories in a Matplotlib line graph.
- Allows the user to click a plotted line or legend label to display information about the corresponding species.

## Simulation Assumptions

EcoSphere is a deterministic classroom model. Each simulation step is an abstract unit of time and does not represent a specific number of days, months, or years. Populations are whole-number counts. The program uses fixed model parameters rather than measured ecological data or random environmental events.

The current settings in `config.py` are:

| Parameter | Value | Meaning |
|---|---:|---|
| `MAX_STEPS` | 100 | Maximum number of population updates. |
| `CARRYING_CAPACITY` | 1,000 | Maximum permitted prey population. |
| `PREY_BIRTH_RATE` | 0.20 | Prey reproduction rate before the carrying-capacity adjustment. |
| `PREY_NATURAL_DEATH_RATE` | 0.02 | Prey natural-death rate. |
| `PREDATION_RATE` | 0.001 | Coefficient used to estimate prey lost to predation. |
| `PREDATOR_BIRTH_RATE` | 0.05 | Predator reproduction rate when food is sufficient. |
| `PREDATOR_NATURAL_DEATH_RATE` | 0.05 | Predator natural-death rate. |
| `STARVATION_RATE` | 0.10 | Rate used to calculate additional deaths under food shortage. |
| `MIN_PREY_PER_PREDATOR` | 3 | Prey-per-predator ratio used for full food support. |
| `BALANCE_WINDOW` | 5 | Number of recent simulation intervals used for status evaluation. |
| `BALANCE_TOLERANCE` | 0.10 | Maximum relative population range for the Balanced classification. |

Both species' births and deaths for a step are calculated from the populations at the beginning of that step. The program then applies both updates together. This prevents the calculation order from giving one species an unintended advantage by using the other species' already-updated population.

A minimum of one natural death is applied per step when a species has a positive population. When predators face food scarcity, the model also applies at least one starvation death. This avoids small positive populations experiencing no deaths solely because a fractional result rounded to zero, but it can cause abrupt changes in small populations.

## Predator-Prey Model Explanation

Let `P` be the prey population, `D` the predator population, and `K` the prey carrying capacity.

### Prey Births

Prey reproduction uses a logistic-growth adjustment:

```text
prey_births = round(P * PREY_BIRTH_RATE * max(0, 1 - P / K))
```

As prey approaches `K`, the growth adjustment approaches zero and births slow. If prey is already at or above carrying capacity, the program calculates no additional prey births.

### Prey Deaths

Prey deaths combine natural mortality and predation:

```text
natural_deaths = max(1, round(P * PREY_NATURAL_DEATH_RATE))
predation_deaths = round(PREDATION_RATE * P * D)
total_prey_deaths = min(P, natural_deaths + predation_deaths)
```

The calculation returns zero deaths when the prey population is zero. Otherwise, total deaths cannot exceed the available prey population.

### Predator Births and Food Availability

The model estimates the food required for full predator support as:

```text
food_needed = MIN_PREY_PER_PREDATOR * D
food_support = min(1.0, P / food_needed)
```

This calculation is used when the predator population is positive. Predator births are based on the predator birth rate multiplied by the food-support factor. When prey is scarce, food support falls and predator reproduction is reduced. For a small predator population with adequate food, the implementation allows at least one birth when the expected number of births is positive.

### Predator Deaths

Predator deaths include natural mortality and additional starvation deaths when the available prey is below the food-support threshold. Total deaths are limited to the current predator population. When prey is absent, predator births are zero and starvation contributes to predator decline.

## Carrying Capacity

The prey carrying capacity is `CARRYING_CAPACITY = 1000`. It represents the maximum prey population permitted by this simplified environment. Prey growth slows as the population approaches this limit, and the simulation caps the initial recorded prey value and every updated prey value at 1,000. The model does not define a separate numeric carrying capacity for predators; predator population changes are limited indirectly through food-dependent reproduction and starvation.

A complete simulation can contain 101 entries in each history list: the initial population at time step 0 plus up to 100 updates.

## Ecosystem Status Evaluation

EcoSphere uses three status labels:

- **Collapsed:** Both final populations are zero.
- **Unstable:** Exactly one species is extinct, the recent population variation exceeds the threshold, or the history is too short to evaluate stability.
- **Balanced:** Both species are present and each species' recent relative population range is no greater than 10 percent of its recent mean.

The status function uses a five-interval observation window. Five intervals require six population values, including both endpoints. For each species, the recent relative range is calculated as:

```text
relative_range = (maximum_recent_population - minimum_recent_population) / mean_recent_population
```

Both species must meet the `0.10` threshold for the final status to be `Balanced`. This label describes the program's rule; it does not prove that a real ecosystem is sustainable or that populations were stable throughout the entire simulation.

## Input Validation

Both prompts require non-negative whole-number populations. Negative numbers, decimal values, and text that cannot be converted to an integer are rejected, and the user is prompted again. Zero is accepted so that extinction conditions can be tested. The simulation module also validates direct function inputs and rejects values that are not non-negative integers.

**Known input-format detail:** The current two input functions use different parsing methods. `begPreyPop()` uses digit checking, while `begPredatorPop()` converts with `int()` inside `try/except`. As a result, both reject common invalid inputs such as negative numbers, decimals, and ordinary text, but `+4` is rejected by the prey prompt and accepted by the predator prompt. Enter unsigned whole numbers such as `4` for consistent behavior. This is recorded as TC-13 in the testing document.

## Design Trade-Offs

The team chose a deterministic model with fixed rates and integer populations instead of a stochastic or scientifically calibrated model. This makes results repeatable and allows the calculations to be explained and tested within the scope of CS 100, but it omits environmental randomness and many real ecological variables.

The team also chose a fixed prey carrying capacity and a 100-update limit to keep the simulation bounded. Ecosystem status is determined by a clear five-interval, 10-percent rule rather than a more complex ecological stability analysis. These choices prioritize readability, predictable behavior, and a manageable project scope over biological realism.

## Limitations

- The model includes only one prey group and one predator group.
- It does not represent migration, age differences, disease, weather, seasons, or multiple habitats.
- The rates are illustrative classroom assumptions, not calibrated biological measurements.
- Whole-number rounding and minimum-one-death rules can create abrupt changes in small populations.
- Predator birth and natural-death rates are both 5 percent, so with sufficient food those effects can approximately offset one another.
- Only prey has an explicit numeric carrying capacity; predator limits are represented through food availability.
- The status thresholds are program-defined classifications, not scientific conclusions about ecosystem health.
- The graph displays results after the simulation completes; it is not a real-time animation.

## Testing

The project's test cases and actual results are documented in [`testing_documentation.md`](testing_documentation.md). They cover normal simulation, negative input, decimal input, string input, prey extinction, predator extinction, total collapse, carrying capacity, maximum simulation length, history-list synchronization, ecosystem status evaluation, and graph generation.

The testing document records the Python and Matplotlib versions used and explains the limitation of graph testing in a headless environment. Before submission, run the final program on a normal desktop environment and confirm that the graph opens and that clicking each line and legend label displays the correct species description.

## External Modules

- **Matplotlib:** Used by `visualization.py` to draw population lines and support clickable graph interactions.
- **Python standard library:** The remaining reviewed modules use built-in Python functionality. No other third-party package is required by this code snapshot.

## Team Contributions

| Team Member | Role | Work Completed |
|---|---|---|
| Stella Vo | Simulation developer | Developed the configuration and core simulation modules: `config.py`, `ecosystem.py`, `simulation.py`, and `main.py`. Work included model parameters, population calculations, history tracking, status evaluation, and application integration. |
| Samiyah Hogan | Input validation and testing | Developed the input functions in `user_interface.py` and focused on validation and testing, including checks for invalid entries and boundary conditions. |
| Abram Tadros | Visualization and documentation | Developed the Matplotlib visualization in `visualization.py`, including labels, species information, and clickable line and legend interactions; contributed to the supporting project documentation. |

The team combined the modules by agreeing on function interfaces and history-list names, then checking that the simulation output matched the visualization inputs. The project was tested as an integrated program rather than only as separate files.

## AI Use Statement

Our team used ChatGPT and Claude as learning and planning tools during the development of EcoSphere. They helped us understand Matplotlib concepts such as graph plotting, labeling, connecting plotting functions, and implementing clickable graph elements. AI was also used to organize project tasks and deadlines, and to explore initial approaches for interactive graph features. However, the team remained responsible for selecting appropriate ideas, understanding the code, and making all final implementation decisions.

AI-generated suggestions were treated as drafts that required review, testing, and adaptation before being included in the project. We verified graph functionality by reviewing code, running the program, and testing interactions and module integration rather than relying on AI explanations alone. We also corrected inaccurate descriptions, such as a claim that the graph was a real-time animation, ensuring the documentation matched the actual implementation. Overall, AI was most valuable for helping us learn new concepts, evaluate technical ideas, and improve our understanding, while the final design, testing, and submitted work remained the team’s responsibility.



