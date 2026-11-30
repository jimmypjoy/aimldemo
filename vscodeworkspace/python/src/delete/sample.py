class Car:
    # 1. Class variable
    # Shared by all Car objects.
    manufacturer = "Toyota"

    # 2. __new__ creates the object.
    # cls refers to the class, such as Car.
    def __new__(cls, model):
        print(f"1. __new__ called. cls = {cls}")

        # Create an empty instance of cls.
        obj = super().__new__(cls)

        print(f"2. Empty object created: {obj}")
        return obj

    # 3. __init__ initializes the newly created object.
    # self refers to the new instance.
    def __init__(self, model):
        print(f"3. __init__ called. self = {self}")

        # Instance variable
        self.model = model

    # 4. Instance method
    # Python automatically passes the instance as self.
    def show_details(self):
        print(f"Model: {self.model}")
        print(f"Manufacturer: {self.manufacturer}")

    # 5. Class method
    # Python automatically passes the class as cls.
    @classmethod
    def show_manufacturer(cls):
        print(f"Manufacturer: {cls.manufacturer}")

    # Class method with an additional argument
    @classmethod
    def change_manufacturer(cls, new_name):
        cls.manufacturer = new_name

    # Class method used as an alternative constructor
    @classmethod
    def create_default_car(cls):
        return cls("Default Model")

    # 6. Static method
    # Python passes neither self nor cls.
    @staticmethod
    def calculate_age(current_year, manufacturing_year):
        return current_year - manufacturing_year

car1 = Car("Camry")