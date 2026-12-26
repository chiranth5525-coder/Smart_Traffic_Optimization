
import json
import math

from pathlib import Path
from statistics import mean, pstdev
from time import perf_counter

from signal_controller import (
    MIN_GREEN,
    MAX_GREEN,
    TOTAL_GREEN,
    validate_signal_plan
)

from fitness_function import (
    evaluate_signal_timing
)

from genetic_algorithm import (
    optimize_signal_timing
)


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR / "data" / "ga_validation_results.json"
)


# Validation configuration
RANDOM_SEEDS = [
    1, 7, 13, 21, 42,
    55, 77, 100, 123, 2026
]

TOLERANCE = 1e-10

NEAR_OPTIMAL_THRESHOLD = 1.0


# Traffic demand scenarios
SCENARIOS = [

    ("No Traffic", 0, 0),

    ("Very Light Traffic", 5, 5),

    ("Balanced Traffic", 30, 30),

    ("Moderate North-South", 40, 25),

    ("Moderate East-West", 25, 40),

    ("Heavy North-South", 55, 15),

    ("Heavy East-West", 15, 55),

    ("North-South Only", 60, 0),

    ("East-West Only", 0, 60),

    ("High Balanced Traffic", 45, 45),

    ("Oversaturated Traffic", 100, 30),

    ("Extreme Traffic", 150, 100)
]


# Find the exact reference optimum
def find_reference_optimum(
    ns_demand,
    ew_demand
):

    start_time = perf_counter()

    candidates = [

        evaluate_signal_timing(
            ns_demand,
            ew_demand,
            ns_green
        )

        for ns_green in range(
            MIN_GREEN,
            MAX_GREEN + 1
        )
    ]

    best_result = min(

        candidates,

        key=lambda result: (

            result["cost"],

            abs(
                result["north_south_green"]
                - TOTAL_GREEN / 2
            )
        )
    )

    execution_time = (
        perf_counter() - start_time
    )

    return {

        "best_chromosome":
            best_result["chromosome"],

        "best_cost":
            best_result["cost"],

        "best_fitness":
            best_result["fitness"],

        "execution_time_ms":
            execution_time * 1000,

        "fitness_evaluations":
            len(candidates)
    }


# Calculate optimality gap
def calculate_optimality_gap(
    ga_cost,
    reference_cost
):

    difference = ga_cost - reference_cost

    # GA cannot legitimately beat
    # an exhaustive reference optimum
    if difference < -TOLERANCE:

        raise ValueError(
            "GA cost is below reference optimum."
        )

    if abs(difference) <= TOLERANCE:

        return 0.0

    if reference_cost <= TOLERANCE:

        return None

    return max(

        0.0,

        difference / reference_cost * 100
    )


# Validate one Genetic Algorithm result
def validate_ga_result(result):

    ns_green, ew_green = (
        result["best_chromosome"]
    )

    validate_signal_plan(
        ns_green,
        ew_green
    )

    assert isinstance(ns_green, int)

    assert isinstance(ew_green, int)

    assert MIN_GREEN <= ns_green <= MAX_GREEN

    assert MIN_GREEN <= ew_green <= MAX_GREEN

    assert ns_green + ew_green == TOTAL_GREEN

    assert math.isfinite(result["best_cost"])

    assert result["best_cost"] >= 0

    assert 0 < result["best_fitness"] <= 1

    # Verify cost and fitness consistency
    expected_fitness = (

        1 / (1 + result["best_cost"])
    )

    assert abs(

        expected_fitness

        - result["best_fitness"]

    ) <= TOLERANCE

    # Verify convergence history
    history = result["generation_history"]

    assert len(history) == (
        result["generations"] + 1
    )

    for index in range(1, len(history)):

        previous_cost = history[
            index - 1
        ]["best_cost"]

        current_cost = history[
            index
        ]["best_cost"]

        assert current_cost <= (
            previous_cost + TOLERANCE
        )

    assert abs(

        history[-1]["best_cost"]

        - result["best_cost"]

    ) <= TOLERANCE

    # Verify vehicle conservation
    performance = result[
        "estimated_performance"
    ]

    arrivals = performance[
        "total_vehicle_arrivals"
    ]

    accounted = (

        performance["total_vehicles_served"]

        + performance["total_remaining_queue"]
    )

    assert abs(
        arrivals - accounted
    ) <= 0.02

    return True


# Test one scenario using multiple seeds
def validate_scenario(
    name,
    ns_demand,
    ew_demand
):

    reference = find_reference_optimum(

        ns_demand,

        ew_demand
    )

    runs = []

    for seed in RANDOM_SEEDS:

        start_time = perf_counter()

        result = optimize_signal_timing(

            ns_demand,

            ew_demand,

            seed=seed
        )

        execution_time_ms = (

            perf_counter() - start_time

        ) * 1000

        validate_ga_result(result)

        gap = calculate_optimality_gap(

            result["best_cost"],

            reference["best_cost"]
        )

        exact_match = abs(

            result["best_cost"]

            - reference["best_cost"]

        ) <= TOLERANCE

        near_optimal = (

            gap is not None

            and gap <= NEAR_OPTIMAL_THRESHOLD
        )

        runs.append({

            "seed": seed,

            "best_chromosome":
                result["best_chromosome"],

            "best_cost":
                result["best_cost"],

            "best_fitness":
                result["best_fitness"],

            "optimality_gap_percentage":
                gap,

            "exact_optimum_matched":
                exact_match,

            "near_optimal":
                near_optimal,

            "execution_time_ms":
                execution_time_ms,

            "convergence_generation":
                result["convergence_generation"],

            "unique_fitness_evaluations":
                result["unique_fitness_evaluations"],

            "constraints_passed":
                True
        })

    # Reproducibility check using seed 42
    original = next(

        run

        for run in runs

        if run["seed"] == 42
    )

    repeated = optimize_signal_timing(

        ns_demand,

        ew_demand,

        seed=42
    )

    reproducible = (

        original["best_chromosome"]

        == repeated["best_chromosome"]

        and abs(

            original["best_cost"]

            - repeated["best_cost"]

        ) <= TOLERANCE

        and original["convergence_generation"]

        == repeated["convergence_generation"]
    )

    assert reproducible

    exact_count = sum(

        run["exact_optimum_matched"]

        for run in runs
    )

    near_optimal_count = sum(

        run["near_optimal"]

        for run in runs
    )

    gaps = [

        run["optimality_gap_percentage"]

        for run in runs

        if run["optimality_gap_percentage"]
        is not None
    ]

    costs = [

        run["best_cost"]

        for run in runs
    ]

    average_ga_time = mean(

        run["execution_time_ms"]

        for run in runs
    )

    average_evaluations = mean(

        run["unique_fitness_evaluations"]

        for run in runs
    )

    evaluation_reduction = (

        1 - average_evaluations

        / reference["fitness_evaluations"]

    ) * 100

    summary = {

        "total_runs":
            len(runs),

        "exact_optimum_matches":
            exact_count,

        "exact_success_rate":
            exact_count / len(runs) * 100,

        "near_optimal_matches":
            near_optimal_count,

        "near_optimal_success_rate":
            near_optimal_count / len(runs) * 100,

        "average_optimality_gap":
            mean(gaps) if gaps else None,

        "maximum_optimality_gap":
            max(gaps) if gaps else None,

        "undefined_gap_runs":
            len(runs) - len(gaps),

        "average_best_cost":
            mean(costs),

        "cost_standard_deviation":
            pstdev(costs),

        "average_ga_time_ms":
            average_ga_time,

        "reference_time_ms":
            reference["execution_time_ms"],

        "average_convergence_generation":
            mean(
                run["convergence_generation"]
                for run in runs
            ),

        "maximum_convergence_generation":
            max(
                run["convergence_generation"]
                for run in runs
            ),

        "average_unique_evaluations":
            average_evaluations,

        "evaluation_reduction_percentage":
            evaluation_reduction,

        "constraint_violations":
            0,

        "reproducible":
            reproducible
    }

    return {

        "scenario": name,

        "north_south_demand": ns_demand,

        "east_west_demand": ew_demand,

        "reference": reference,

        "summary": summary,

        "runs": runs
    }


# Display scenario validation
def display_scenario(result):

    summary = result["summary"]

    reference = result["reference"]

    print("\n" + "=" * 60)

    print("Scenario:", result["scenario"])

    print(
        "NS Demand:",
        result["north_south_demand"]
    )

    print(
        "EW Demand:",
        result["east_west_demand"]
    )

    print(
        "Reference Chromosome:",
        reference["best_chromosome"]
    )

    print(
        "Reference Cost:",
        round(reference["best_cost"], 8)
    )

    print("\nSeed-wise Results:")

    for run in result["runs"]:

        gap = run["optimality_gap_percentage"]

        gap_text = (

            f"{gap:.6f}%"

            if gap is not None

            else "Undefined"
        )

        print(

            f'Seed: {run["seed"]:4d}'

            f' | Best: {run["best_chromosome"]}'

            f' | Gap: {gap_text}'

            f' | Exact: {run["exact_optimum_matched"]}'

            f' | Generation: '

            f'{run["convergence_generation"]}'
        )

    print("\nScenario Summary:")

    for key, value in summary.items():

        if isinstance(value, float):

            value = round(value, 6)

        print(f"{key}: {value}")


# Main validation program
if __name__ == "__main__":

    print(
        "===== GENETIC ALGORITHM ROBUSTNESS TEST ====="
    )

    print(
        "Traffic Scenarios:",
        len(SCENARIOS)
    )

    print(
        "Random Seeds:",
        len(RANDOM_SEEDS)
    )

    print(
        "Total GA Experiments:",
        len(SCENARIOS) * len(RANDOM_SEEDS)
    )

    results = []

    start_time = perf_counter()

    for name, ns_demand, ew_demand in SCENARIOS:

        result = validate_scenario(

            name,

            ns_demand,

            ew_demand
        )

        results.append(result)

        display_scenario(result)

    all_runs = [

        run

        for result in results

        for run in result["runs"]
    ]

    total_runs = len(all_runs)

    exact_matches = sum(

        run["exact_optimum_matched"]

        for run in all_runs
    )

    near_optimal_matches = sum(

        run["near_optimal"]

        for run in all_runs
    )

    all_gaps = [

        run["optimality_gap_percentage"]

        for run in all_runs

        if run["optimality_gap_percentage"]
        is not None
    ]

    total_ga_evaluations = sum(

        run["unique_fitness_evaluations"]

        for run in all_runs
    )

    # Equivalent exhaustive evaluations
    # if performed once per GA experiment
    exhaustive_equivalent = (

        total_runs

        * (MAX_GREEN - MIN_GREEN + 1)
    )

    total_reference_evaluations = sum(

        result["reference"]["fitness_evaluations"]

        for result in results
    )

    overall_summary = {

        "total_scenarios":
            len(results),

        "random_seeds_per_scenario":
            len(RANDOM_SEEDS),

        "total_ga_experiments":
            total_runs,

        "additional_reproducibility_runs":
            len(results),

        "exact_optimum_matches":
            exact_matches,

        "overall_exact_success_rate":
            exact_matches / total_runs * 100,

        "near_optimal_matches":
            near_optimal_matches,

        "overall_near_optimal_success_rate":
            near_optimal_matches / total_runs * 100,

        "average_optimality_gap":
            mean(all_gaps) if all_gaps else None,

        "maximum_optimality_gap":
            max(all_gaps) if all_gaps else None,

        "undefined_gap_runs":
            total_runs - len(all_gaps),

        "average_ga_execution_time_ms":
            mean(
                run["execution_time_ms"]
                for run in all_runs
            ),

        "average_exhaustive_time_ms":
            mean(
                result["reference"]["execution_time_ms"]
                for result in results
            ),

        "average_convergence_generation":
            mean(
                run["convergence_generation"]
                for run in all_runs
            ),

        "maximum_convergence_generation":
            max(
                run["convergence_generation"]
                for run in all_runs
            ),

        "total_ga_unique_evaluations":
            total_ga_evaluations,

        "actual_reference_evaluations":
            total_reference_evaluations,

        "equivalent_exhaustive_evaluations":
            exhaustive_equivalent,

        "evaluation_reduction_percentage":
            (
                1 - total_ga_evaluations
                / exhaustive_equivalent
            ) * 100,

        "constraint_violations":
            0,

        "all_reproducibility_checks_passed":
            all(
                result["summary"]["reproducible"]
                for result in results
            ),

        "total_validation_time_seconds":
            perf_counter() - start_time
    }

    print(
        "\n===== OVERALL VALIDATION SUMMARY ====="
    )

    for key, value in overall_summary.items():

        if isinstance(value, float):

            value = round(value, 6)

        print(f"{key}: {value}")

    report = {

        "algorithm":
            "Genetic Algorithm",

        "model_type":
            "Simplified mathematical queue model",

        "random_seeds":
            RANDOM_SEEDS,

        "optimality_tolerance":
            TOLERANCE,

        "near_optimal_threshold_percentage":
            NEAR_OPTIMAL_THRESHOLD,

        "overall_summary":
            overall_summary,

        "scenario_results":
            results,

        "warning": (

            "Validation uses simulated traffic demand. "

            "Execution times depend on hardware and "

            "system load. Results are not measured "

            "SUMO or real-world traffic performance."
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
        "\n===== GA VALIDATION COMPLETED ====="
    )
