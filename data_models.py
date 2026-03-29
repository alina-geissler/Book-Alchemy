"""
Data Models for book/author management.
Relationship: Book 1:n Author
Foreign Keys: book.author_id → author.id
"""


from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Date, ForeignKey, Integer, String

db = SQLAlchemy()


class Author(db.Model):
    __tablename__ = 'authors'
    author_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    birth_date = Column(Date, nullable=False)
    date_of_death = Column(Date, nullable=True)

    def __repr__(self):
        return f"<Author(id={self.author_id}, name='{self.name}')>"

    def __str__(self):
        return (f"Author: {self.name} (ID: {self.author_id}, "
                f"born: {self.birth_date}, died: {self.date_of_death or 'alive'})")


class Book(db.Model):
    __tablename__ = 'books'
    book_id = Column(Integer, primary_key=True, autoincrement=True)
    isbn = Column(Integer, unique=True, nullable=False)
    title = Column(String, nullable=False)
    publication_year = Column(Integer, nullable=False)
    author_id = Column(Integer, ForeignKey('authors.author_id'), nullable=False)
    author = db.relationship('Author', backref='books')

    def __repr__(self):
        return f"<Book(id={self.book_id}, title='{self.title}')>"

    def __str__(self):
        author_name = self.author.name
        return (f"Book: {self.title} by {author_name} (ISBN: {self.isbn})")











