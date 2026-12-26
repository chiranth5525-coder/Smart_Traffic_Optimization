
import random
import json

from pathlib import Path
from functools import lru_cache

from signal_controller import (
    MIN_GREEN,
    MAX_GREEN,
    TOTAL_GREEN,
    validate_demand,
    build_signal_plan
)

from fitness_function import (
    evaluate_signal_timing
)


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR / "data" / "genetic_algorithm_test.json"
)


# Genetic Algorithm configuration
POPULATION_SIZE = 20

GENERATIONS = 40

CROSSOVER_RATE = 0.80

MUTATION_RATE = 0.20

TOURNAMENT_SIZE = 3

ELITE_COUNT = 2

MUTATION_RANGE = 5

RANDOM_SEED = 42


# Keep green duration within valid limits
def repair_chromosome(ns_green):

    return max(
        MIN_GREEN,
        min(MAX_GREEN, round(ns_green))
    )


# Convert a single gene into a chromosome
def create_chromosome(ns_green):

    ns_green = repair_chromosome(ns_green)

    ew_green = TOTAL_GREEN - ns_green

    return [ns_green, ew_green]


# Generate initial random population
def initialize_population(rng):

    return [

        rng.randint(
            MIN_GREEN,
            MAX_GREEN
        )

        for _ in range(POPULATION_SIZE)
    ]


# Tournament selection
def tournament_selection(
    population,
    evaluate,
    rng
):

    candidates = rng.sample(
        population,
        TOURNAMENT_SIZE
    )

    winner = min(

        candidates,

        key=lambda gene: (

            evaluate(gene)["cost"],

            abs(gene - TOTAL_GREEN / 2)
        )
    )

    return winner


# Arithmetic crossover
def crossover(parent1, parent2, rng):

    if rng.random() >= CROSSOVER_RATE:

        return parent1, parent2

    alpha = rng.random()

    child1 = (

        alpha * parent1

        + (1 - alpha) * parent2
    )

    child2 = (

        alpha * parent2

        + (1 - alpha) * parent1
    )

    return (

        repair_chromosome(child1),

        repair_chromosome(child2)
    )


# Random mutation
def mutate(gene, rng):

    if rng.random() < MUTATION_RATE:

        possible_changes = [

            change

            for change in range(
                -MUTATION_RANGE,
                MUTATION_RANGE + 1
            )

            if change != 0
        ]

        change = rng.choice(
            possible_changes
        )

        gene += change

    return repair_chromosome(gene)


# Main Genetic Algorithm optimizer
def optimize_signal_timing(
    ns_demand,
    ew_demand,
    seed=RANDOM_SEED
):

    validate_demand(
        ns_demand,
        ew_demand
    )

    # Independent random generator
    rng = random.Random(seed)

    # Cache repeated fitness evaluations
    @lru_cache(maxsize=None)
    def evaluate(gene):

        return evaluate_signal_timing(

            ns_demand,

            ew_demand,

            gene
        )

    # Ranking rule
    def ranking_key(gene):

        return (

            evaluate(gene)["cost"],

            abs(gene - TOTAL_GREEN / 2)
        )

    # Generate initial population
    population = initialize_population(rng)

    # Include balanced timing as a baseline
    population[0] = TOTAL_GREEN // 2

    history = []

    # Evaluate initial population and
    # all subsequent generations
    for generation in range(GENERATIONS + 1):

        # Rank individuals by fitness cost
        population.sort(
            key=ranking_key
        )

        best_gene = population[0]

        best_result = evaluate(best_gene)

        average_cost = sum(

            evaluate(gene)["cost"]

            for gene in population

        ) / len(population)

        # Save generation statistics
        history.append({

            "generation": generation,

            "best_chromosome":
                create_chromosome(best_gene),

            "best_cost":
                best_result["cost"],

            "best_fitness":
                best_result["fitness"],

            "average_cost":
                average_cost,

            "unique_individuals":
                len(set(population))
        })

        # Stop after final evaluation
        if generation == GENERATIONS:

            break

        # Elitism: preserve best individuals
        new_population = population[:ELITE_COUNT]

        # Generate remaining individuals
        while len(new_population) < POPULATION_SIZE:

            parent1 = tournament_selection(

                population,

                evaluate,

                rng
            )

            parent2 = tournament_selection(

                population,

                evaluate,

                rng
            )

            child1, child2 = crossover(

                parent1,

                parent2,

                rng
            )

            child1 = mutate(child1, rng)

            child2 = mutate(child2, rng)

            new_population.append(child1)

            if len(new_population) < POPULATION_SIZE:

                new_population.append(child2)

        population = new_population

    # Identify final best solution
    best_gene = min(

        population,

        key=ranking_key
    )

    best_result = evaluate(best_gene)

    ns_green, ew_green = create_chromosome(
        best_gene
    )

    # Generate complete signal phase plan
    signal_plan = build_signal_plan(

        "Genetic Algorithm Controller",

        ns_green,

        ew_green
    )

    # Validate convergence and constraints
    for index in range(1, len(history)):

        previous_cost = history[
            index - 1
        ]["best_cost"]

        current_cost = history[
            index
        ]["best_cost"]

        assert current_cost <= (
            previous_cost + 1e-12
        )

    assert ns_green + ew_green == TOTAL_GREEN

    assert MIN_GREEN <= ns_green <= MAX_GREEN

    assert MIN_GREEN <= ew_green <= MAX_GREEN

    # Find first generation reaching final cost
    convergence_generation = next(

        record["generation"]

        for record in history

        if abs(

            record["best_cost"]

            - best_result["cost"]

        ) <= 1e-12
    )

    return {

        "algorithm":
            "Genetic Algorithm",

        "north_south_demand":
            ns_demand,

        "east_west_demand":
            ew_demand,

        "random_seed":
            seed,

        "population_size":
            POPULATION_SIZE,

        "generations":
            GENERATIONS,

        "best_chromosome":
            [ns_green, ew_green],

        "best_cost":
            best_result["cost"],

        "best_fitness":
            best_result["fitness"],

        "convergence_generation":
            convergence_generation,

        "unique_fitness_evaluations":
            evaluate.cache_info().misses,

        "fitness_cache_hits":
            evaluate.cache_info().hits,

        "estimated_performance":
            best_result,

        "signal_plan":
            signal_plan,

        "generation_history":
            history,

        "constraints_passed":
            True
    }


# Display Genetic Algorithm results
def display_ga_result(result):

    print(
        "\n===== GENERATION PROGRESS ====="
    )

    for record in result["generation_history"]:

        generation = record["generation"]

        if generation % 5 == 0:

            print(

                "Generation:", generation,

                "| Best:",

                record["best_chromosome"],

                "| Cost:",

                round(record["best_cost"], 8),

                "| Fitness:",

                round(record["best_fitness"], 8)
            )

    print("\n===== BEST GA SOLUTION =====")

    print(
        "Best Chromosome:",
        result["best_chromosome"]
    )

    print(
        "Best Fitness Cost:",
        round(result["best_cost"], 8)
    )

    print(
        "Best Fitness Score:",
        round(result["best_fitness"], 8)
    )

    print(
        "Convergence Generation:",
        result["convergence_generation"]
    )

    print(
        "Unique Fitness Evaluations:",
        result["unique_fitness_evaluations"]
    )

    print(
        "Fitness Cache Hits:",
        result["fitness_cache_hits"]
    )

    performance = result[
        "estimated_performance"
    ]

    print(
        "Estimated Average Waiting:",
        performance["average_waiting_seconds"],
        "seconds"
    )

    print(
        "Vehicles Served:",
        performance["total_vehicles_served"]
    )

    print(
        "Remaining Queue:",
        performance["total_remaining_queue"]
    )

    print(
        "Throughput:",
        performance["throughput_percentage"]
    )

    print(
        "Constraints Passed:",
        result["constraints_passed"]
    )


# Independent Genetic Algorithm test
if __name__ == "__main__":

    print(
        "===== GENETIC ALGORITHM SIGNAL OPTIMIZER ====="
    )

    print("Population Size:", POPULATION_SIZE)

    print("Generations:", GENERATIONS)

    print("Crossover Rate:", CROSSOVER_RATE)

    print("Mutation Rate:", MUTATION_RATE)

    print("Random Seed:", RANDOM_SEED)

    scenarios = [

        {
            "name": "Balanced Traffic",
            "ns_demand": 30,
            "ew_demand": 30
        },

        {
            "name": "Heavy North-South Traffic",
            "ns_demand": 55,
            "ew_demand": 15
        },

        {
            "name": "Heavy East-West Traffic",
            "ns_demand": 15,
            "ew_demand": 55
        },

        {
            "name": "Oversaturated Traffic",
            "ns_demand": 100,
            "ew_demand": 30
        },

        {
            "name": "No Traffic",
            "ns_demand": 0,
            "ew_demand": 0
        }
    ]

    results = []

    for scenario in scenarios:

        print("\n" + "=" * 60)

        print("Scenario:", scenario["name"])

        print(
            "NS Arrivals Per Cycle:",
            scenario["ns_demand"]
        )

        print(
            "EW Arrivals Per Cycle:",
            scenario["ew_demand"]
        )

        result = optimize_signal_timing(

            scenario["ns_demand"],

            scenario["ew_demand"]
        )

        display_ga_result(result)

        results.append({

            "scenario": scenario,

            "ga_result": result
        })

    report = {

        "algorithm":
            "Genetic Algorithm",

        "configuration": {

            "population_size":
                POPULATION_SIZE,

            "generations":
                GENERATIONS,

            "crossover_rate":
                CROSSOVER_RATE,

            "mutation_rate":
                MUTATION_RATE,

            "tournament_size":
                TOURNAMENT_SIZE,

            "elite_count":
                ELITE_COUNT,

            "mutation_range":
                MUTATION_RANGE,

            "random_seed":
                RANDOM_SEED
        },

        "results": results,

        "warning": (

            "Optimization uses a simplified "

            "mathematical queue simulation. "

            "Results are not measured SUMO "

            "or real-world traffic performance."
        )
    }

    with open(

        OUTPUT_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            report,

            file,

            indent=4,

            allow_nan=False
        )

    print("\nReport saved to:")

    print(OUTPUT_FILE)

    print(
        "\n===== GENETIC ALGORITHM TEST COMPLETED ====="
    )
