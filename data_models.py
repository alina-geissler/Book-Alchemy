"""
Data Models for book/author management.
Relationship: Book 1:n Author
Foreign Keys: book.author_id → author.id
"""


from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Author(db.Model):
    __tablename__ = 'authors'
    author_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(250), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    date_of_death = db.Column(db.Date, nullable=True)

    def __repr__(self):
        return f"<Author(id={self.author_id}, name='{self.name}')>"

    def __str__(self):
        return (f"Author: {self.name} (ID: {self.author_id}, "
                f"born: {self.birth_date}, died: {self.date_of_death or 'alive'})")


class Book(db.Model):
    __tablename__ = 'books'
    book_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(17), unique=True, nullable=False)
    title = db.Column(db.String(500), nullable=False)
    publication_year = db.Column(db.Integer, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('authors.author_id'), nullable=False)
    author = db.relationship('Author', backref='books')

    def __repr__(self):
        return f"<Book(id={self.book_id}, title='{self.title}')>"

    def __str__(self):
        author_name = self.author.name
        return f"Book: {self.title} by {author_name} (ISBN: {self.isbn})"











