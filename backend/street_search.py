
import os
import re
import requests

from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import quote
from difflib import SequenceMatcher


load_dotenv(
    Path(__file__).parent / ".env"
)

API_KEY = os.getenv("TOMTOM_API_KEY")


# Common spelling corrections
SPELLING_CORRECTIONS = {

    "whitefeild": "whitefield",

    "silk bord": "silk board",

    "silk borad": "silk board",

    "banglore": "bengaluru",

    "bangalore": "bengaluru",

    "marathalli": "marathahalli",

    "bellary": "ballari",

    "fly over": "flyover"
}


ROAD_KEYWORDS = {

    "road",

    "junction",

    "circle",

    "flyover",

    "bridge",

    "street",

    "highway",

    "cross",

    "main",

    "ring"
}


BUSINESS_KEYWORDS = {

    "hotel",

    "oyo",

    "rooms",

    "restaurant",

    "mobile",

    "store",

    "shop",

    "cafe",

    "bar",

    "lodge",

    "residency"
}


# Normalize location names
def normalize(text):

    text = " ".join(

        re.findall(
            r"[a-z0-9]+",
            str(text).lower()
        )
    )

    for wrong, correct in (
        SPELLING_CORRECTIONS.items()
    ):

        text = re.sub(

            r"\b" + re.escape(wrong) + r"\b",

            correct,

            text
        )

    return text


# Remove generic road words for name comparison
def core_name(text):

    words = normalize(text).split()

    return " ".join(

        word

        for word in words

        if word not in ROAD_KEYWORDS
    )


# Get display name
def get_result_name(result):

    address = result.get("address", {})

    poi = result.get("poi", {})

    return (

        poi.get("name")

        or address.get("streetName")

        or address.get("freeformAddress")

        or "Unknown location"
    )


# Check whether address belongs to Bengaluru
def is_bengaluru(result):

    address = result.get("address", {})

    state = normalize(

        address.get("countrySubdivision", "")
    )

    full_address = normalize(

        address.get("freeformAddress", "")
    )

    city = normalize(

        address.get("municipality", "")
    )

    municipality_subdivision = normalize(

        address.get("municipalitySubdivision", "")
    )

    if "tamil nadu" in state:

        return False

    if state and "karnataka" not in state:

        return False

    combined = " ".join([

        full_address,

        city,

        municipality_subdivision
    ])

    return "bengaluru" in combined.split()


# Calculate name similarity
def relevance_score(query, result):

    query = normalize(query)

    name = normalize(
        get_result_name(result)
    )

    if not name:

        return 0.0

    query_core = core_name(query)

    name_core = core_name(name)

    score = SequenceMatcher(

        None,

        query,

        name
    ).ratio()

    # Exact name match
    if query == name:

        score = 1.0

    # Full query contained in result name
    elif query in name:

        score = max(score, 0.95)

    # Match main location name
    elif query_core and query_core == name_core:

        score = max(score, 0.92)

    elif query_core and name_core:

        core_similarity = SequenceMatcher(

            None,

            query_core,

            name_core
        ).ratio()

        score = max(

            score,

            core_similarity * 0.85
        )

    query_words = set(query.split())

    name_words = set(name.split())

    road_search = bool(

        query_words & ROAD_KEYWORDS
    )

    # Prefer road-related results
    if road_search:

        if name_words & ROAD_KEYWORDS:

            score += 0.05

        if name_words & BUSINESS_KEYWORDS:

            score -= 0.50

        if result.get("type") in [

            "Street",

            "Cross Street"
        ]:

            score += 0.03

    return max(0.0, score)


# Search Bengaluru locations
def search_street(street_name):

    if not API_KEY:

        print("API key not found.")

        return []

    query = normalize(street_name)

    if not query:

        return []

    url = (

        "https://api.tomtom.com/search/2/"

        f"search/{quote(query, safe='')}.json"
    )

    params = {

        "key": API_KEY,

        "countrySet": "IN",

        "lat": 12.9716,

        "lon": 77.5946,

        "radius": 35000,

        "limit": 50,

        "language": "en-US"
    }

    try:

        response = requests.get(

            url,

            params=params,

            timeout=30
        )

        if response.status_code != 200:

            print(

                "Search API Error:",

                response.status_code
            )

            return []

        results = response.json().get(

            "results", []
        )

        filtered = []

        road_search = bool(

            set(query.split()) & ROAD_KEYWORDS
        )

        for result in results:

            if not is_bengaluru(result):

                continue

            name = normalize(

                get_result_name(result)
            )

            if road_search:

                if (

                    set(name.split())

                    & BUSINESS_KEYWORDS
                ):

                    continue

            score = relevance_score(

                query,

                result
            )

            if score >= 0.55:

                filtered.append(result)

        # Sort by relevance
        ranked = sorted(

            filtered,

            key=lambda result: relevance_score(

                query,

                result
            ),

            reverse=True
        )

        # Remove duplicate location results
        unique_results = []

        seen = set()

        for result in ranked:

            position = result.get(

                "position", {}
            )

            latitude = position.get("lat")

            longitude = position.get("lon")

            if latitude is None or longitude is None:

                continue

            identity = (

                normalize(
                    get_result_name(result)
                ),

                round(latitude, 4),

                round(longitude, 4)
            )

            if identity not in seen:

                seen.add(identity)

                unique_results.append(result)

        return unique_results[:10]

    except requests.exceptions.RequestException:

        print("Search connection failed.")

        return []

    except (ValueError, TypeError):

        print("Invalid search API response.")

        return []


# Independent test
if __name__ == "__main__":

    print(
        "===== IMPROVED BENGALURU SEARCH ====="
    )

    query = input(

        "\nEnter road or location name: "

    ).strip()

    results = search_street(query)

    if not results:

        print("No matching Bengaluru locations.")

    else:

        for i, result in enumerate(

            results, start=1
        ):

            print(

                f"\n{i}. {get_result_name(result)}"
            )

            print(

                "Address:",

                result.get("address", {}).get(
                    "freeformAddress", ""
                )
            )

            print(

                "Type:",

                result.get("type")
            )

            print(

                "Latitude:",

                result["position"]["lat"]
            )

            print(

                "Longitude:",

                result["position"]["lon"]
            )

        print(

            "\n===== SEARCH COMPLETED ====="
        )
