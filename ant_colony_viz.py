import solara
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.figure import Figure
import random

from ant_colony_model import AntColonyModel

# State
model = solara.reactive(None)
step_count = solara.reactive(0)
is_running = solara.reactive(False)
version = solara.reactive(1)
seed = solara.reactive(42)

# Visualization Parameters
FIG_SIZE = (8, 6)

def create_model():
    new_model = AntColonyModel(
        num_nodes=20,
        num_ants=5,
        num_food_nodes=5,
        version=version.value,
        food_amount=20, # Higher amount for longer viz
        seed=seed.value,
        verbose=True
    )
    model.value = new_model
    step_count.value = 0

def step_model():
    if model.value and model.value.running:
        model.value.step()
        step_count.value = model.value.steps
        
        if not model.value.running:
            is_running.value = False

def render_graph():
    if model.value is None:
        create_model()
        
    m = model.value
    graph = m.graph
    
    # Create figure
    fig = Figure(figsize=FIG_SIZE)
    ax = fig.subplots()
    ax.axis('off')
    
    # Positions
    pos = nx.get_node_attributes(graph, 'pos')
    
    # Draw Edges (Pheromones)
    edges = graph.edges()
    weights = [graph.edges[e].get('pheromone', 0) for e in edges]
    
    # Normalize for thickness and color
    # Base thickness = 1, Max thickness = 5
    max_pheromone = max(weights) if weights and max(weights) > 0 else 1.0
    widths = [1 + (w / max_pheromone * 4) for w in weights]
    
    edge_colors = []
    for w in weights:
        if w > 0.5: # Threshold for "significant" trail
            # Intensity of green based on strength
            intensity = min(1.0, 0.4 + (w / max_pheromone) * 0.6)
            edge_colors.append((0, 1, 0, intensity)) # Green with alpha
        else:
            edge_colors.append((0.7, 0.7, 1.0, 0.3)) # Very light blue
            
    nx.draw_networkx_edges(
        graph, pos, ax=ax,
        width=widths,
        edge_color=edge_colors
    )
    
    # Draw Nodes
    node_colors = []
    node_sizes = []
    for n in graph.nodes():
        food = graph.nodes[n].get('food', 0)
        if graph.nodes[n].get('is_anthill', False):
            node_colors.append('black')  # Anthill
            node_sizes.append(150)
        elif food > 0:
            node_colors.append('red')    # Food
            node_sizes.append(100 + food * 10) # Size grows with food
        else:
            node_colors.append('lightgrey')
            node_sizes.append(50)
            
    nx.draw_networkx_nodes(
        graph, pos, ax=ax,
        node_color=node_colors,
        node_size=node_sizes
    )
    
    # Draw Ants (Black Dots)
    ant_positions = []
    for agent in m.agents:
        # Get coordinates of the node the ant is at
        node_id = agent.pos
        x, y = pos[node_id]
        
        # Add slight jitter so ants don't perfectly overlap
        jit = 0.03
        x += random.uniform(-jit, jit)
        y += random.uniform(-jit, jit)
        
        ant_positions.append([x, y])
        
    if ant_positions:
        import numpy as np
        ant_positions = np.array(ant_positions)
        ax.scatter(ant_positions[:, 0], ant_positions[:, 1], c='black', s=30, zorder=5)
        
    ax.set_title(f" Step: {m.steps} | Food Remaining: {sum(graph.nodes[n]['food'] for n in graph.nodes())} / {m.initial_food}")
    
    return fig

@solara.component
def Page():
    # Loop for auto-run
    def runner():
        if is_running.value:
            step_model()
            
    solara.use_effect(runner, [is_running.value, step_count.value]) # React to step changes to trigger next step
    
    with solara.Sidebar():
        solara.Markdown("## Controls")
        solara.Select(label="Version", value=version, values=[1, 2])
        solara.InputInt(label="Seed", value=seed)
        
        solara.Button("Reset / New Graph", on_click=create_model, color="primary")
        
        solara.Markdown("---")
        solara.Markdown("## Playback")
        solara.Button("Step >", on_click=step_model)
        
        def toggle_run():
            is_running.value = not is_running.value
            
        solara.Button("Pause" if is_running.value else "Play", on_click=toggle_run, color="green" if not is_running.value else "red")
        
        solara.Markdown(f"**Step:** {step_count.value}")
        if model.value:
            solara.Markdown(f"**Ants:** {model.value.num_ants}")
            with solara.Card("Food Collected"):
                solara.Text(f"{model.value.food_collected}", style={"font-size": "24px", "font-weight": "bold"})
            
    with solara.Column():
        solara.Markdown("# Ant Colony Optimization")
        
        # Render Plot
        # Convert Matplotlib figure to Solara element
        if model.value:
            fig = render_graph()
            solara.FigureMatplotlib(fig)
        else:
            solara.Button("Initialize Visualization", on_click=create_model)

