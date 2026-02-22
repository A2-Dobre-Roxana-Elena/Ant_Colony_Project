import csv
import statistics
import time
from ant_colony_model import AntColonyModel

# Configuration
NUM_RUNS = 50
NUM_NODES = 20
NUM_FOOD_NODES = 5
TOTAL_FOOD = 20
NUM_ANTS = 5
EDGE_PROBABILITY = 0.3

def run_simulation(version, seed, verbose=False):
    model = AntColonyModel(
        num_nodes=NUM_NODES,
        num_ants=NUM_ANTS,
        num_food_nodes=NUM_FOOD_NODES,
        edge_probability=EDGE_PROBABILITY,
        version=version,
        verbose=verbose,
        food_amount=TOTAL_FOOD,
        seed=seed
    )
    
    while model.running:
        model.step()
        
    # Return metrics
    # If field_cleared_step is None (e.g. perfect simultaneous finish), use steps
    cleared = model.field_cleared_step if model.field_cleared_step else model.steps
    return cleared, model.steps

def main():
    print(f"Starting Batch Comparison: {NUM_RUNS} runs...")
    print("CONFIGURATION:")
    print(f"  Nodes: {NUM_NODES}")
    print(f"  Food Nodes: {NUM_FOOD_NODES}")
    print(f"  Total Food: {TOTAL_FOOD}")
    print(f"  Ants: {NUM_ANTS}")
    print(f"  Edge Probability: {EDGE_PROBABILITY}")
    print("-" * 60)
    
    results = []
    
    # Store aggregate data for stats
    v1_cleared_times = []
    v1_total_times = []
    v2_cleared_times = []
    v2_total_times = []
    
    start_time = time.time()
    
    for i in range(NUM_RUNS):
        # Use a unique seed for this pair of runs
        seed = 1000 + i
        
        # Run Version 1
        v1_cleared, v1_total = run_simulation(version=1, seed=seed)
        
        # Run Version 2
        v2_cleared, v2_total = run_simulation(version=2, seed=seed)
        
        # Store results
        c_winner = 'V2' if v2_cleared < v1_cleared else ('V1' if v1_cleared < v2_cleared else 'Tie')
        t_winner = 'V2' if v2_total < v1_total else ('V1' if v1_total < v2_total else 'Tie')

        results.append({
            'run_id': i + 1,
            'seed': seed,
            'v1_cleared': v1_cleared,
            'v1_total': v1_total,
            'v2_cleared': v2_cleared,
            'v2_total': v2_total,
            'cleared_winner': c_winner,
            'total_winner': t_winner
        })
        
        v1_cleared_times.append(v1_cleared)
        v1_total_times.append(v1_total)
        v2_cleared_times.append(v2_cleared)
        v2_total_times.append(v2_total)
        
        # Print progress and metrics for this run
        print(f"Run {i+1:2}: Seed {seed} | V1: Clear={v1_cleared:4}, Total={v1_total:4} | V2: Clear={v2_cleared:4}, Total={v2_total:4} | Winner: {t_winner}")

    duration = time.time() - start_time
    print("-" * 60)
    print(f"Batch completed in {duration:.2f} seconds.\n")
    
    # Statistics
    
    print("STATISTICS SUMMARY")
    print("=" * 40)
    print("CONFIGURATION:")
    print(f"  Runs: {NUM_RUNS} | Nodes: {NUM_NODES} | Food Nodes: {NUM_FOOD_NODES}")
    print(f"  Total Food: {TOTAL_FOOD} | Ants: {NUM_ANTS} | Edge Prob: {EDGE_PROBABILITY}")
    print("-" * 60)
    
    # Averages
    print(f"{'Metric':<20} | {'Version 1 (Avg)':<15} | {'Version 2 (Avg)':<15}")
    print("-" * 56)
    print(f"{'Field Cleared Step':<20} | {statistics.mean(v1_cleared_times):<15.2f} | {statistics.mean(v2_cleared_times):<15.2f}")
    print(f"{'Total Completion':<20} | {statistics.mean(v1_total_times):<15.2f} | {statistics.mean(v2_total_times):<15.2f}")
    
    print("\nWIN RATES (Who was faster?)")
    print("=" * 40)
    
    # Win Rates
    v1_wins_clear = sum(1 for r in results if r['cleared_winner'] == 'V1')
    v2_wins_clear = sum(1 for r in results if r['cleared_winner'] == 'V2')
    v1_wins_total = sum(1 for r in results if r['total_winner'] == 'V1')
    v2_wins_total = sum(1 for r in results if r['total_winner'] == 'V2')
    
    print(f"Field Clearing: V1 wins {v1_wins_clear} ({v1_wins_clear/NUM_RUNS:.1%}) | V2 wins {v2_wins_clear} ({v2_wins_clear/NUM_RUNS:.1%})")
    print(f"Total Return:   V1 wins {v1_wins_total} ({v1_wins_total/NUM_RUNS:.1%}) | V2 wins {v2_wins_total} ({v2_wins_total/NUM_RUNS:.1%})")
    
    
    # Save to text file
    txt_file = 'simulation_results.txt'
    with open(txt_file, 'w') as f:
        f.write("SIMULATION RUNS DETAIL\n")
        f.write("=" * 80 + "\n")
        # Header
        f.write(f"{'Run':<5} | {'Seed':<6} | {'V1 Clear':<10} | {'V1 Total':<10} | {'V2 Clear':<10} | {'V2 Total':<10} | {'Winner':<8}\n")
        f.write("-" * 80 + "\n")
        
        # Rows
        for r in results:
            f.write(f"{r['run_id']:<5} | {r['seed']:<6} | {r['v1_cleared']:<10} | {r['v1_total']:<10} | {r['v2_cleared']:<10} | {r['v2_total']:<10} | {r['total_winner']:<8}\n")
            
        f.write("\n\n")
        f.write("STATISTICS SUMMARY\n")
        f.write("=" * 40 + "\n")

        f.write("CONFIGURATION:\n")
        f.write(f"  Runs: {NUM_RUNS} | Nodes: {NUM_NODES} | Food Nodes: {NUM_FOOD_NODES}\n")
        f.write(f"  Total Food: {TOTAL_FOOD} | Ants: {NUM_ANTS} | Edge Prob: {EDGE_PROBABILITY}\n")
        f.write("-" * 56 + "\n")
        f.write(f"{'Metric':<20} | {'Version 1 (Avg)':<15} | {'Version 2 (Avg)':<15}\n")
        f.write(f"{'Field Cleared Step':<20} | {statistics.mean(v1_cleared_times):<15.2f} | {statistics.mean(v2_cleared_times):<15.2f}\n")
        f.write(f"{'Total Completion':<20} | {statistics.mean(v1_total_times):<15.2f} | {statistics.mean(v2_total_times):<15.2f}\n")
        
        f.write("\nWIN RATES (Who was faster?)\n")
        f.write("=" * 40 + "\n")
        f.write(f"Field Clearing: V1 wins {v1_wins_clear} ({v1_wins_clear/NUM_RUNS:.1%}) | V2 wins {v2_wins_clear} ({v2_wins_clear/NUM_RUNS:.1%})\n")
        f.write(f"Total Return:   V1 wins {v1_wins_total} ({v1_wins_total/NUM_RUNS:.1%}) | V2 wins {v2_wins_total} ({v2_wins_total/NUM_RUNS:.1%})\n")
        
    print(f"\nDetailed results saved to {txt_file}")

if __name__ == '__main__':
    main()
