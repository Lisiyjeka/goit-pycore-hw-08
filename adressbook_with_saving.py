from collections import UserDict
from datetime import datetime, timedelta
import pickle


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.value}')"


class Name(Field):
    def __init__(self, value):
        if not value:
            raise ValueError("Name cannot be empty")
        super().__init__(value)


class Phone(Field):
    def __init__(self, value):
        if not self._validate_phone(value):
            raise ValueError("Phone number must contain exactly 10 digits")
        super().__init__(value)

    def _validate_phone(self, phone):
        return phone.isdigit() and len(phone) == 10


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        phone_obj = Phone(phone)
        self.phones.append(phone_obj)
        return f"Phone {phone} added to contact {self.name.value}"

    def remove_phone(self, phone):
        phone_obj = self.find_phone(phone)
        if phone_obj:
            self.phones.remove(phone_obj)
            return f"Phone {phone} removed from contact {self.name.value}"
        raise ValueError(
            f"Phone {phone} not found in contact {self.name.value}"
        )

    def edit_phone(self, old_phone, new_phone):
        Phone(new_phone)
        phone_obj = self.find_phone(old_phone)
        if phone_obj:
            phone_obj.value = new_phone
            return (
                f"Phone {old_phone} changed to {new_phone} "
                f"for contact {self.name.value}"
            )
        raise ValueError(
            f"Phone {old_phone} not found in contact {self.name.value}"
        )

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)
        return f"Birthday added for {self.name.value}"

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones)
        if self.birthday:
            bday = self.birthday.value.strftime('%d.%m.%Y')
            birthday_str = f", birthday: {bday}"
        else:
            birthday_str = ""
        return f"Contact name: {self.name.value}, phones: {phones_str}{birthday_str}"

    def __repr__(self):
        return f"Record('{self.name.value}')"


class AddressBook(UserDict):
    def add_record(self, record):
        if record.name.value in self.data:
            raise ValueError(f"Contact {record.name.value} already exists")
        self.data[record.name.value] = record
        return f"Contact {record.name.value} added successfully"

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]
            return f"Contact {name} deleted successfully"
        raise ValueError(f"Contact {name} not found")

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.data.values():
            if not record.birthday:
                continue

            birthday_this_year = record.birthday.value.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(
                    year=today.year + 1
                )

            days_until_birthday = (birthday_this_year - today).days

            if 0 <= days_until_birthday <= 7:
                congratulation_date = birthday_this_year

                if congratulation_date.weekday() == 5:
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:
                    congratulation_date += timedelta(days=1)

                congrat_date_str = congratulation_date.strftime("%d.%m.%Y")
                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date": congrat_date_str
                })

        return upcoming_birthdays

    def __repr__(self):
        return f"AddressBook({len(self.data)} contacts)"


def save_data(book, filename="addressbook.pkl"):
    """Зберігає адресну книгу у файл за допомогою pickle."""
    with open(filename, "wb") as f:
        pickle.dump(book, f)
    print(f"Data saved to {filename}")


def load_data(filename="addressbook.pkl"):
    """Завантажує адресну книгу з файлу за допомогою pickle."""
    try:
        with open(filename, "rb") as f:
            book = pickle.load(f)
            print(f"Data loaded from {filename}")
            return book
    except FileNotFoundError:
        print("No saved data found. Starting with empty address book.")
        return AddressBook()
    except Exception as e:
        print(f"Error loading data: {e}. Starting with empty address book.")
        return AddressBook()


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Error: {str(e)}"
        except KeyError as e:
            return f"Error: Contact {str(e)} not found"
        except IndexError:
            return "Error: Invalid number of arguments"
    return inner


@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record:
        return record.edit_phone(old_phone, new_phone)
    raise KeyError(name)


@input_error
def show_phone(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record:
        phones_str = '; '.join(p.value for p in record.phones)
        return f"{name}: {phones_str}"
    raise KeyError(name)


@input_error
def show_all(book: AddressBook):
    if not book.data:
        return "No contacts found"

    result = "All contacts:\n"
    for record in book.data.values():
        result += f"{record}\n"
    return result.strip()


@input_error
def add_birthday(args, book: AddressBook):
    name, birthday, *_ = args
    record = book.find(name)
    if record:
        return record.add_birthday(birthday)
    raise KeyError(name)


@input_error
def show_birthday(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record:
        if record.birthday:
            return (
                f"{name}'s birthday: "
                f"{record.birthday.value.strftime('%d.%m.%Y')}"
            )
        return f"{name} doesn't have a birthday set"
    raise KeyError(name)


@input_error
def birthdays(book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next week"

    result = "Upcoming birthdays:\n"
    for user in upcoming:
        result += f"{user['name']}: {user['congratulation_date']}\n"
    return result.strip()


def parse_input(user_input):
    parts = user_input.strip().split()
    command = parts[0].lower() if parts else ""
    args = parts[1:] if len(parts) > 1 else []
    return command, args


def main():
    book = load_data()
    print("Welcome to the assistant bot!")

    try:
        while True:
            user_input = input("Enter a command: ")
            command, args = parse_input(user_input)

            if command in ["close", "exit"]:
                print("Good bye!")
                break

            elif command == "hello":
                print("How can I help you?")

            elif command == "add":
                if len(args) < 2:
                    print("Error: Please provide name and phone")
                else:
                    print(add_contact(args, book))

            elif command == "change":
                if len(args) < 3:
                    print("Error: Please provide name, old phone and new phone")
                else:
                    print(change_contact(args, book))

            elif command == "phone":
                if len(args) < 1:
                    print("Error: Please provide name")
                else:
                    print(show_phone(args, book))

            elif command == "all":
                print(show_all(book))

            elif command == "add-birthday":
                if len(args) < 2:
                    print("Error: Please provide name and birthday")
                else:
                    print(add_birthday(args, book))

            elif command == "show-birthday":
                if len(args) < 1:
                    print("Error: Please provide name")
                else:
                    print(show_birthday(args, book))

            elif command == "birthdays":
                print(birthdays(book))

            else:
                print("Invalid command.")

    finally:
        save_data(book)
        print("Data saved successfully.")


if __name__ == "__main__":
    main()