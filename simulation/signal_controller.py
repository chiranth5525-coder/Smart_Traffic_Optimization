
import math
import json

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR / "data" / "signal_controller_test.json"
)


# Signal timing configuration
CYCLE_TIME = 90

MIN_GREEN = 15

MAX_GREEN = 65

YELLOW_TIME = 3

ALL_RED_TIME = 2

TOTAL_GREEN = (
    CYCLE_TIME
    - 2 * YELLOW_TIME
    - 2 * ALL_RED_TIME
)


# Validate directional vehicle demand
def validate_demand(ns_demand, ew_demand):

    for demand in [ns_demand, ew_demand]:

        if not math.isfinite(demand):

            raise ValueError(
                "Demand must be finite."
            )

        if demand < 0:

            raise ValueError(
                "Vehicle demand cannot be negative."
            )


# Generate the six signal phases
def create_signal_phases(ns_green, ew_green):

    return [

        {
            "phase": 1,
            "north_south": "Green",
            "east_west": "Red",
            "duration": ns_green
        },

        {
            "phase": 2,
            "north_south": "Yellow",
            "east_west": "Red",
            "duration": YELLOW_TIME
        },

        {
            "phase": 3,
            "north_south": "Red",
            "east_west": "Red",
            "duration": ALL_RED_TIME
        },

        {
            "phase": 4,
            "north_south": "Red",
            "east_west": "Green",
            "duration": ew_green
        },

        {
            "phase": 5,
            "north_south": "Red",
            "east_west": "Yellow",
            "duration": YELLOW_TIME
        },

        {
            "phase": 6,
            "north_south": "Red",
            "east_west": "Red",
            "duration": ALL_RED_TIME
        }
    ]


# Validate signal timing constraints
def validate_signal_plan(ns_green, ew_green):

    if not MIN_GREEN <= ns_green <= MAX_GREEN:

        raise ValueError(
            "Invalid North-South green duration."
        )

    if not MIN_GREEN <= ew_green <= MAX_GREEN:

        raise ValueError(
            "Invalid East-West green duration."
        )

    if ns_green + ew_green != TOTAL_GREEN:

        raise ValueError(
            "Invalid total green duration."
        )

    phases = create_signal_phases(
        ns_green,
        ew_green
    )

    total_duration = sum(

        phase["duration"]

        for phase in phases
    )

    if total_duration != CYCLE_TIME:

        raise ValueError(
            "Invalid total cycle duration."
        )

    for phase in phases:

        if (
            phase["north_south"] == "Green"
            and
            phase["east_west"] == "Green"
        ):

            raise ValueError(
                "Conflicting green signals."
            )

    return True


# Create a complete signal plan
def build_signal_plan(
    controller,
    ns_green,
    ew_green
):

    validate_signal_plan(
        ns_green,
        ew_green
    )

    return {

        "controller": controller,

        "cycle_time": CYCLE_TIME,

        "north_south_green": ns_green,

        "east_west_green": ew_green,

        "yellow_time": YELLOW_TIME,

        "all_red_time": ALL_RED_TIME,

        "north_south_green_percentage":
            round(
                ns_green / CYCLE_TIME * 100,
                2
            ),

        "east_west_green_percentage":
            round(
                ew_green / CYCLE_TIME * 100,
                2
            ),

        "constraints_passed": True,

        "phases": create_signal_phases(
            ns_green,
            ew_green
        )
    }


# Fixed-time traffic signal controller
def get_fixed_signal_plan():

    ns_green = TOTAL_GREEN // 2

    ew_green = TOTAL_GREEN - ns_green

    return build_signal_plan(

        "Fixed-Time Controller",

        ns_green,

        ew_green
    )


# Demand-based adaptive controller
def get_adaptive_signal_plan(
    ns_demand,
    ew_demand
):

    validate_demand(
        ns_demand,
        ew_demand
    )

    # Add a small smoothing value
    # to avoid division by zero
    ns_weight = ns_demand + 1

    ew_weight = ew_demand + 1

    total_weight = ns_weight + ew_weight

    ns_green = round(

        TOTAL_GREEN

        * ns_weight

        / total_weight
    )

    # Apply minimum and maximum constraints
    ns_green = max(

        MIN_GREEN,

        min(MAX_GREEN, ns_green)
    )

    ew_green = TOTAL_GREEN - ns_green

    plan = build_signal_plan(

        "Adaptive Controller",

        ns_green,

        ew_green
    )

    plan["north_south_demand"] = ns_demand

    plan["east_west_demand"] = ew_demand

    return plan


# Display signal plan
def display_signal_plan(plan):

    print("\nController:", plan["controller"])

    print(
        "North-South Green:",
        plan["north_south_green"],
        "seconds"
    )

    print(
        "East-West Green:",
        plan["east_west_green"],
        "seconds"
    )

    print(
        "Yellow Duration:",
        plan["yellow_time"],
        "seconds"
    )

    print(
        "All-Red Duration:",
        plan["all_red_time"],
        "seconds"
    )

    print(
        "Total Cycle:",
        plan["cycle_time"],
        "seconds"
    )

    print(
        "Constraints Passed:",
        plan["constraints_passed"]
    )


# Independent controller test
if __name__ == "__main__":

    print(
        "===== SMART TRAFFIC SIGNAL CONTROLLER ====="
    )

    # Simulated directional demand scenarios
    scenarios = [

        {
            "name": "Balanced Traffic",
            "ns_demand": 50,
            "ew_demand": 50
        },

        {
            "name": "Heavy North-South Traffic",
            "ns_demand": 100,
            "ew_demand": 30
        },

        {
            "name": "Heavy East-West Traffic",
            "ns_demand": 30,
            "ew_demand": 100
        },

        {
            "name": "Extreme North-South Demand",
            "ns_demand": 150,
            "ew_demand": 5
        },

        {
            "name": "No Traffic",
            "ns_demand": 0,
            "ew_demand": 0
        }
    ]

    results = []

    for scenario in scenarios:

        print("\n" + "=" * 50)

        print("Scenario:", scenario["name"])

        print(
            "North-South Demand:",
            scenario["ns_demand"]
        )

        print(
            "East-West Demand:",
            scenario["ew_demand"]
        )

        fixed_plan = get_fixed_signal_plan()

        adaptive_plan = get_adaptive_signal_plan(

            scenario["ns_demand"],

            scenario["ew_demand"]
        )

        display_signal_plan(fixed_plan)

        display_signal_plan(adaptive_plan)

        print("\nAdaptive Signal Phases:")

        for phase in adaptive_plan["phases"]:

            print(

                f'Phase {phase["phase"]}: '

                f'NS={phase["north_south"]}, '

                f'EW={phase["east_west"]}, '

                f'Duration={phase["duration"]} sec'
            )

        results.append({

            "scenario": scenario,

            "fixed_plan": fixed_plan,

            "adaptive_plan": adaptive_plan
        })

    report = {

        "data_type":
            "Simulated directional traffic demand",

        "cycle_time": CYCLE_TIME,

        "minimum_green": MIN_GREEN,

        "maximum_green": MAX_GREEN,

        "results": results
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
        "\n===== SIGNAL CONTROLLER TEST COMPLETED ====="
    )
