
import pandas as pd
import json

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR / "data" / "processed_traffic.csv"
)


# Load processed Bengaluru dataset
def load_traffic_data():

    df = pd.read_csv(DATA_PATH)

    df["date"] = pd.to_datetime(df["date"])

    df["high_traffic"] = (
        df["congestion_level"] >= 70
    ).astype(int)

    return df


# Classify historical congestion
def classify_congestion(value):

    if value < 40:
        return "Low"

    elif value < 70:
        return "Medium"

    return "High"


# Overall dataset summary
def get_overall_summary(df):

    return {

        "total_records": int(len(df)),

        "total_areas": int(
            df["area_name"].nunique()
        ),

        "total_roads": int(
            df[
                [
                    "area_name",
                    "road_intersection_name"
                ]
            ].drop_duplicates().shape[0]
        ),

        "start_date": str(
            df["date"].min().date()
        ),

        "end_date": str(
            df["date"].max().date()
        ),

        "average_congestion": round(
            float(df["congestion_level"].mean()),
            2
        ),

        "average_speed": round(
            float(df["average_speed"].mean()),
            2
        ),

        "high_traffic_percentage": round(
            float(df["high_traffic"].mean() * 100),
            2
        ),

        "source": "Historical Bengaluru dataset"
    }


# Area-wise traffic analytics
def get_area_analytics(df):

    result = df.groupby("area_name").agg(

        average_congestion=(
            "congestion_level", "mean"
        ),

        average_speed=(
            "average_speed", "mean"
        ),

        average_traffic_volume=(
            "traffic_volume", "mean"
        ),

        high_traffic_percentage=(
            "high_traffic", "mean"
        ),

        total_records=(
            "congestion_level", "count"
        )

    ).reset_index()

    result["high_traffic_percentage"] *= 100

    result["traffic_category"] = result[
        "average_congestion"
    ].apply(classify_congestion)

    result = result.sort_values(

        "average_congestion",

        ascending=False
    )

    return result.round(2).to_dict("records")


# Road-wise traffic analytics
def get_road_analytics(df):

    result = df.groupby(

        [
            "area_name",
            "road_intersection_name"
        ]

    ).agg(

        average_congestion=(
            "congestion_level", "mean"
        ),

        maximum_congestion=(
            "congestion_level", "max"
        ),

        average_speed=(
            "average_speed", "mean"
        ),

        average_traffic_volume=(
            "traffic_volume", "mean"
        ),

        average_capacity_utilization=(
            "road_capacity_utilization", "mean"
        ),

        average_travel_time_index=(
            "travel_time_index", "mean"
        ),

        high_traffic_percentage=(
            "high_traffic", "mean"
        ),

        total_records=(
            "congestion_level", "count"
        )

    ).reset_index()

    result["high_traffic_percentage"] *= 100

    result["traffic_category"] = result[
        "average_congestion"
    ].apply(classify_congestion)

    result["is_hotspot"] = (
        result["average_congestion"] >= 70
    )

    result = result.sort_values(

        [
            "average_congestion",
            "high_traffic_percentage"
        ],

        ascending=False
    ).reset_index(drop=True)

    result["rank"] = result.index + 1

    return result.round(2).to_dict("records")


# Detect historical congestion hotspots
def get_hotspots(df):

    roads = get_road_analytics(df)

    hotspots = [

        road

        for road in roads

        if road["is_hotspot"]
    ]

    return hotspots


# Day-wise traffic analysis
def get_day_analytics(df):

    result = df.groupby(

        "day_of_week"

    ).agg(

        average_congestion=(
            "congestion_level", "mean"
        ),

        average_speed=(
            "average_speed", "mean"
        ),

        average_traffic_volume=(
            "traffic_volume", "mean"
        ),

        total_records=(
            "congestion_level", "count"
        )

    ).reset_index()

    day_names = {

        0: "Monday",

        1: "Tuesday",

        2: "Wednesday",

        3: "Thursday",

        4: "Friday",

        5: "Saturday",

        6: "Sunday"
    }

    result["day_name"] = result[
        "day_of_week"
    ].map(day_names)

    result = result.sort_values("day_of_week")

    return result.round(2).to_dict("records")


# Monthly historical traffic trends
def get_monthly_analytics(df):

    monthly_data = df.copy()

    monthly_data["year_month"] = monthly_data[
        "date"
    ].dt.strftime("%Y-%m")

    result = monthly_data.groupby(

        "year_month"

    ).agg(

        average_congestion=(
            "congestion_level", "mean"
        ),

        average_speed=(
            "average_speed", "mean"
        ),

        average_traffic_volume=(
            "traffic_volume", "mean"
        ),

        total_records=(
            "congestion_level", "count"
        )

    ).reset_index()

    result = result.sort_values("year_month")

    return result.round(2).to_dict("records")


# Generate complete analytics report
def get_traffic_analytics():

    df = load_traffic_data()

    return {

        "summary": get_overall_summary(df),

        "area_analytics": get_area_analytics(df),

        "road_analytics": get_road_analytics(df),

        "hotspots": get_hotspots(df),

        "day_analytics": get_day_analytics(df),

        "monthly_analytics": get_monthly_analytics(df),

        "data_type": "Historical traffic analytics",

        "warning": (

            "Historical dataset statistics do not "

            "represent current live traffic conditions."
        )
    }


# Independent terminal test
if __name__ == "__main__":

    print(
        "===== BENGALURU TRAFFIC ANALYTICS ====="
    )

    report = get_traffic_analytics()

    summary = report["summary"]

    print("\n===== DATASET SUMMARY =====")

    for key, value in summary.items():

        print(f"{key}: {value}")


    print("\n===== AREA-WISE CONGESTION =====")

    for area in report["area_analytics"]:

        print(

            area["area_name"],

            "| Congestion:",

            area["average_congestion"],

            "| Category:",

            area["traffic_category"]
        )


    print("\n===== ROAD-WISE CONGESTION =====")

    for road in report["road_analytics"]:

        print(

            f'{road["rank"]}.',

            road["road_intersection_name"],

            "| Area:",

            road["area_name"],

            "| Congestion:",

            road["average_congestion"],

            "| Category:",

            road["traffic_category"]
        )


    print("\n===== HISTORICAL TRAFFIC HOTSPOTS =====")

    print(

        "Total Hotspots:",

        len(report["hotspots"])
    )

    for hotspot in report["hotspots"]:

        print(

            "\nRoad:",

            hotspot["road_intersection_name"]
        )

        print(

            "Area:",

            hotspot["area_name"]
        )

        print(

            "Average Congestion:",

            hotspot["average_congestion"]
        )

        print(

            "High Traffic Frequency:",

            hotspot["high_traffic_percentage"],

            "%"
        )

        print(

            "Average Traffic Volume:",

            hotspot["average_traffic_volume"]
        )

        print(

            "Total Records:",

            hotspot["total_records"]
        )


    print("\n===== DAY-WISE CONGESTION =====")

    for day in report["day_analytics"]:

        print(

            day["day_name"],

            ":",

            day["average_congestion"]
        )


    print("\n===== MONTHLY CONGESTION =====")

    for month in report["monthly_analytics"]:

        print(

            month["year_month"],

            ":",

            month["average_congestion"]
        )


    # Save analytics report for later integration
    output_path = (

        BASE_DIR / "data" / "traffic_analytics.json"
    )

    with open(

        output_path,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            report,

            file,

            indent=4,

            allow_nan=False
        )

    print("\nAnalytics report saved to:")

    print(output_path)

    print("\nNote:", report["warning"])

    print(
        "\n===== TRAFFIC ANALYTICS COMPLETED ====="
    )
