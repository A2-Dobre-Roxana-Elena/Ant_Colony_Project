import mesa
import networkx as nx


class AntAgent(mesa.Agent):
    
    def __init__(self, model):
        super().__init__(model)
        self.type = 'ant'
        
        # State management
        self.carrying_food = False
        self.path_memory = []  # Path taken to reach food (for returning)
        
        # For Version 2
        self.halfway_node = None
        self.deposited_halfway = False
        self.target_halfway = False  # Are we heading to halfway point?
        
        # For avoiding backtracking
        self.last_node = None
        self.just_dropped_food = False
        
    def step(self):
        if self.carrying_food:
            self.return_food()
        else:
            self.search_for_food()
    
    def search_for_food(self):
        current_node = self.pos
        
        # Check if current node has food
        # In Version 2, if we just dropped food here, ignore it and move away
        if self.just_dropped_food:
            self.just_dropped_food = False
            # Fall through to movement logic
        elif self.model.graph.nodes[current_node].get('food', 0) > 0:
            self.pick_up_food()
            return
        
        # Get neighbors
        neighbors = list(self.model.graph.neighbors(current_node))
        
        if not neighbors:
            return  # No neighbors, can't move
            
        # Filter out the previous node to prevent immediate backtracking
        candidate_neighbors = [n for n in neighbors if n != self.last_node]
        
        # If no valid candidates (dead end), allow backtracking
        if not candidate_neighbors:
            candidate_neighbors = neighbors
        
        # Check for pheromone trails on edges leading to neighbors
        pheromone_edges = []
        for neighbor in candidate_neighbors:
            # Check both edge directions
            if self.model.graph.has_edge(current_node, neighbor):
                pheromone = self.model.graph.edges[current_node, neighbor].get('pheromone', 0)
            elif self.model.graph.has_edge(neighbor, current_node):
                pheromone = self.model.graph.edges[neighbor, current_node].get('pheromone', 0)
            else:
                pheromone = 0
            
            if pheromone > 0:
                pheromone_edges.append((neighbor, pheromone))
        
        # Decide movement: follow pheromone or random
        if pheromone_edges:
            # Follow the highest pheromone trail
            next_node = self.follow_pheromone_trail(pheromone_edges)
        else:
            # Random move
            next_node = self.random.choice(candidate_neighbors)
        
        # Move to next node
        if self.model.verbose:
            print(f"  Ant {self.unique_id} moved from Node {self.pos} to Node {next_node}")
        self.last_node = current_node
        self.model.space.move_agent(self, next_node)
    
    def follow_pheromone_trail(self, pheromone_edges):
        # Sort by pheromone value (descending)
        pheromone_edges.sort(key=lambda x: x[1], reverse=True)
        best_neighbor = pheromone_edges[0][0]
        return best_neighbor
    
    def pick_up_food(self):
        current_node = self.pos
        food_amount = self.model.graph.nodes[current_node].get('food', 0)
        
        if food_amount > 0:
            # Take one unit of food
            self.model.graph.nodes[current_node]['food'] -= 1
            self.carrying_food = True
            self.path_memory = [current_node]  # Start tracking path
            
            if self.model.verbose:
                print(f"  Ant {self.unique_id} picked up food at Node {current_node}")
            
            # Calculate halfway point for Version 2
            if self.model.version == 2:
                self.calculate_halfway_point()
    
    def calculate_halfway_point(self):
        current_node = self.pos
        anthill_node = self.model.anthill_node
        
        try:
            # Get shortest path to anthill
            path = nx.shortest_path(self.model.graph, current_node, anthill_node)
            halfway_index = len(path) // 2
            self.halfway_node = path[halfway_index]
            self.deposited_halfway = False
            self.target_halfway = True
        except nx.NetworkXNoPath:
            # Fallback: if no path (shouldn't happen), just go to anthill
            self.halfway_node = anthill_node
            self.deposited_halfway = True
            self.target_halfway = False
    
    def return_food(self):
        if self.model.version == 1:
            self.return_food_v1()
        else:  # version == 2
            self.return_food_v2()
    
    def return_food_v1(self):
        current_node = self.pos
        anthill_node = self.model.anthill_node
        
        # Check if we're at the anthill
        if current_node == anthill_node:
            self.deposit_food_at_anthill()
            return
        
        # Find next node on path to anthill
        try:
            path = nx.shortest_path(self.model.graph, current_node, anthill_node)
            if len(path) > 1:
                next_node = path[1]
            else:
                next_node = anthill_node
        except nx.NetworkXNoPath:
            # Should not happen in connected graph, but handle it
            return
        
        # Deposit pheromone on the edge we're about to traverse
        self.deposit_pheromone(current_node, next_node)
        
        # Move to next node
        if self.model.verbose:
            print(f"  Ant {self.unique_id} moved from Node {self.pos} to Node {next_node}")
        self.last_node = current_node
        self.model.space.move_agent(self, next_node)
        self.path_memory.append(next_node)
        
        # Check again if we reached anthill
        if next_node == anthill_node:
            self.deposit_food_at_anthill()
    
    def return_food_v2(self):
        current_node = self.pos
        anthill_node = self.model.anthill_node
        
        # Determine current target
        if self.target_halfway:
            target_node = self.halfway_node
        else:
            target_node = anthill_node
        
        # Check if we're at the target
        if current_node == target_node:
            if self.target_halfway and not self.deposited_halfway:
                # Deposit food at halfway point
                self.deposit_food_at_halfway()
                self.target_halfway = False  # Now target the anthill
                return
            elif current_node == anthill_node:
                # Reached anthill, done
                self.reset_ant()
                return
        
        # Find next node on path to target
        try:
            path = nx.shortest_path(self.model.graph, current_node, target_node)
            if len(path) > 1:
                next_node = path[1]
            else:
                next_node = target_node
        except nx.NetworkXNoPath:
            return
        
        # Deposit pheromone on the edge
        self.deposit_pheromone(current_node, next_node)
        
        # Move to next node
        if self.model.verbose:
            print(f"  Ant {self.unique_id} moved from Node {self.pos} to Node {next_node}")
        self.last_node = current_node
        self.model.space.move_agent(self, next_node)
        self.path_memory.append(next_node)
        
        # Check if we reached target
        if next_node == target_node:
            if self.target_halfway and not self.deposited_halfway:
                self.deposit_food_at_halfway()
                self.reset_ant() # Version 2: Start searching immediately
                self.just_dropped_food = True
            elif next_node == anthill_node:
                self.reset_ant()
    
    def deposit_pheromone(self, from_node, to_node):
        # Handle undirected graph - edge might be stored either way
        if self.model.graph.has_edge(from_node, to_node):
            edge = (from_node, to_node)
        elif self.model.graph.has_edge(to_node, from_node):
            edge = (to_node, from_node)
        else:
            return  # Edge doesn't exist
        
        # Increase pheromone
        current_pheromone = self.model.graph.edges[edge].get('pheromone', 0)
        self.model.graph.edges[edge]['pheromone'] = current_pheromone + 2.0
        
        if self.model.verbose:
            print(f"  Ant {self.unique_id} added pheromone to edge {edge}")
    
    def deposit_food_at_halfway(self):
        current_node = self.pos
        
        # Check if halfway point happens to be the anthill
        if current_node == self.model.anthill_node:
            self.deposit_food_at_anthill()
            return
            
        current_food = self.model.graph.nodes[current_node].get('food', 0)
        self.model.graph.nodes[current_node]['food'] = current_food + 1
        self.deposited_halfway = True
        
        if self.model.verbose:
            print(f"  Ant {self.unique_id} DEPOSITED food halfway at Node {current_node} (V2)")

        self.deposited_halfway = True
    
    def deposit_food_at_anthill(self):
        self.model.food_collected += 1
        if self.model.verbose:
            print(f"  Ant {self.unique_id} delivered food to Anthill")
        self.reset_ant()
    
    def reset_ant(self):
        self.carrying_food = False
        self.path_memory = []
        self.last_node = None
        self.halfway_node = None
        self.deposited_halfway = False
        self.target_halfway = False
        self.just_dropped_food = False


class AnthillAgent(mesa.Agent):
    
    def __init__(self, model):
        super().__init__(model)
        self.type = 'anthill'
    
    def step(self):
        pass
