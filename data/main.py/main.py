import csv
import math
import os
from datetime import datetime, timedelta


# Find CSV files
def find_file(filename):

    folder = os.path.dirname(os.path.abspath(__file__))
    parent_folder = os.path.dirname(folder)

    if filename == "attraction":
        filename = "attractions"

    file_name = filename + ".csv"

    path1 = os.path.join(folder, file_name)
    path2 = os.path.join(parent_folder, file_name)

    if os.path.exists(path1):
        return path1
    elif os.path.exists(path2):
        return path2
    else:
        raise FileNotFoundError(filename + " file not found!")


# Load destination details from CSV
def load_destinations():

    file = find_file("destination")

    with open(file, "r", newline="", encoding="utf-8-sig") as f:

        reader = csv.DictReader(f)

        required = [
            "destination", "state", "hotelpernight",
            "foodperday", "transportperday"
        ]

        if not reader.fieldnames or not all(
            column in reader.fieldnames for column in required
        ):
            raise ValueError("Invalid columns in destination CSV!")

        destinations = {}

        for row in reader:

            name = row["destination"].strip()

            destinations[name] = {
                "state": row["state"].strip(),
                "hotel": float(row["hotelpernight"]),
                "food": float(row["foodperday"]),
                "transport": float(row["transportperday"])
            }

    return destinations


# Load attraction details from CSV
def load_attractions():

    file = find_file("attraction")

    with open(file, "r", newline="", encoding="utf-8-sig") as f:

        reader = csv.DictReader(f)

        required = [
            "destination", "name", "category",
            "cost", "hours", "rating"
        ]

        if not reader.fieldnames or not all(
            column in reader.fieldnames for column in required
        ):
            raise ValueError("Invalid columns in attraction CSV!")

        attractions = {}

        for row in reader:

            destination = row["destination"].strip()

            attraction = {
                "name": row["name"].strip(),
                "category": row["category"].strip(),
                "cost": float(row["cost"]),
                "hours": float(row["hours"]),
                "rating": float(row["rating"])
            }

            if attraction["cost"] < 0 or attraction["hours"] <= 0:
                raise ValueError("Invalid attraction cost or hours!")

            attractions.setdefault(destination, []).append(attraction)

    return attractions


# Get a positive whole number from the user
def get_positive_integer(message):

    while True:
        try:
            value = int(input(message))

            if value > 0:
                return value

            print("Enter a number greater than 0.")

        except ValueError:
            print("Please enter a whole number.")


# Get the total budget
def get_budget():

    while True:
        try:
            value = float(input("Enter your total budget (Rs.): "))

            if value > 0:
                return value

            print("Budget must be greater than 0.")

        except ValueError:
            print("Please enter a valid amount.")


# Generate the travel itinerary
def generate_itinerary(attractions, trip_days):

    daily_limit = 8
    current_day = 1
    used_hours = 0

    itinerary = []
    unscheduled = []

    # Sort attractions according to their ratings
    sorted_attractions = sorted(
        attractions,
        key=lambda x: x["rating"],
        reverse=True
    )

    for place in sorted_attractions:

        if used_hours + place["hours"] > daily_limit:
            current_day += 1
            used_hours = 0

        if current_day > trip_days:
            unscheduled.append(place)
            continue

        start_time = datetime.strptime("09:00", "%H:%M") + timedelta(
            hours=used_hours
        )

        end_time = start_time + timedelta(hours=place["hours"])

        itinerary.append({
            "day": current_day,
            "time": start_time.strftime("%I:%M %p"),
            "end_time": end_time.strftime("%I:%M %p"),
            "name": place["name"],
            "category": place["category"],
            "hours": place["hours"],
            "rating": place["rating"],
            "cost": place["cost"]
        })

        used_hours += place["hours"]

    return itinerary, unscheduled


# Calculate the total trip cost
def calculate_budget(destination, travellers, days, itinerary):

    # Two travellers can share one hotel room
    rooms = math.ceil(travellers / 2)

    hotel_nights = max(0, days - 1)

    hotel_cost = (
        destination["hotel"] * rooms * hotel_nights
    )

    food_cost = (
        destination["food"] * travellers * days
    )

    transport_cost = (
        destination["transport"] * travellers * days
    )

    attraction_cost = sum(
        place["cost"] * travellers for place in itinerary
    )

    total = (
        hotel_cost + food_cost +
        transport_cost + attraction_cost
    )

    return {
        "rooms": rooms,
        "hotel": hotel_cost,
        "food": food_cost,
        "transport": transport_cost,
        "attraction": attraction_cost,
        "total": total
    }



# Display the travel itinerary
def display_itinerary(itinerary):

    print("\n========== YOUR TRAVEL ITINERARY ==========")

    if len(itinerary) == 0:
        print("No attractions available for this destination.")
        return

    for place in itinerary:
        print("\nDay:", place["day"])
        print("Time:", place["time"], "to", place["end_time"])
        print("Attraction:", place["name"])
        print("Category:", place["category"])
        print("Hours:", place["hours"])
        print("Rating:", place["rating"])
        print("Entry Cost:", place["cost"])


# Display the budget details
def display_budget(costs, budget):

    print("\n========== BUDGET DETAILS ==========")

    print("Hotel Rooms:", costs["rooms"])
    print("Hotel Expense: Rs.", costs["hotel"])
    print("Food Expense: Rs.", costs["food"])
    print("Transport Expense: Rs.", costs["transport"])
    print("Attraction Expense: Rs.", costs["attraction"])

    print("-----------------------------------")
    print("Total Expense: Rs.", costs["total"])
    print("Your Budget: Rs.", budget)

    if costs["total"] <= budget:
        print("Your trip is within budget!")
        print("Money Left: Rs.", budget - costs["total"])
    else:
        print("Your trip is over budget!")
        print("Extra Money Needed: Rs.", costs["total"] - budget)


# Save itinerary in a CSV file
def save_itinerary(itinerary):

    with open("generated_itinerary.csv", "w", newline="") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "day", "time", "end_time", "name",
                "category", "hours", "rating", "cost"
            ]
        )

        writer.writeheader()
        writer.writerows(itinerary)

    print("\nItinerary saved successfully!")


# Main program
def main():

    try:

        destinations = load_destinations()
        attractions = load_attractions()

        print("\n===================================")
        print("   TRAVEL ITINERARY AND BUDGET PLANNER")
        print("===================================")

        print("\nAvailable Destinations:")

        names = list(destinations.keys())

        for i in range(len(names)):
            print(i + 1, ".", names[i])

        while True:

            choice = get_positive_integer(
                "\nSelect destination number: "
            )

            if choice <= len(names):
                break

            print("Please select a valid destination.")

        selected_name = names[choice - 1]
        selected_destination = destinations[selected_name]

        print("\nSelected Destination:", selected_name)
        print("State:", selected_destination["state"])

        people = get_positive_integer(
            "\nEnter number of travellers: "
        )

        days = get_positive_integer(
            "Enter number of trip days: "
        )

        budget = get_budget()

        places = attractions.get(selected_name, [])

        itinerary, unscheduled = generate_itinerary(places, days)

        display_itinerary(itinerary)

        costs = calculate_budget(
            selected_destination,
            people,
            days,
            itinerary
        )

        display_budget(costs, budget)

        if unscheduled:
            print("\nThese attractions could not fit into your trip:")

            for place in unscheduled:
                print("-", place["name"])

        save_itinerary(itinerary)

        print("\nThank you for using the Travel Planner!")

    except FileNotFoundError as error:
        print("\nFile Error:", error)

    except ValueError as error:
        print("\nData Error:", error)

    except Exception as error:
        print("\nSomething went wrong:", error)


# Start the program
if __name__ == "__main__":
    main()    