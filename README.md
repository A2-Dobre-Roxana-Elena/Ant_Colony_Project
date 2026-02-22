# Ant Colony Optimization (ACO) - Multi-Agent System

![Simulation Visualization](simulation_ui.png)

## 🎓 Academic Context
This project was developed as the **Final Project** for the **Multi-Agent Systems (MAS)** course, part of the **Artificial Intelligence** Master's Program.

*   **University**: [Gheorghe Asachi Technical University of Iași](https://www.tuiasi.ro/) (Universitatea Tehnică „Gheorghe Asachi” din Iaşi)
*   **Faculty**: [Faculty of Automatic Control and Computer Engineering](https://ac.tuiasi.ro/) (Facultatea de Automatică și Calculatoare)

---

## 📝 Project Overview
This repository implements an **Ant Colony Optimization (ACO)** algorithm using an agent-based modeling approach (Mesa library). The simulation environment is a connected graph where ants search for food and return it to the anthill, using pheromone-based communication (stigmergy) to optimize their paths.

The project compares two distinct foraging strategies:
*   **Version 1**: Ants pick up food and return it directly to the anthill.
*   **Version 2**: Ants deposit food at a calculated midpoint (halfway) between the source and the base, increasing exploration efficiency.

## 🚀 Key Features
*   **Dynamic Graph Environment**: Randomized or custom connected graphs.
*   **Stigmergic Communication**: Ants deposit pheromones that guide others to food sources.
*   **Pheromone Decay**: Realistic evaporation of paths over time.
*   **Performance Metrics**: Tracking "Field Cleared" vs "Total Completion" steps.
*   **Interactive Visualization**: Real-time playback and controls via Solara.
*   **Statistical Analysis**: Batch runner for comparing strategy efficiency across hundreds of runs.

---

## 📂 Project Structure
*   `ant_agent.py`: Logic for `AntAgent` (Search/Return/Pheromone).
*   `ant_colony_model.py`: Core simulation model and environment management.
*   `graph_builder.py`: Algorithms for generating connected random graphs.
*   `ant_colony_viz.py`: Interactive Solara-based UI.
*   `batch_runner.py`: Tool for large-scale statistical comparisons.
*   `experimente mas.txt`: Recorded results from various experimental setups.

---

## 🛠️ Installation & Usage

### 1. Requirements
Ensure you have Python 3.10+ installed.
```bash
pip install mesa solara networkx matplotlib numpy
```

### 2. Run Interactive Visualization
```bash
solara run ant_colony_viz.py
```

### 3. Run Statistical Comparisons
```bash
python batch_runner.py
```

---

Detailed performance analysis shows that **Version 2 (Half-way deposit)** significantly reduces the time to clear the field in most scenarios by creating a "relay" system for the food units, though **Version 1** remains more robust in very high-density or extremely large graphs.

> [!NOTE]
> For a full statistical analysis and in-depth comparison of the two foraging strategies, please refer to the **Technical Report** included in this repository.

---

