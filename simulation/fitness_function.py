
import json
from pathlib import Path

from signal_controller import (
    CYCLE_TIME,
    TOTAL_GREEN,
    MIN_GREEN,
    MAX_GREEN,
    validate_demand,
    validate_signal_plan,
    create_signal_phases,
    get_fixed_signal_plan,
    get_adaptive_signal_plan
)


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR / "data" / "fitness_function_test.json"
)


# Simplified traffic simulation configuration
SIMULATION_CYCLES = 10

SIMULATION_DURATION = (
    CYCLE_TIME * SIMULATION_CYCLES
)

# Vehicles discharged per second
# for each directional group during green
SERVICE_RATE = 1.0


# Fitness weights
WAITING_WEIGHT = 0.50

QUEUE_WEIGHT = 0.30

UNSERVED_WEIGHT = 0.20


# Evaluate a candidate signal timing
def evaluate_signal_timing(
    ns_demand,
    ew_demand,
    ns_green
):

    validate_demand(
        ns_demand,
        ew_demand
    )

    if not isinstance(ns_green, int):

        raise ValueError(
            "Green duration must be an integer."
        )

    ew_green = TOTAL_GREEN - ns_green

    validate_signal_plan(
        ns_green,
        ew_green
    )

    # Demand represents expected vehicle
    # arrivals per 90-second signal cycle.
    ns_arrival_rate = ns_demand / CYCLE_TIME

    ew_arrival_rate = ew_demand / CYCLE_TIME

    # Initial queues
    ns_queue = 0.0

    ew_queue = 0.0

    # Accumulated queue waiting cost
    ns_waiting = 0.0

    ew_waiting = 0.0

    # Maximum queues
    ns_max_queue = 0.0

    ew_max_queue = 0.0

    max_total_queue = 0.0

    # Vehicle throughput
    ns_served = 0.0

    ew_served = 0.0

    # Generate complete signal cycle
    phases = create_signal_phases(
        ns_green,
        ew_green
    )

    # Simulate ten signal cycles
    for cycle in range(SIMULATION_CYCLES):

        for phase in phases:

            duration = phase["duration"]

            for second in range(duration):

                # Vehicles arrive every second
                ns_queue += ns_arrival_rate

                ew_queue += ew_arrival_rate

                # North-South vehicle discharge
                if phase["north_south"] == "Green":

                    discharged = min(
                        ns_queue,
                        SERVICE_RATE
                    )

                    ns_queue -= discharged

                    ns_served += discharged

                # East-West vehicle discharge
                if phase["east_west"] == "Green":

                    discharged = min(
                        ew_queue,
                        SERVICE_RATE
                    )

                    ew_queue -= discharged

                    ew_served += discharged

                # Accumulate queue waiting cost
                ns_waiting += ns_queue

                ew_waiting += ew_queue

                # Record maximum queues
                ns_max_queue = max(
                    ns_max_queue,
                    ns_queue
                )

                ew_max_queue = max(
                    ew_max_queue,
                    ew_queue
                )

                max_total_queue = max(
                    max_total_queue,
                    ns_queue + ew_queue
                )

    # Total expected vehicle arrivals
    total_arrivals = (
        ns_demand + ew_demand
    ) * SIMULATION_CYCLES

    total_served = ns_served + ew_served

    remaining_queue = ns_queue + ew_queue

    total_waiting = ns_waiting + ew_waiting

    # Calculate estimated metrics
    if total_arrivals > 0:

        average_waiting = (
            total_waiting / total_arrivals
        )

        throughput_percentage = min(
            100.0,
            total_served / total_arrivals * 100
        )

        # Normalize fitness components
        normalized_waiting = (
            average_waiting / SIMULATION_DURATION
        )

        normalized_queue = (
            max_total_queue / total_arrivals
        )

        unserved_fraction = (
            remaining_queue / total_arrivals
        )

    else:

        average_waiting = 0.0

        throughput_percentage = None

        normalized_waiting = 0.0

        normalized_queue = 0.0

        unserved_fraction = 0.0

    # Weighted fitness cost
    cost = (

        WAITING_WEIGHT * normalized_waiting

        + QUEUE_WEIGHT * normalized_queue

        + UNSERVED_WEIGHT * unserved_fraction
    )

    # Convert cost into fitness score
    fitness = 1 / (1 + cost)

    # Return estimated traffic performance
    return {

        "chromosome": [
            ns_green,
            ew_green
        ],

        "north_south_green": ns_green,

        "east_west_green": ew_green,

        "north_south_demand": ns_demand,

        "east_west_demand": ew_demand,

        "simulation_cycles":
            SIMULATION_CYCLES,

        "simulation_duration":
            SIMULATION_DURATION,

        "total_vehicle_arrivals":
            round(total_arrivals, 2),

        "north_south_served":
            round(ns_served, 2),

        "east_west_served":
            round(ew_served, 2),

        "total_vehicles_served":
            round(total_served, 2),

        "north_south_remaining_queue":
            round(ns_queue, 2),

        "east_west_remaining_queue":
            round(ew_queue, 2),

        "total_remaining_queue":
            round(remaining_queue, 2),

        "north_south_max_queue":
            round(ns_max_queue, 2),

        "east_west_max_queue":
            round(ew_max_queue, 2),

        "maximum_total_queue":
            round(max_total_queue, 2),

        "total_waiting_vehicle_seconds":
            round(total_waiting, 2),

        "average_waiting_seconds":
            round(average_waiting, 2),

        "throughput_percentage":
            round(throughput_percentage, 2)
            if throughput_percentage is not None
            else None,

        "normalized_waiting":
            round(normalized_waiting, 8),

        "normalized_queue":
            round(normalized_queue, 8),

        "unserved_fraction":
            round(unserved_fraction, 8),

        "cost": cost,

        "fitness": fitness,

        "constraints_passed": True
    }


# Display evaluation results
def display_result(name, result):

    print("\nController:", name)

    print(
        "Chromosome:",
        result["chromosome"]
    )

    print(
        "Total Vehicle Arrivals:",
        result["total_vehicle_arrivals"]
    )

    print(
        "Vehicles Served:",
        result["total_vehicles_served"]
    )

    print(
        "Remaining Queue:",
        result["total_remaining_queue"]
    )

    print(
        "Maximum Total Queue:",
        result["maximum_total_queue"]
    )

    print(
        "Estimated Average Waiting:",
        result["average_waiting_seconds"],
        "seconds"
    )

    print(
        "Throughput:",
        result["throughput_percentage"]
    )

    print(
        "Fitness Cost:",
        round(result["cost"], 8)
    )

    print(
        "Fitness Score:",
        round(result["fitness"], 8)
    )


# Independent fitness function test
if __name__ == "__main__":

    print(
        "===== GENETIC ALGORITHM FITNESS FUNCTION ====="
    )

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

        print("\n" + "=" * 55)

        print("Scenario:", scenario["name"])

        ns_demand = scenario["ns_demand"]

        ew_demand = scenario["ew_demand"]

        print(
            "NS Arrivals Per Cycle:",
            ns_demand
        )

        print(
            "EW Arrivals Per Cycle:",
            ew_demand
        )

        # Fixed-time controller
        fixed_plan = get_fixed_signal_plan()

        fixed_result = evaluate_signal_timing(

            ns_demand,

            ew_demand,

            fixed_plan["north_south_green"]
        )

        # Demand-based adaptive controller
        adaptive_plan = get_adaptive_signal_plan(

            ns_demand,

            ew_demand
        )

        adaptive_result = evaluate_signal_timing(

            ns_demand,

            ew_demand,

            adaptive_plan["north_south_green"]
        )

        display_result(
            "Fixed-Time Controller",
            fixed_result
        )

        display_result(
            "Adaptive Controller",
            adaptive_result
        )

        # Evaluate sample chromosomes
        candidate_results = []

        print("\n===== CANDIDATE CHROMOSOMES =====")

        for ns_green in range(
            MIN_GREEN,
            MAX_GREEN + 1,
            5
        ):

            result = evaluate_signal_timing(

                ns_demand,

                ew_demand,

                ns_green
            )

            candidate_results.append(result)

            print(

                "Chromosome:",

                result["chromosome"],

                "| Cost:",

                round(result["cost"], 8),

                "| Fitness:",

                round(result["fitness"], 8)
            )

        # Exhaustive reference search
        # Used later to validate the GA
        all_candidates = [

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

        best_reference = min(

            all_candidates,

            key=lambda result: (
                result["cost"],
                abs(result["north_south_green"] - 40)
            )
        )

        display_result(

            "Best Exhaustive Reference",

            best_reference
        )

        # Check conservation of vehicle demand
        for result in all_candidates:

            arrivals = result[
                "total_vehicle_arrivals"
            ]

            accounted = (

                result["total_vehicles_served"]

                + result["total_remaining_queue"]
            )

            assert abs(
                arrivals - accounted
            ) <= 0.02

            assert 0 < result["fitness"] <= 1

        print("\nValidation Checks: PASSED")

        results.append({

            "scenario": scenario,

            "fixed_controller": fixed_result,

            "adaptive_controller": adaptive_result,

            "candidate_results": candidate_results,

            "best_exhaustive_reference":
                best_reference
        })

    report = {

        "model_type":
            "Simplified mathematical queue simulation",

        "simulation_cycles":
            SIMULATION_CYCLES,

        "simulation_duration":
            SIMULATION_DURATION,

        "service_rate":
            SERVICE_RATE,

        "fitness_weights": {

            "waiting_time": WAITING_WEIGHT,

            "maximum_queue": QUEUE_WEIGHT,

            "unserved_demand": UNSERVED_WEIGHT
        },

        "results": results,

        "warning": (
            "Estimated results from simulated "
            "directional demand. Not measured "
            "SUMO or real-world performance."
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
        "\n===== FITNESS FUNCTION TEST COMPLETED ====="
    )
