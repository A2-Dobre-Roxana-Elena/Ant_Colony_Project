import networkx as nx
import random


def create_random_connected_graph(num_nodes, edge_probability=0.3, seed=None):
    if seed is not None:
        random.seed(seed)
    
    # Keep generating until we get a connected graph
    graph = None
    attempts = 0
    max_attempts = 100
    
    while attempts < max_attempts:
        graph = nx.erdos_renyi_graph(num_nodes, edge_probability, seed=seed)
        if nx.is_connected(graph):
            break
        attempts += 1
        edge_probability += 0.05  # Increase probability if not connected
    
    if not nx.is_connected(graph):
        # Fallback: create a cycle graph (always connected)
        graph = nx.cycle_graph(num_nodes)
        # Add some random edges to make it more interesting
        for _ in range(num_nodes // 2):
            u = random.randint(0, num_nodes - 1)
            v = random.randint(0, num_nodes - 1)
            if u != v and not graph.has_edge(u, v):
                graph.add_edge(u, v)
    
    return graph


def create_grid_graph(rows, cols):
    return nx.grid_2d_graph(rows, cols)


def add_node_properties(graph, anthill_node=0):
    for node in graph.nodes():
        graph.nodes[node]['food'] = 0
        graph.nodes[node]['is_anthill'] = (node == anthill_node)
    
    return graph


def add_edge_properties(graph):
    for edge in graph.edges():
        graph.edges[edge]['pheromone'] = 0.0
    
    return graph


def distribute_food(graph, num_food_nodes, food_range=(1, 10), total_food=None, anthill_node=0, seed=None):
    if seed is not None:
        random.seed(seed)
    
    # Get all nodes except anthill
    available_nodes = [n for n in graph.nodes() if n != anthill_node]
    
    # Select random nodes for food
    num_food_nodes = min(num_food_nodes, len(available_nodes))
    food_nodes = random.sample(available_nodes, num_food_nodes)
    
    
    if total_food is not None:
        # Distribute total food amount
        if total_food < num_food_nodes:
            total_food = num_food_nodes  # Ensure at least 1 per node
            
        # Give 1 to each node first to ensure they are "food nodes"
        for node in food_nodes:
            graph.nodes[node]['food'] = 1
            
        remaining = total_food - num_food_nodes
        
        # Distribute remaining randomly
        for _ in range(remaining):
            node = random.choice(food_nodes)
            graph.nodes[node]['food'] += 1
    else:
        # Legacy: Assign random food amounts from range
        for node in food_nodes:
            food_amount = random.randint(food_range[0], food_range[1])
            graph.nodes[node]['food'] = food_amount
    
    return graph


def setup_graph_positions(graph, layout='spring', seed=None):
    if layout == 'spring':
        pos = nx.spring_layout(graph, seed=seed)
    elif layout == 'circular':
        pos = nx.circular_layout(graph)
    elif layout == 'random':
        pos = nx.random_layout(graph, seed=seed)
    elif layout == 'kamada_kawai':
        pos = nx.kamada_kawai_layout(graph)
    else:
        pos = nx.spring_layout(graph, seed=seed)
    
    # Store positions in node attributes
    for node, position in pos.items():
        graph.nodes[node]['pos'] = position
    
    return pos


def create_configured_graph(num_nodes=20, 
                            num_food_nodes=5, 
                           food_range=(1, 10),
                           total_food=None,
                           anthill_node=0,
                           edge_probability=0.3,
                           layout='spring',
                           seed=42):
    # Create base graph
    graph = create_random_connected_graph(num_nodes, edge_probability, seed)
    
    # Add properties
    graph = add_node_properties(graph, anthill_node)
    graph = add_edge_properties(graph)
    
    # Distribute food
    graph = distribute_food(graph, num_food_nodes, food_range, total_food, anthill_node, seed)
    
    # Setup positions
    setup_graph_positions(graph, layout, seed)
    
    return graph


def build_custom_graph(nodes, edges, food_map, anthill_node=0, layout='spring', seed=None):
    # Create graph
    graph = nx.Graph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(edges)
    
    # Add base properties
    graph = add_node_properties(graph, anthill_node)
    graph = add_edge_properties(graph)
    
    # Set food amounts
    for node, amount in food_map.items():
        if node in graph.nodes:
            graph.nodes[node]['food'] = amount
            
    # Setup positions
    setup_graph_positions(graph, layout, seed)
    
    return graph


if __name__ == '__main__':
    # Test the graph builder
    graph = create_configured_graph(num_nodes=15, num_food_nodes=5)
    
    print(f"Created graph with {graph.number_of_nodes()} nodes and {graph.number_of_edges()} edges")
    print(f"Connected: {nx.is_connected(graph)}")
    
    print("\nNode properties:")
    for node in list(graph.nodes())[:5]:  # Show first 5 nodes
        props = graph.nodes[node]
        print(f"  Node {node}: food={props['food']}, is_anthill={props['is_anthill']}")
    
    print("\nEdge properties:")
    for edge in list(graph.edges())[:5]:  # Show first 5 edges
        props = graph.edges[edge]
        print(f"  Edge {edge}: pheromone={props['pheromone']}")
