import sys
import os
import hashlib
import sqlite3
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QTableWidget, QTableWidgetItem, QMessageBox,
                             QDialog, QFormLayout, QComboBox, QSpinBox,
                             QHeaderView, QTabWidget, QTextEdit, QFileDialog,
                             QGroupBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QImage

# Класс для работы с базой данных
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('library.db')
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        ''')
        
        # Таблица книг
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER NOT NULL,
                genre TEXT NOT NULL,
                image_path TEXT
            )
        ''')
        
        self.conn.commit()
    
    def add_user(self, username, password):
        cursor = self.conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        try:
            cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', 
                          (username, password_hash))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def check_user(self, username, password):
        cursor = self.conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute('SELECT * FROM users WHERE username=? AND password_hash=?', 
                      (username, password_hash))
        return cursor.fetchone() is not None
    
    def get_all_books(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM books')
        return cursor.fetchall()
    
    def search_books_by_author(self, author):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM books WHERE author LIKE ?', (f'%{author}%',))
        return cursor.fetchall()
    
    def search_books_by_title(self, title):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM books WHERE title LIKE ?', (f'%{title}%',))
        return cursor.fetchall()
    
    def add_book(self, title, author, year, genre, image_path):
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO books (title, author, year, genre, image_path) VALUES (?, ?, ?, ?, ?)',
                      (title, author, year, genre, image_path))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_book(self, book_id, title, author, year, genre, image_path):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE books 
            SET title=?, author=?, year=?, genre=?, image_path=?
            WHERE id=?
        ''', (title, author, year, genre, image_path, book_id))
        self.conn.commit()
    
    def delete_book(self, book_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM books WHERE id=?', (book_id,))
        self.conn.commit()
    
    def get_book(self, book_id):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM books WHERE id=?', (book_id,))
        return cursor.fetchone()

# Окно авторизации
class LoginWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('Авторизация в каталоге библиотеки')
        self.setFixedSize(300, 200)
        
        layout = QVBoxLayout()
        
        # Поля ввода
        form_layout = QFormLayout()
        
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        
        form_layout.addRow('Логин:', self.username_input)
        form_layout.addRow('Пароль:', self.password_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        self.login_button = QPushButton('Войти')
        self.login_button.clicked.connect(self.login)
        
        self.register_button = QPushButton('Зарегистрироваться')
        self.register_button.clicked.connect(self.register)
        
        buttons_layout.addWidget(self.login_button)
        buttons_layout.addWidget(self.register_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return
        
        if self.db.check_user(username, password):
            self.main_window = MainWindow(self.db)
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')
    
    def register(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return
        
        if self.db.add_user(username, password):
            QMessageBox.information(self, 'Успех', 'Регистрация прошла успешно')
        else:
            QMessageBox.warning(self, 'Ошибка', 'Пользователь с таким логином уже существует')

# Диалог для добавления/редактирования книги
class BookDialog(QDialog):
    def __init__(self, db, book_id=None):
        super().__init__()
        self.db = db
        self.book_id = book_id
        self.image_path = None
        self.init_ui()
        
        if book_id:
            self.load_book_data()
    
    def init_ui(self):
        self.setWindowTitle('Добавить книгу' if not self.book_id else 'Редактировать книгу')
        self.setFixedSize(400, 500)
        
        layout = QVBoxLayout()
        
        # Поля ввода
        form_layout = QFormLayout()
        
        self.title_input = QLineEdit()
        self.author_input = QLineEdit()
        self.year_input = QSpinBox()
        self.year_input.setRange(1000, 2100)
        self.year_input.setValue(2023)
        
        self.genre_input = QComboBox()
        self.genre_input.setEditable(True)
        self.genre_input.addItems([
            'Роман', 'Фантастика', 'Детектив', 'Фэнтези', 'Научная литература',
            'Поэзия', 'Драма', 'Комедия', 'Трагедия', 'Биография', 'Исторический'
        ])
        
        form_layout.addRow('Название:', self.title_input)
        form_layout.addRow('Автор:', self.author_input)
        form_layout.addRow('Год издания:', self.year_input)
        form_layout.addRow('Жанр:', self.genre_input)
        
        layout.addLayout(form_layout)
        
        # Изображение
        image_layout = QVBoxLayout()
        image_layout.addWidget(QLabel('Обложка:'))
        
        self.image_label = QLabel()
        self.image_label.setFixedSize(200, 300)
        self.image_label.setStyleSheet("border: 1px solid gray;")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.set_default_image()
        
        image_layout.addWidget(self.image_label)
        
        self.select_image_button = QPushButton('Выбрать изображение')
        self.select_image_button.clicked.connect(self.select_image)
        
        image_layout.addWidget(self.select_image_button)
        
        layout.addLayout(image_layout)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        self.save_button = QPushButton('Сохранить')
        self.save_button.clicked.connect(self.save_book)
        
        self.cancel_button = QPushButton('Отмена')
        self.cancel_button.clicked.connect(self.reject)
        
        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def set_default_image(self):
        # Создаем простое изображение с текстом "Нет изображения"
        pixmap = QPixmap(200, 300)
        pixmap.fill(Qt.lightGray)
        self.image_label.setPixmap(pixmap)
        self.image_label.setText("Нет изображения")
        self.image_label.setAlignment(Qt.AlignCenter)
    
    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 'Выберите изображение', '', 
            'Images (*.png *.jpg *.jpeg *.bmp *.gif)'
        )
        
        if file_path:
            self.image_path = file_path
            pixmap = QPixmap(file_path)
            scaled_pixmap = pixmap.scaled(200, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(scaled_pixmap)
    
    def load_book_data(self):
        book = self.db.get_book(self.book_id)
        if book:
            self.title_input.setText(book[1])
            self.author_input.setText(book[2])
            self.year_input.setValue(book[3])
            self.genre_input.setCurrentText(book[4])
            
            if book[5]:  # image_path
                self.image_path = book[5]
                pixmap = QPixmap(book[5])
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(200, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    self.image_label.setPixmap(scaled_pixmap)
    
    def save_book(self):
        title = self.title_input.text()
        author = self.author_input.text()
        year = self.year_input.value()
        genre = self.genre_input.currentText()
        
        if not title or not author:
            QMessageBox.warning(self, 'Ошибка', 'Заполните название и автора')
            return
        
        if self.book_id:
            self.db.update_book(self.book_id, title, author, year, genre, self.image_path)
        else:
            self.db.add_book(title, author, year, genre, self.image_path)
        
        self.accept()

# Главное окно приложения
class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.selected_book_id = None
        self.init_ui()
        self.load_books()
    
    def init_ui(self):
        self.setWindowTitle('Каталог библиотеки')
        self.setGeometry(100, 100, 1000, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout()
        
        # Левая панель - таблица книг и поиск
        left_panel = QVBoxLayout()
        
        # Поиск
        search_group = QGroupBox('Поиск книг')
        search_layout = QVBoxLayout()
        
        self.search_author_input = QLineEdit()
        self.search_author_input.setPlaceholderText('Поиск по автору...')
        self.search_author_input.textChanged.connect(self.search_by_author)
        
        self.search_title_input = QLineEdit()
        self.search_title_input.setPlaceholderText('Поиск по названию...')
        self.search_title_input.textChanged.connect(self.search_by_title)
        
        search_layout.addWidget(self.search_author_input)
        search_layout.addWidget(self.search_title_input)
        search_group.setLayout(search_layout)
        
        left_panel.addWidget(search_group)
        
        # Таблица книг
        self.books_table = QTableWidget()
        self.books_table.setColumnCount(5)
        self.books_table.setHorizontalHeaderLabels(['ID', 'Название', 'Автор', 'Год', 'Жанр'])
        self.books_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.books_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.books_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.books_table.cellClicked.connect(self.on_book_selected)
        
        left_panel.addWidget(self.books_table)
        
        # Кнопки управления
        buttons_layout = QHBoxLayout()
        
        self.add_button = QPushButton('Добавить книгу')
        self.add_button.clicked.connect(self.add_book)
        
        self.edit_button = QPushButton('Редактировать книгу')
        self.edit_button.clicked.connect(self.edit_book)
        self.edit_button.setEnabled(False)
        
        self.delete_button = QPushButton('Удалить книгу')
        self.delete_button.clicked.connect(self.delete_book)
        self.delete_button.setEnabled(False)
        
        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)
        
        left_panel.addLayout(buttons_layout)
        
        # Правая панель - детали книги
        right_panel = QVBoxLayout()
        
        details_group = QGroupBox('Детали книги')
        details_layout = QVBoxLayout()
        
        self.book_image = QLabel()
        self.book_image.setFixedSize(300, 400)
        self.book_image.setStyleSheet("border: 1px solid gray;")
        self.book_image.setAlignment(Qt.AlignCenter)
        self.set_default_book_image()
        
        self.book_title = QLabel('Название: не выбрано')
        self.book_author = QLabel('Автор: не выбран')
        self.book_year = QLabel('Год издания: не выбран')
        self.book_genre = QLabel('Жанр: не выбран')
        
        details_layout.addWidget(self.book_image)
        details_layout.addWidget(self.book_title)
        details_layout.addWidget(self.book_author)
        details_layout.addWidget(self.book_year)
        details_layout.addWidget(self.book_genre)
        
        details_group.setLayout(details_layout)
        right_panel.addWidget(details_group)
        
        layout.addLayout(left_panel, 2)
        layout.addLayout(right_panel, 1)
        
        central_widget.setLayout(layout)
    
    def set_default_book_image(self):
        pixmap = QPixmap(300, 400)
        pixmap.fill(Qt.lightGray)
        self.book_image.setPixmap(pixmap)
        self.book_image.setText("Выберите книгу для просмотра")
        self.book_image.setAlignment(Qt.AlignCenter)
    
    def load_books(self):
        books = self.db.get_all_books()
        self.display_books(books)
    
    def display_books(self, books):
        self.books_table.setRowCount(len(books))
        
        for row, book in enumerate(books):
            for col, value in enumerate(book):
                item = QTableWidgetItem(str(value))
                self.books_table.setItem(row, col, item)
    
    def on_book_selected(self, row, column):
        self.selected_book_id = int(self.books_table.item(row, 0).text())
        self.edit_button.setEnabled(True)
        self.delete_button.setEnabled(True)
        
        book = self.db.get_book(self.selected_book_id)
        if book:
            self.book_title.setText(f'Название: {book[1]}')
            self.book_author.setText(f'Автор: {book[2]}')
            self.book_year.setText(f'Год издания: {book[3]}')
            self.book_genre.setText(f'Жанр: {book[4]}')
            
            if book[5]:  # image_path
                pixmap = QPixmap(book[5])
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(300, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    self.book_image.setPixmap(scaled_pixmap)
                else:
                    self.set_default_book_image()
            else:
                self.set_default_book_image()
    
    def search_by_author(self):
        author = self.search_author_input.text()
        if author:
            books = self.db.search_books_by_author(author)
            self.display_books(books)
        else:
            self.load_books()
    
    def search_by_title(self):
        title = self.search_title_input.text()
        if title:
            books = self.db.search_books_by_title(title)
            self.display_books(books)
        else:
            self.load_books()
    
    def add_book(self):
        dialog = BookDialog(self.db)
        if dialog.exec_() == QDialog.Accepted:
            self.load_books()
    
    def edit_book(self):
        if self.selected_book_id:
            dialog = BookDialog(self.db, self.selected_book_id)
            if dialog.exec_() == QDialog.Accepted:
                self.load_books()
                # Обновляем детали выбранной книги
                self.on_book_selected(
                    self.books_table.currentRow(), 
                    self.books_table.currentColumn()
                )
    
    def delete_book(self):
        if self.selected_book_id:
            reply = QMessageBox.question(
                self, 'Подтверждение', 
                'Вы уверены, что хотите удалить эту книгу?',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.db.delete_book(self.selected_book_id)
                self.load_books()
                self.selected_book_id = None
                self.edit_button.setEnabled(False)
                self.delete_button.setEnabled(False)
                self.set_default_book_image()
                self.book_title.setText('Название: не выбрано')
                self.book_author.setText('Автор: не выбран')
                self.book_year.setText('Год издания: не выбран')
                self.book_genre.setText('Жанр: не выбран')

# Главная функция
def main():
    app = QApplication(sys.argv)
    
    # Создаем базу данных
    db = Database()
    
    # Показываем окно авторизации
    login_window = LoginWindow(db)
    login_window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()