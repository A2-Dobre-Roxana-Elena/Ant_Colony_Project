import mesa
from mesa.datacollection import DataCollector
import networkx as nx

from graph_builder import create_configured_graph, build_custom_graph
from ant_agent import AntAgent, AnthillAgent


# Default parameters
DEFAULT_NUM_NODES = 5
DEFAULT_NUM_ANTS = 2
DEFAULT_NUM_FOOD_NODES = 2
DEFAULT_PHEROMONE_DECAY = 0.1
DEFAULT_EDGE_PROBABILITY = 0.5
DEFAULT_VERSION = 1
DEFAULT_ANTHILL_NODE = 0
DEFAULT_FOOD_AMOUNT = 2


class AntColonyModel(mesa.Model):
    
    def __init__(self,
                 num_nodes=DEFAULT_NUM_NODES,
                 num_ants=DEFAULT_NUM_ANTS,
                 num_food_nodes=DEFAULT_NUM_FOOD_NODES,
                 pheromone_decay=DEFAULT_PHEROMONE_DECAY,
                 edge_probability=DEFAULT_EDGE_PROBABILITY,
                 version=DEFAULT_VERSION,
                 anthill_node=DEFAULT_ANTHILL_NODE,
                 seed=42,
                 verbose=False,
                 food_amount=DEFAULT_FOOD_AMOUNT,
                 custom_graph_data=None):
        super().__init__(seed=seed)
        
        # Store parameters
        self.num_nodes = num_nodes
        self.num_ants = num_ants
        self.num_food_nodes = num_food_nodes
        self.pheromone_decay = pheromone_decay
        self.version = version
        self.anthill_node = anthill_node
        self.verbose = verbose
        self.food_amount = food_amount
        
        # Create the graph
        if custom_graph_data:
            self.graph = build_custom_graph(
                nodes=custom_graph_data['nodes'],
                edges=custom_graph_data['edges'],
                food_map=custom_graph_data.get('food', {}),
                anthill_node=anthill_node,
                seed=seed
            )
            # Update internal params based on custom graph
            self.num_nodes = self.graph.number_of_nodes()
            self.initial_food = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
        else:
            self.graph = create_configured_graph(
                num_nodes=num_nodes,
                num_food_nodes=num_food_nodes,
                total_food=food_amount,
                anthill_node=anthill_node,
                edge_probability=edge_probability,
                layout='spring',
                seed=seed
            )
        
        # Create NetworkGrid space for agents
        self.space = mesa.space.NetworkGrid(self.graph)
        
        # Track metrics
        self.food_collected = 0
        self.initial_food = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
        self.field_cleared_step = None
        
        # Data collection
        self.datacollector = DataCollector(
            model_reporters={
                'Food Remaining': lambda m: sum(m.graph.nodes[n]['food'] for n in m.graph.nodes()),
                'Food Collected': lambda m: m.food_collected,
                'Total Pheromone': lambda m: sum(m.graph.edges[e]['pheromone'] for e in m.graph.edges()),
                'Average Pheromone': lambda m: (
                    sum(m.graph.edges[e]['pheromone'] for e in m.graph.edges()) / len(m.graph.edges())
                    if len(m.graph.edges()) > 0 else 0
                ),
                'Ants Carrying Food': lambda m: sum(
                    1 for a in m.agents if hasattr(a, 'carrying_food') and a.carrying_food
                )
            }
        )
        
        # Place anthill agent
        self.anthill_agent = AnthillAgent(self)
        self.space.place_agent(self.anthill_agent, anthill_node)
        
        # Place ant agents at anthill
        for _ in range(num_ants):
            ant = AntAgent(self)
            self.space.place_agent(ant, anthill_node)
        
        # Collect initial data
        self.datacollector.collect(self)
        
        # Status for UI
        self.status_text = self.get_status_text()
        
    def step(self):
        if self.verbose:
            remaining_food = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
            print(f"Start step {self.steps}: Food remaining: {remaining_food}/{self.initial_food}")
        # Move all agents
        self.agents.shuffle_do('step')
        
        # Decay pheromones
        self.decay_pheromones()
        
        # Collect data
        self.datacollector.collect(self)
        
        # Update status
        self.status_text = self.get_status_text()
        
        # Track field clearing
        remaining_food = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
        if remaining_food == 0 and self.field_cleared_step is None:
            self.field_cleared_step = self.steps
            if self.verbose:
                print(f"Field cleared of food at step {self.steps}!")
        elif remaining_food > 0 and self.field_cleared_step is not None:
            self.field_cleared_step = None

        if self.verbose:
            print(f"End step {self.steps}: Food remaining: {remaining_food}/{self.initial_food}")

        # Check if simulation is complete
        if self.is_complete():
            self.running = False
            if self.verbose:
                print(f"Simulation complete at step {self.steps}!")
                remaining_food = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
                print(f"Final food remaining: {remaining_food}/{self.initial_food}")
    
    def decay_pheromones(self):
        for edge in self.graph.edges():
            current_pheromone = self.graph.edges[edge].get('pheromone', 0)
            new_pheromone = max(0, current_pheromone - self.pheromone_decay)
            self.graph.edges[edge]['pheromone'] = new_pheromone
    
    def is_complete(self):
        return self.food_collected == self.initial_food
    
    def get_status_text(self):
        remaining_food = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
        completion_pct = (self.food_collected / self.initial_food * 100) if self.initial_food > 0 else 0
        
        status = f"**Version {self.version}** | Step: {self.steps}\n\n"
        status += f"Food: {remaining_food}/{self.initial_food} remaining\n"
        status += f"Collected: {self.food_collected} ({completion_pct:.1f}%)\n"
        status += f"Ants carrying: {sum(1 for a in self.agents if hasattr(a, 'carrying_food') and a.carrying_food)}/{self.num_ants}"
        
        if self.is_complete():
            status += f"\n\n**Complete!**\n"
            if self.field_cleared_step:
                status += f"Field Cleared: Step {self.field_cleared_step}\n"
            status += f"All Food Returned: Step {self.steps}"
        
        return status
    
    def get_graph_stats(self):
        food_remaining = sum(self.graph.nodes[n]['food'] for n in self.graph.nodes())
        food_nodes = sum(1 for n in self.graph.nodes() if self.graph.nodes[n]['food'] > 0)
        total_pheromone = sum(self.graph.edges[e]['pheromone'] for e in self.graph.edges())
        avg_pheromone = total_pheromone / len(self.graph.edges()) if len(self.graph.edges()) > 0 else 0
        max_pheromone = max((self.graph.edges[e]['pheromone'] for e in self.graph.edges()), default=0)
        
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges(),
            'food_remaining': food_remaining,
            'food_nodes': food_nodes,
            'food_collected': self.food_collected,
            'total_pheromone': total_pheromone,
            'avg_pheromone': avg_pheromone,
            'max_pheromone': max_pheromone,
            'num_ants': self.num_ants,
            'ants_carrying': sum(1 for a in self.agents if hasattr(a, 'carrying_food') and a.carrying_food)
        }


if __name__ == '__main__':
    # Test the model
    print("Testing Ant Colony Model...")
    
    # Example 1: Standard Random Graph
    # model = AntColonyModel(
    #     version=1,
    #     verbose=True
    # )
    
    # Example 2: Custom Graph
    print("Running with Custom Graph...")
    custom_data = {
        'nodes': [0, 1, 2, 3],
        'edges': [(0, 1), (1, 2), (2, 3), (3, 0)],
        'food': {2: 2}
    }
    
    model = AntColonyModel(
        num_ants=2,
        version=2,
        verbose=True,
        anthill_node=0,
        food_amount=2,
        custom_graph_data=custom_data
    )
    
    print(f"Initial state:")
    print(f"  Nodes: {model.graph.number_of_nodes()}")
    print(f"  Edges: {model.graph.number_of_edges()}")
    print(f"  Food: {model.initial_food}")
    print(f"  Ants: {model.num_ants}")
    print(f"  Anthill: Node {model.anthill_node}")
    
    print("  Food Distribution:")
    for node in model.graph.nodes():
        food = model.graph.nodes[node]['food']
        if food > 0:
            print(f"    Node {node}: {food} units")
    
    print("  Edges:")
    for edge in model.graph.edges():
        print(f"    {edge}")
    
    print("\nRunning simulation until completion...")
    while model.running:
        model.step()
        if model.steps % 10 == 0:
            stats = model.get_graph_stats()
            print(f"  Step {model.steps}: Food remaining = {stats['food_remaining']}, "
                  f"Avg pheromone = {stats['avg_pheromone']:.2f}")
    
    print("\nFinal stats:")
    print(model.get_status_text())
