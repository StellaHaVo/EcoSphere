"""visualization.py - EcoSphere graph module (Abram Tadros)

Draws the population graph from the history lists that the simulation
produces (time_list, prey_list, predator_list) and shows species info
when the user clicks a line or a legend label (stretch goal).

The program calls:
    plot_population_graph(time_list, prey_list, predator_list, status)
"""

import matplotlib.pyplot as plt

SPECIES_INFO = {
    "Prey": (
        "PREY (e.g., rabbits)\n"
        "Role: Prey - eaten by predators.\n"
        "Environment: Feeds on plants. Its growth is slowed by the\n"
        "carrying capacity and by predators hunting it."
    ),
    "Predators": (
        "PREDATORS (e.g., foxes)\n"
        "Role: Predator - hunts prey for food.\n"
        "Environment: Depends on prey. If prey becomes scarce,\n"
        "predators starve and their population falls."
    ),
}

PREY_COLOR = "tab:green"
PREDATOR_COLOR = "tab:red"


def validate_history(time_list, prey_list, predator_list):
    """Return True if all three lists are non-empty and the same length."""
    if len(time_list) == 0:
        return False
    return len(time_list) == len(prey_list) == len(predator_list)


def get_species_info(label):
    """Return the description text for 'Prey' or 'Predators'."""
    return SPECIES_INFO.get(label, "No information available.")


def build_figure(time_list, prey_list, predator_list, status=None):
    """Create the figure and return (fig, ax, info_box, line_map)."""
    if not validate_history(time_list, prey_list, predator_list):
        raise ValueError(
            "History lists must be non-empty and have the same length "
            "(time, prey, predators)."
        )

    fig, ax = plt.subplots(figsize=(9, 5.5))
    fig.subplots_adjust(bottom=0.25)

    (prey_line,) = ax.plot(time_list, prey_list, color=PREY_COLOR,
                           linewidth=2, label="Prey")
    (pred_line,) = ax.plot(time_list, predator_list, color=PREDATOR_COLOR,
                           linewidth=2, label="Predators")

    title = "EcoSphere: Predator and Prey Populations Over Time"
    if status:
        title += f"\nStatus: {status}"
    ax.set_title(title)
    ax.set_xlabel("Time step")
    ax.set_ylabel("Population size")
    ax.grid(True, alpha=0.3)

    legend = ax.legend(loc="upper right")

    prey_line.set_picker(True)
    prey_line.set_pickradius(6)
    pred_line.set_picker(True)
    pred_line.set_pickradius(6)

    line_map = {}
    for legend_line, real_line in zip(legend.get_lines(), [prey_line, pred_line]):
        legend_line.set_picker(True)
        legend_line.set_pickradius(8)
        line_map[legend_line] = real_line
    for legend_text, real_line in zip(legend.get_texts(), [prey_line, pred_line]):
        legend_text.set_picker(True)
        line_map[legend_text] = real_line

    info_box = fig.text(
        0.5, 0.08,
        "Click a line or a legend label to learn about that species.",
        ha="center", va="center", fontsize=10,
        bbox=dict(boxstyle="round", facecolor="whitesmoke", edgecolor="gray"),
    )
    return fig, ax, info_box, line_map


def connect_click_events(fig, info_box, line_map):
    """Show species info in the info box when a line/label is clicked."""
    def on_pick(event):
        artist = event.artist
        real_line = artist if artist in line_map.values() else line_map.get(artist)
        if real_line is None:
            return
        info_box.set_text(get_species_info(real_line.get_label()))
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("pick_event", on_pick)


def plot_population_graph(time_list, prey_list, predator_list, status=None):
    """Display the interactive population line graph."""
    try:
        fig, ax, info_box, line_map = build_figure(
            time_list, prey_list, predator_list, status)
    except ValueError as error:
        print(f"Cannot draw graph: {error}")
        return
    connect_click_events(fig, info_box, line_map)
    plt.show()


def save_population_graph(time_list, prey_list, predator_list,
                          filename="population_graph.png", status=None):
    """Save the graph as an image."""
    fig, ax, info_box, line_map = build_figure(
        time_list, prey_list, predator_list, status)
    fig.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"Graph saved to {filename}")


if __name__ == "__main__":
    demo_time = [0, 1, 2, 3, 4, 5, 6, 7]
    demo_prey = [100, 105, 108, 110, 104, 98, 101, 106]
    demo_pred = [20, 19, 21, 18, 17, 19, 20, 19]
    plot_population_graph(demo_time, demo_prey, demo_pred,
                         status="Ecosystem unstable")
