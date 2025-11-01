import csv
import os

#Custom Exceptions

class RoomNotFoundError(Exception):  # raised when a room doesn't exist
    pass

class RoomAlreadyExistsError(Exception):  # raised when adding a duplicate room
    pass

class TimeslotAlreadyBookedError(Exception):  # raised when booking an already occupied hour
    pass

class Room:
    def __init__(self, room_no: str, building: str, capacity: int, booked_hours=None):  # initializes a Room object
        self.room_no = room_no
        self.building = building
        self.capacity = capacity
        self.booked_hours = booked_hours or []

    def book_hour(self, hour_id: int):  # adds a booking for a specific hour_id
        if hour_id in self.booked_hours:
            raise TimeslotAlreadyBookedError(f"Room {self.room_no} already booked for hour ID {hour_id}.")
        if not (0 <= hour_id <= 23):
            raise ValueError("hour_id must be between 0 and 23.")
        self.booked_hours.append(hour_id)
        self.booked_hours = sorted(set(self.booked_hours))  # remove duplicates and sort

    def is_available(self, hour_id: int) -> bool:  # checks if the room is free at a given hour_id
        return hour_id not in self.booked_hours

    def __str__(self):  # returns a readable string representation of the room
        hours = ";".join(map(str, sorted(self.booked_hours))) if self.booked_hours else "None"
        return f"{self.room_no} | {self.building} | Capacity: {self.capacity} | Booked Hours: {hours}"

class BookingSystem:
    def __init__(self, filename="bookings_final_state.csv"):  # initializes system and loads data from CSV
        self.rooms = {}
        self.filename = filename
        self.hour_slots = self.create_hour_slots()
        self.load_from_csv()

    def create_hour_slots(self):  # creates hour slots for the day (0–23)
        slots = {}
        for i in range(24):
            start = f"{i:02d}:00"
            end = f"{(i+1)%24:02d}:00"
            slots[i] = f"{start} - {end}"
        return slots

    def display_hour_slots(self):  # displays all hour IDs with their time slots
        print("\n Hour Slots")
        for hid, slot in self.hour_slots.items():
            print(f"{hid}: {slot}")

    def add_room(self, room_no: str, building: str, capacity: int):  # adds a new room to the system
        if room_no in self.rooms:
            raise RoomAlreadyExistsError(f"Room {room_no} already exists.")
        self.rooms[room_no] = Room(room_no, building, capacity)
        print(f"Room {room_no} added successfully.")

    def book_room(self, room_no: str, hour_id: int):  # books a room for a specific hour_id
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} not found.")
        if hour_id not in self.hour_slots:
            raise ValueError("Invalid hour_id. Must be between 0-23.")
        self.rooms[room_no].book_hour(hour_id)
        print(f"{room_no} booked for {self.hour_slots[hour_id]} successfully.")

    def find_rooms(self, building=None, min_capacity=None, free_at=None):  # filters rooms based on criteria
        results = []
        for room in self.rooms.values():
            if building and room.building.lower() != building.lower():
                continue
            if min_capacity is not None and room.capacity < min_capacity:
                continue
            if free_at is not None and not room.is_available(free_at):
                continue
            results.append(room)
        return results

    def view_room(self, room_no: str):  # displays details of a specific room
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} not found.")
        print(self.rooms[room_no])

    def show_availability(self, hour_id: int):  # shows availability of all rooms for a given hour_id
        print(f"\n Availability for {self.hour_slots[hour_id]}:")
        for room in self.rooms.values():
            status = "Available" if room.is_available(hour_id) else "Booked"
            print(f"{room.room_no:<10} | {room.building:<10} | {status}")

    def show_room_status(self, room_no: str):  # displays daily status (booked/free) for one room
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} not found.")
        room = self.rooms[room_no]
        print(f"\n Daily Schedule for {room_no}: ")
        for hid, slot in self.hour_slots.items():
            status = "Booked" if hid in room.booked_hours else "Free"
            print(f"{hid:2d} | {slot} | {status}")

    def save_to_csv(self):  # saves all room data to a CSV file
        with open(self.filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["room_no", "building", "capacity", "booked_hours"])
            for r in self.rooms.values():
                booked_str = ";".join(map(str, r.booked_hours))
                writer.writerow([r.room_no, r.building, r.capacity, booked_str])
        print(f"\nData saved to {self.filename} successfully.")

    def load_from_csv(self):  # loads room data from CSV if available
        if not os.path.exists(self.filename):
            return
        with open(self.filename, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get("room_no"):
                    continue
                booked_hours = (
                    list(map(int, row["booked_hours"].split(";")))
                    if row["booked_hours"]
                    else []
                )
                booked_hours = sorted(set(booked_hours))
                self.rooms[row["room_no"]] = Room(
                    row["room_no"], row["building"], int(row["capacity"]), booked_hours
                )

def main():
    system = BookingSystem()

    while True:
        print("\n>>> BITS Pilani Classroom Booking System <<<")
        print("1. Add New Room")
        print("2. Book a Room (by hour_id)")
        print("3. Find Rooms")
        print("4. View Room Bookings")
        print("5. Show Availability for an Hour")
        print("6. Show Status of a Room")
        print("7. Exit")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":  # Add new room
                room_no = input("Enter Room No (e.g., 6101): ").strip()
                building = input("Enter Building (e.g., NAB): ").strip()
                capacity = int(input("Enter Capacity: "))
                system.add_room(room_no, building, capacity)

            elif choice == "2":  # book a room
                room_no = input("Enter Room No: ").strip()
                system.display_hour_slots()
                hour_id = int(input("Enter Hour ID (0-23): "))
                system.book_room(room_no, hour_id)

            elif choice == "3":  # find/filter rooms
                building = input("Filter by Building (or leave blank): ").strip() or None
                min_cap = input("Min Capacity (or leave blank): ").strip()
                free_at = input("Free at Hour ID (0-23 or leave blank): ").strip()
                min_cap = int(min_cap) if min_cap else None
                free_at = int(free_at) if free_at else None

                results = system.find_rooms(building, min_cap, free_at)
                if not results:
                    print("No matching rooms found.")
                else:
                    print("\n Matching Rooms:")
                    for r in results:
                        print("-", r)

            elif choice == "4":  # View room details
                room_no = input("Enter Room No: ").strip()
                system.view_room(room_no)

            elif choice == "5":  # Show availability at a specific hour
                system.display_hour_slots()
                hour_id = int(input("Enter Hour ID (0-23): "))
                system.show_availability(hour_id)

            elif choice == "6":  # Show room’s daily status
                room_no = input("Enter Room No: ").strip()
                system.show_room_status(room_no)

            elif choice == "7":  # Exit and save
                system.save_to_csv()
                print("Exiting...")
                break

            else:
                print("Invalid choice. Please try again.")

        except (RoomNotFoundError, RoomAlreadyExistsError,
                TimeslotAlreadyBookedError, ValueError) as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


if __name__ == "__main__":  
    main()
