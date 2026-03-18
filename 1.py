import os

DATA_FILE = "library.txt"

class Person:
    def __init__(self, name):
        self._name = name
    
    def get_name(self):
        return self._name

class Librarian(Person):
    def __init__(self, name):
        super().__init__(name)

class User(Person):
    def __init__(self, name):
        super().__init__(name)
        self._borrowed = []
    
    def get_borrowed(self):
        return self._borrowed.copy()
    
    def take_book(self, book):
        if book.is_available():
            book.borrow()
            self._borrowed.append(book)
            return True
        return False
    
    def return_book(self, title):
        for book in self._borrowed:
            if book.get_title().lower() == title.lower():
                book.return_book()
                self._borrowed.remove(book)
                return True
        return False

class Book:
    def __init__(self, title, author, status="доступна"):
        self._title = title
        self._author = author
        self._status = status
    
    def get_title(self):
        return self._title
    
    def get_author(self):
        return self._author
    
    def get_status(self):
        return self._status
    
    def is_available(self):
        return self._status == "доступна"
    
    def borrow(self):
        self._status = "выдана"
    
    def return_book(self):
        self._status = "доступна"

class Library:
    def __init__(self):
        self._books = []
        self._users = []
        self._librarians = []
        self._load()
    
    def _load(self):
        if not os.path.exists(DATA_FILE):
            self._librarians.append(Librarian("Админ"))
            return
        
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line == "[BOOKS]":
                section = "books"
            elif line == "[USERS]":
                section = "users"
            elif line == "[LIBS]":
                section = "libs"
            elif section == "books":
                data = line.split('|')
                if len(data) == 3:
                    self._books.append(Book(data[0], data[1], data[2]))
            elif section == "users":
                data = line.split('|')
                if len(data) == 2:
                    user = User(data[0])
                    if data[1]:
                        for title in data[1].split(','):
                            for book in self._books:
                                if book.get_title() == title and not book.is_available():
                                    user._borrowed.append(book)
                    self._users.append(user)
            elif section == "libs":
                self._librarians.append(Librarian(line))
    
    def save(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            f.write("[BOOKS]\n")
            for b in self._books:
                f.write(f"{b.get_title()}|{b.get_author()}|{b.get_status()}\n")
            
            f.write("[USERS]\n")
            for u in self._users:
                titles = [b.get_title() for b in u.get_borrowed()]
                f.write(f"{u.get_name()}|{','.join(titles)}\n")
            
            f.write("[LIBS]\n")
            for l in self._librarians:
                f.write(f"{l.get_name()}\n")
    
    def add_book(self, title, author):
        self._books.append(Book(title, author))
    
    def remove_book(self, title):
        for b in self._books:
            if b.get_title().lower() == title.lower():
                self._books.remove(b)
                return True
        return False
    
    def add_user(self, name):
        self._users.append(User(name))
    
    def find_user(self, name):
        for u in self._users:
            if u.get_name().lower() == name.lower():
                return u
        return None
    
    def find_book(self, title):
        for b in self._books:
            if b.get_title().lower() == title.lower():
                return b
        return None
    
    def get_all_books(self):
        return self._books.copy()
    
    def get_all_users(self):
        return self._users.copy()
    
    def get_available_books(self):
        return [b for b in self._books if b.is_available()]

def main():
    lib = Library()
    
    while True:
        print("\n1. Библиотекарь")
        print("2. Пользователь")
        print("3. Выход")
        
        cmd = input("Выберите: ")
        
        if cmd == "1":
            while True:
                print("\nБИБЛИОТЕКАРЬ:")
                print("1. Добавить книгу")
                print("2. Удалить книгу")
                print("3. Новый пользователь")
                print("4. Все пользователи")
                print("5. Все книги")
                print("6. Назад")
                
                c = input("Действие: ")
                
                if c == "1":
                    t = input("Название: ")
                    a = input("Автор: ")
                    lib.add_book(t, a)
                    print("OK")
                elif c == "2":
                    t = input("Название: ")
                    if lib.remove_book(t):
                        print("OK")
                    else:
                        print("Не найдено")
                elif c == "3":
                    n = input("Имя: ")
                    lib.add_user(n)
                    print("OK")
                elif c == "4":
                    for u in lib.get_all_users():
                        print(f"- {u.get_name()}")
                elif c == "5":
                    for b in lib.get_all_books():
                        print(f"- {b.get_title()} | {b.get_author()} | {b.get_status()}")
                elif c == "6":
                    break
        
        elif cmd == "2":
            name = input("Ваше имя: ")
            user = lib.find_user(name)
            
            if not user:
                print("Нет такого пользователя")
                continue
            
            while True:
                print(f"\n{user.get_name()}:")
                print("1. Доступные книги")
                print("2. Взять книгу")
                print("3. Вернуть книгу")
                print("4. Мои книги")
                print("5. Назад")
                
                c = input("Действие: ")
                
                if c == "1":
                    for b in lib.get_available_books():
                        print(f"- {b.get_title()} | {b.get_author()}")
                elif c == "2":
                    t = input("Название: ")
                    book = lib.find_book(t)
                    if not book:
                        print("Не найдено")
                    elif user.take_book(book):
                        print("Книга выдана")
                    else:
                        print("Книга недоступна")
                elif c == "3":
                    t = input("Название: ")
                    if user.return_book(t):
                        print("Возвращено")
                    else:
                        print("У вас нет такой книги")
                elif c == "4":
                    for b in user.get_borrowed():
                        print(f"- {b.get_title()}")
                elif c == "5":
                    break
        
        elif cmd == "3":
            lib.save()
            print("До свидания")
            break

if __name__ == "__main__":
    main()