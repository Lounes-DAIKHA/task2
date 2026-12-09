from datetime import date, timedelta


class Car:
    # Base daily rates by car type
    TYPE_RATES = {
        "Economy": 40.0,
        "Sedan": 60.0,
        "SUV": 85.0,
        "Luxury": 150.0,
    }

    def __init__(self, car_id: str, make: str, model: str, car_type: str):
        if car_type not in self.TYPE_RATES:
            raise ValueError(f"Invalid car type. Choose from: {list(self.TYPE_RATES.keys())}")
        self.car_id = car_id
        self.make = make
        self.model = model
        self.car_type = car_type
        self.daily_rate = self.TYPE_RATES[car_type]
        self.is_available = True

    def __str__(self) -> str:
        status = "Available" if self.is_available else "Rented"
        return f"[{self.car_id}] {self.make} {self.model} ({self.car_type}) - ${self.daily_rate}/day [{status}]"


class Customer:
    def __init__(self, customer_id: str, name: str, license_number: str):
        self.customer_id = customer_id
        self.name = name
        self.license_number = license_number
        self.rentals: list["Rental"] = []

    def __str__(self) -> str:
        return f"{self.name} (ID: {self.customer_id}, License: {self.license_number})"


class Rental:
    def __init__(self, rental_id: str, customer: Customer, car: Car, start_date: date, days: int):
        if days <= 0:
            raise ValueError("Rental duration must be at least 1 day.")
        self.rental_id = rental_id
        self.customer = customer
        self.car = car
        self.start_date = start_date
        self.days = days
        self.end_date = start_date + timedelta(days=days)
        self.is_active = True
        self.total_cost = self.calculate_cost()

    def calculate_cost(self) -> float:
        """Calculates total cost with a 10% discount for rentals of 7 days or longer."""
        base_cost = self.car.daily_rate * self.days
        if self.days >= 7:
            return round(base_cost * 0.90, 2)
        return round(base_cost, 2)

    def complete_rental(self) -> None:
        """Marks the rental as completed and frees up the car."""
        self.is_active = False
        self.car.is_available = True

    def __str__(self) -> str:
        state = "Active" if self.is_active else "Completed"
        return (
            f"Rental #{self.rental_id} [{state}] | {self.customer.name} -> "
            f"{self.car.make} {self.car.model} ({self.car.car_type}) | "
            f"{self.days} days ({self.start_date} to {self.end_date}) | Total: ${self.total_cost:.2f}"
        )


class RentalService:
    def __init__(self):
        self.cars: dict[str, Car] = {}
        self.customers: dict[str, Customer] = {}
        self.rentals: list[Rental] = []

    def add_car(self, car: Car) -> None:
        self.cars[car.car_id] = car

    def register_customer(self, customer: Customer) -> None:
        self.customers[customer.customer_id] = customer

    def get_available_cars(self, car_type: str | None = None) -> list[Car]:
        return [
            car for car in self.cars.values()
            if car.is_available and (car_type is None or car.car_type == car_type)
        ]

    def reserve_car(self, rental_id: str, customer_id: str, car_id: str, start_date: date, days: int) -> Rental:
        if customer_id not in self.customers:
            raise ValueError("Customer not found.")
        if car_id not in self.cars:
            raise ValueError("Car not found.")

        car = self.cars[car_id]
        if not car.is_available:
            raise RuntimeError(f"Car {car_id} is currently unavailable.")

        customer = self.customers[customer_id]
        rental = Rental(rental_id, customer, car, start_date, days)

        car.is_available = False
        customer.rentals.append(rental)
        self.rentals.append(rental)
        return rental

    def return_car(self, rental_id: str) -> Rental:
        for rental in self.rentals:
            if rental.rental_id == rental_id and rental.is_active:
                rental.complete_rental()
                return rental
        raise ValueError("Active rental not found.")


# --- Example Usage ---
if __name__ == "__main__":
    service = RentalService()

    # 1. Add fleet
    service.add_car(Car("C01", "Toyota", "Yaris", "Economy"))
    service.add_car(Car("C02", "Honda", "Accord", "Sedan"))
    service.add_car(Car("C03", "Ford", "Explorer", "SUV"))
    service.add_car(Car("C04", "BMW", "5 Series", "Luxury"))

    # 2. Register customers
    service.register_customer(Customer("U01", "Alex Rivera", "DL-994821"))
    service.register_customer(Customer("U02", "Samira Patel", "DL-331049"))

    # 3. Make reservations
    r1 = service.reserve_car("R101", "U01", "C01", date(2026, 12, 10), days=3)
    r2 = service.reserve_car("R102", "U02", "C03", date(2026, 12, 10), days=7)  # Gets 10% weekly discount

    print("--- Active Rentals ---")
    print(r1)
    print(r2)

    print("\n--- Available Cars ---")
    for c in service.get_available_cars():
        print(c)

    # 4. Return a car
    service.return_car("R101")
    print(f"\nAfter return: {service.cars['C01']}")