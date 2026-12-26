
import json
import csv

from pathlib import Path
from statistics import mean

from signal_controller import (
    MIN_GREEN,
    MAX_GREEN,
    TOTAL_GREEN
)

from fitness_function import (
    evaluate_signal_timing
)

from genetic_algorithm import (
    optimize_signal_timing
)

from validate_genetic_algorithm import (
    SCENARIOS,
    find_reference_optimum
)


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

JSON_FILE = DATA_DIR / "controller_comparison.json"

CSV_FILE = DATA_DIR / "controller_comparison.csv"


# Calculate percentage improvement
def calculate_improvement(
    baseline,
    optimized,
    higher_is_better=False
):

    if baseline is None or optimized is None:
        return None

    if baseline == 0:

        if optimized == 0:
            return 0.0

        return None

    if higher_is_better:

        improvement = (
            (optimized - baseline)
            / baseline
        ) * 100

    else:

        improvement = (
            (baseline - optimized)
            / baseline
        ) * 100

    return round(improvement, 4)


# Fixed-time signal controller
def get_fixed_timing():

    ns_green = TOTAL_GREEN // 2

    ew_green = TOTAL_GREEN - ns_green

    return ns_green, ew_green


# Demand-based adaptive controller
def get_adaptive_timing(
    ns_demand,
    ew_demand
):

    total_demand = ns_demand + ew_demand

    if total_demand == 0:

        return get_fixed_timing()

    ns_green = round(

        TOTAL_GREEN
        * ns_demand
        / total_demand
    )

    ns_green = max(

        MIN_GREEN,

        min(MAX_GREEN, ns_green)
    )

    ew_green = TOTAL_GREEN - ns_green

    return ns_green, ew_green


# Validate signal timing constraints
def validate_timing(
    ns_green,
    ew_green
):

    assert MIN_GREEN <= ns_green <= MAX_GREEN

    assert MIN_GREEN <= ew_green <= MAX_GREEN

    assert ns_green + ew_green == TOTAL_GREEN

    return True


# Evaluate a controller
def evaluate_controller(
    controller_name,
    ns_demand,
    ew_demand,
    ns_green,
    ew_green
):

    validate_timing(
        ns_green,
        ew_green
    )

    performance = evaluate_signal_timing(

        ns_demand,

        ew_demand,

        ns_green
    )

    return {

        "controller": controller_name,

        "north_south_green": ns_green,

        "east_west_green": ew_green,

        "average_waiting_seconds":
            performance["average_waiting_seconds"],

        "vehicles_arrived":
            performance["total_vehicle_arrivals"],

        "vehicles_served":
            performance["total_vehicles_served"],

        "remaining_queue":
            performance["total_remaining_queue"],

        "throughput_percentage":
            performance["throughput_percentage"],

        "fitness_cost":
            performance["cost"],

        "fitness_score":
            performance["fitness"],

        "constraints_passed": True,

        "detailed_performance": performance
    }


# Compare optimized controller against baseline
def compare_performance(
    baseline,
    optimized
):

    return {

        "waiting_time_reduction_percentage":

            calculate_improvement(

                baseline["average_waiting_seconds"],

                optimized["average_waiting_seconds"]
            ),

        "queue_reduction_percentage":

            calculate_improvement(

                baseline["remaining_queue"],

                optimized["remaining_queue"]
            ),

        "vehicles_served_improvement_percentage":

            calculate_improvement(

                baseline["vehicles_served"],

                optimized["vehicles_served"],

                higher_is_better=True
            ),

        "throughput_improvement_percentage":

            calculate_improvement(

                baseline["throughput_percentage"],

                optimized["throughput_percentage"],

                higher_is_better=True
            ),

        "fitness_cost_reduction_percentage":

            calculate_improvement(

                baseline["fitness_cost"],

                optimized["fitness_cost"]
            )
    }


# Compare all three controllers
def compare_scenario(
    name,
    ns_demand,
    ew_demand
):

    # Fixed-time controller
    fixed_ns, fixed_ew = get_fixed_timing()

    fixed = evaluate_controller(

        "Fixed-Time",

        ns_demand,

        ew_demand,

        fixed_ns,

        fixed_ew
    )

    # Adaptive controller
    adaptive_ns, adaptive_ew = (
        get_adaptive_timing(
            ns_demand,
            ew_demand
        )
    )

    adaptive = evaluate_controller(

        "Adaptive",

        ns_demand,

        ew_demand,

        adaptive_ns,

        adaptive_ew
    )

    # Genetic Algorithm controller
    ga_result = optimize_signal_timing(

        ns_demand,

        ew_demand,

        seed=42
    )

    ga_ns, ga_ew = ga_result["best_chromosome"]

    ga = evaluate_controller(

        "Genetic Algorithm",

        ns_demand,

        ew_demand,

        ga_ns,

        ga_ew
    )

    # Exhaustive reference optimum
    reference = find_reference_optimum(

        ns_demand,

        ew_demand
    )

    reference_matched = abs(

        ga["fitness_cost"]

        - reference["best_cost"]

    ) <= 1e-10

    controllers = [
        fixed,
        adaptive,
        ga
    ]

    minimum_cost = min(

        controller["fitness_cost"]

        for controller in controllers
    )

    # Include ties instead of declaring
    # GA the winner automatically
    best_controllers = [

        controller["controller"]

        for controller in controllers

        if abs(

            controller["fitness_cost"]

            - minimum_cost

        ) <= 1e-10
    ]

    return {

        "scenario": name,

        "north_south_demand": ns_demand,

        "east_west_demand": ew_demand,

        "controllers": controllers,

        "adaptive_vs_fixed":

            compare_performance(
                fixed,
                adaptive
            ),

        "ga_vs_fixed":

            compare_performance(
                fixed,
                ga
            ),

        "ga_vs_adaptive":

            compare_performance(
                adaptive,
                ga
            ),

        "best_controllers": best_controllers,

        "reference_optimum_matched":
            reference_matched,

        "ga_convergence_generation":
            ga_result["convergence_generation"],

        "ga_unique_fitness_evaluations":
            ga_result["unique_fitness_evaluations"]
    }


# Calculate average of available values
def safe_mean(values):

    valid_values = [

        value

        for value in values

        if value is not None
    ]

    if not valid_values:
        return None

    return round(mean(valid_values), 4)


# Generate overall controller summary
def generate_overall_summary(results):

    summary = {}

    controller_names = [

        "Fixed-Time",

        "Adaptive",

        "Genetic Algorithm"
    ]

    for controller_name in controller_names:

        records = [

            controller

            for result in results

            for controller in result["controllers"]

            if controller["controller"] == controller_name
        ]

        # Exclude zero-demand scenario
        # from waiting time and throughput averages
        active_records = [

            record

            for record in records

            if record["vehicles_arrived"] > 0
        ]

        total_arrivals = sum(

            record["vehicles_arrived"]

            for record in records
        )

        total_served = sum(

            record["vehicles_served"]

            for record in records
        )

        total_queue = sum(

            record["remaining_queue"]

            for record in records
        )

        overall_throughput = (

            total_served / total_arrivals * 100

            if total_arrivals > 0

            else None
        )

        summary[controller_name] = {

            "scenarios_tested":
                len(records),

            "active_traffic_scenarios":
                len(active_records),

            "average_waiting_seconds":

                safe_mean([

                    record["average_waiting_seconds"]

                    for record in active_records
                ]),

            "average_remaining_queue":

                safe_mean([

                    record["remaining_queue"]

                    for record in active_records
                ]),

            "total_vehicles_arrived":
                round(total_arrivals, 2),

            "total_vehicles_served":
                round(total_served, 2),

            "total_remaining_queue":
                round(total_queue, 2),

            "overall_throughput_percentage":

                round(overall_throughput, 4)

                if overall_throughput is not None

                else None,

            "average_fitness_cost":

                safe_mean([

                    record["fitness_cost"]

                    for record in active_records
                ]),

            "average_fitness_score":

                safe_mean([

                    record["fitness_score"]

                    for record in active_records
                ]),

            "constraint_violations":

                sum(

                    not record["constraints_passed"]

                    for record in records
                )
        }

    fixed = summary["Fixed-Time"]

    adaptive = summary["Adaptive"]

    ga = summary["Genetic Algorithm"]

    overall_improvements = {

        "ga_waiting_time_reduction_vs_fixed":

            calculate_improvement(

                fixed["average_waiting_seconds"],

                ga["average_waiting_seconds"]
            ),

        "ga_waiting_time_reduction_vs_adaptive":

            calculate_improvement(

                adaptive["average_waiting_seconds"],

                ga["average_waiting_seconds"]
            ),

        "ga_queue_reduction_vs_fixed":

            calculate_improvement(

                fixed["total_remaining_queue"],

                ga["total_remaining_queue"]
            ),

        "ga_vehicles_served_improvement_vs_fixed":

            calculate_improvement(

                fixed["total_vehicles_served"],

                ga["total_vehicles_served"],

                higher_is_better=True
            ),

        "ga_throughput_improvement_vs_fixed":

            calculate_improvement(

                fixed["overall_throughput_percentage"],

                ga["overall_throughput_percentage"],

                higher_is_better=True
            ),

        "ga_fitness_cost_reduction_vs_fixed":

            calculate_improvement(

                fixed["average_fitness_cost"],

                ga["average_fitness_cost"]
            )
    }

    return {

        "controller_summary": summary,

        "overall_improvements":
            overall_improvements,

        "ga_reference_matches":

            sum(

                result["reference_optimum_matched"]

                for result in results
            ),

        "ga_best_or_tied_scenarios":

            sum(

                "Genetic Algorithm"
                in result["best_controllers"]

                for result in results
            ),

        "ga_unique_best_scenarios":

            sum(

                result["best_controllers"]
                == ["Genetic Algorithm"]

                for result in results
            ),

        "total_scenarios":
            len(results)
    }


# Export comparison results to CSV
def export_csv(results):

    fields = [

        "scenario",

        "north_south_demand",

        "east_west_demand",

        "controller",

        "north_south_green",

        "east_west_green",

        "average_waiting_seconds",

        "vehicles_arrived",

        "vehicles_served",

        "remaining_queue",

        "throughput_percentage",

        "fitness_cost",

        "fitness_score",

        "constraints_passed"
    ]

    with open(

        CSV_FILE,

        "w",

        newline="",

        encoding="utf-8"

    ) as file:

        writer = csv.DictWriter(

            file,

            fieldnames=fields,

            extrasaction="ignore"
        )

        writer.writeheader()

        for result in results:

            for controller in result["controllers"]:

                row = {

                    "scenario":
                        result["scenario"],

                    "north_south_demand":
                        result["north_south_demand"],

                    "east_west_demand":
                        result["east_west_demand"],

                    **controller
                }

                writer.writerow(row)


# Display individual scenario results
def display_scenario(result):

    print("\n" + "=" * 65)

    print("Scenario:", result["scenario"])

    print(
        "NS Demand:",
        result["north_south_demand"]
    )

    print(
        "EW Demand:",
        result["east_west_demand"]
    )

    for controller in result["controllers"]:

        print("\nController:", controller["controller"])

        print(

            "Green Timing:",

            [

                controller["north_south_green"],

                controller["east_west_green"]
            ]
        )

        print(

            "Average Waiting:",

            controller["average_waiting_seconds"],

            "seconds"
        )

        print(

            "Vehicles Served:",

            controller["vehicles_served"]
        )

        print(

            "Remaining Queue:",

            controller["remaining_queue"]
        )

        print(

            "Throughput:",

            controller["throughput_percentage"]
        )

        print(

            "Fitness Cost:",

            round(controller["fitness_cost"], 8)
        )

    print("\nGA Improvement Over Fixed-Time:")

    for key, value in result["ga_vs_fixed"].items():

        print(f"{key}: {value}")

    print(

        "\nBest Controllers:",

        ", ".join(result["best_controllers"])
    )

    print(

        "Reference Optimum Matched:",

        result["reference_optimum_matched"]
    )


# Main comparison program
if __name__ == "__main__":

    print(

        "===== TRAFFIC SIGNAL CONTROLLER COMPARISON ====="
    )

    print("Total Scenarios:", len(SCENARIOS))

    print("Controllers: 3")

    results = []

    for name, ns_demand, ew_demand in SCENARIOS:

        result = compare_scenario(

            name,

            ns_demand,

            ew_demand
        )

        results.append(result)

        display_scenario(result)

    overall = generate_overall_summary(results)

    print("\n===== OVERALL CONTROLLER SUMMARY =====")

    for name, metrics in overall["controller_summary"].items():

        print("\nController:", name)

        for key, value in metrics.items():

            print(f"{key}: {value}")

    print("\n===== OVERALL GA IMPROVEMENTS =====")

    for key, value in overall["overall_improvements"].items():

        print(f"{key}: {value}")

    print(

        "\nGA Reference Matches:",

        overall["ga_reference_matches"],

        "/",

        overall["total_scenarios"]
    )

    print(

        "GA Best or Tied Scenarios:",

        overall["ga_best_or_tied_scenarios"]
    )

    print(

        "GA Unique Best Scenarios:",

        overall["ga_unique_best_scenarios"]
    )

    report = {

        "project":

            "Machine Learning-Based Traffic Flow "
            "Optimization in Smart Cities",

        "evaluation_type":

            "Mathematical queue model comparison",

        "random_seed": 42,

        "overall_summary": overall,

        "scenario_results": results,

        "warning": (

            "Results use synthetic traffic demand "

            "and a simplified mathematical queue model. "

            "They are not measured SUMO or real-world "

            "traffic performance."
        )
    }

    with open(

        JSON_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            report,

            file,

            indent=4,

            allow_nan=False
        )

    export_csv(results)

    print("\nJSON Report:")

    print(JSON_FILE)

    print("\nCSV Report:")

    print(CSV_FILE)

    print(

        "\n===== CONTROLLER COMPARISON COMPLETED ====="
    )
