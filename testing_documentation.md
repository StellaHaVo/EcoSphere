# EcoSphere — Milestone 4 Testing Documentation

## 1. Testing overview

This document records functional and boundary tests performed against the six-module EcoSphere integration copy:

- `config.py`
- `ecosystem.py`
- `simulation.py`
- `user_interface.py`
- `visualization.py`
- `main.py`

**Test environment:** Python 3.13.5, Matplotlib 3.10.8. The graph tests used Matplotlib's non-interactive `Agg` backend. Input-validation tests supplied responses programmatically and checked that invalid entries caused another prompt.

**Important:** These results describe the exact integration-copy snapshot inspected for this review. Before submission, rerun the tests against the team's final repository version and update this document if any actual result differs.

## 2. Test results

| Test ID | Input / test condition | Expected result | Actual result | Pass/Fail | Notes |
|---|---|---|---|---|---|
| TC-01 | Start with 100 prey and 20 predators | The simulation completes without an exception, runs no more than 100 updates, keeps populations non-negative, and returns a supported status. | Completed 100 updates. Final populations: 796 prey and 20 predators. Status: `Balanced`. All history lists contained 101 entries. | **Pass** | Baseline normal-use test. |
| TC-02 | Enter `-5` for prey, then enter `20`; repeat for predators. | Each input function rejects the negative population, displays an explanation, prompts again, and accepts `20`. | Both functions rejected `-5`, prompted again, and returned `20` after the valid response. | **Pass** | Confirms common negative input handling. |
| TC-03 | Enter `12.5`, then enter `20`. | A decimal population is rejected because the model requires a whole number; the user is prompted again. | Both input functions rejected `12.5` and accepted the following `20`. | **Pass** | A population is represented as an integer. |
| TC-04 | Enter `rabbits`, then enter `20`. | Text that cannot be converted to a whole number is rejected; the user is prompted again. | Both input functions rejected `rabbits` and accepted the following `20`. | **Pass** | Confirms invalid text handling. |
| TC-05 | Start with 1 prey and 20 predators. | Prey can reach zero without either population becoming negative. Predators should decline when prey is unavailable. | Prey reached 0 at time step 1 while 17 predators remained. Both populations reached 0 at time step 9. Final status: `Collapsed`. | **Pass** | Demonstrates prey extinction followed by predator starvation and total collapse. |
| TC-06 | Start with 6 prey and 121 predators. | Predators can reach zero while prey remains; the status should be `Unstable`, not `Collapsed`, when prey is still present. | Predators reached 0 at time step 21 while 4 prey remained. At step 100, populations were 4 prey and 0 predators. Status: `Unstable`. | **Pass** | Demonstrates predator extinction without total ecosystem collapse. |
| TC-07 | Start with 0 prey and 0 predators. | The simulation immediately returns `Collapsed`, without performing an unnecessary update. | Returned `Collapsed` at time step 0. Each history list contained one initial value. | **Pass** | Tests the both-species-extinct boundary condition. |
| TC-08 | Start with 10,000 prey and 20 predators. | Initial prey is capped at the carrying capacity of 1,000, and no recorded prey value exceeds 1,000. | Initial recorded prey was 1,000; the maximum recorded prey was 1,000. At step 100, populations were 804 prey and 20 predators. | **Pass** | Tests carrying-capacity enforcement at initialization and during the simulation. |
| TC-09 | Start with 100 prey and 20 predators; allow the simulation to reach its limit. | The simulation performs at most 100 updates. Since time step 0 is also recorded, a full run has at most 101 history values. | `time_list[-1]` was 100. Each history list contained 101 values. | **Pass** | Distinguishes simulation updates from stored history entries. |
| TC-10 | Inspect histories after normal, extinction, and collapse scenarios. | `len(prey_list) == len(predator_list) == len(time_list)` at every completed run. | All tested runs had equal history-list lengths, including early termination and immediate collapse. | **Pass** | Required for correct graph plotting. |
| TC-11 | Evaluate balanced, unstable, and collapsed sample histories. | A stable six-value history returns `Balanced`; fluctuating populations return `Unstable`; two zero final populations return `Collapsed`. | `[100] * 6` and `[20] * 6` returned `Balanced`. The fluctuating sample returned `Unstable`. Two all-zero histories returned `Collapsed`. | **Pass** | Confirms all three status labels and the six-value observation-window rule. |
| TC-12 | Build a graph from simulation histories; simulate clicks on both plotted lines; call `plot_population_graph()`. | The figure contains prey and predator lines; clicking each line updates the species-information box; the plotting function calls `plt.show()`. | Figure contained two plotted lines. The prey click displayed prey information; the predator click displayed predator information. `plot_population_graph()` called `plt.show()` once. | **Pass** | Figure construction and event callback were programmatically verified. The headless test environment cannot verify an actual desktop window. |
| TC-13 | Enter `+4` for both initial populations. | Both functions should apply the same whole-number format rule. | `begPreyPop()` rejected `+4`, while `begPredatorPop()` accepted it as 4. | **Fail — consistency issue** | Non-blocking for ordinary inputs, but confirms the two functions do not have identical parsing rules. Recommended cleanup: use one shared input helper. |

## 3. Additional boundary observations

- **Zero predator population:** Starting with 500 prey and 0 predators kept the predator history at zero. Prey increased to 897 by step 100, and the final status was `Unstable` because one species was extinct.
- **Zero prey population:** Starting with 0 prey and 20 predators caused predators to decline to zero by step 9. The final status was `Collapsed`.
- **Small populations:** Starting with 1 prey and 20 predators demonstrated that the minimum-one-death rule can cause rapid prey extinction. This is an explicit simplification of the model, not an accidental negative-population error.
- **High populations:** Starting with 1,000 prey and 1,000 predators remained within the population bounds and terminated early when both populations reached zero.

## 4. Graph testing limitation

Graph construction, line creation, callback registration, and species-information updates were tested programmatically. The test environment used Matplotlib's `Agg` backend, which is non-interactive; therefore it emitted a warning when `plt.show()` was called and did not open a desktop window. Before submission, run `python main.py` in the team's normal desktop environment and manually confirm that the graph opens and that clicking each line or legend label displays the correct species information.

## 5. Known issue and recommended follow-up

The two input functions handle the required common invalid cases (negative numbers, decimals, and text), but their parsing implementations differ. In particular, a leading plus sign is accepted by the predator function and rejected by the prey function. A shared helper would make the behavior consistent and reduce duplicated validation logic. After making that change, rerun TC-02 through TC-04 and TC-13, then update the recorded actual results.

## 6. How to rerun the tests

From the project directory:

```bash
python main.py
```

Enter representative values from the table when prompted. For repeatable checks, use the functions directly from a Python test script:

```python
from simulation import run_simulation, evaluate_ecosystem_status

prey_list, predator_list, time_list, status = run_simulation(100, 20)

assert len(prey_list) == len(predator_list) == len(time_list)
assert time_list[-1] <= 100
assert min(prey_list) >= 0
assert min(predator_list) >= 0
assert max(prey_list) <= 1000
assert status in {"Balanced", "Unstable", "Collapsed"}
```

For the graph test, ensure Matplotlib is installed and use a graphical desktop backend for the final manual display check.
