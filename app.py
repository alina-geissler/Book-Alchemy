"""
Feminist Reading Room - Flask Web Application
Digital library for feminist literature with book/author management.
See README.md for setup and features.
"""

from datetime import datetime
import os  # for absolute path for URI and to import SECRET_KEY from .env

from dotenv import load_dotenv
from flask import flash, Flask, redirect, render_template, request, url_for
from sqlalchemy import or_, sql
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from data_models import db, Author, Book

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

# set URI to an absolute patch (since it's an SQLite DB)
basedir = os.path.abspath(os.path.dirname(__file__))

app.config['SQLALCHEMY_DATABASE_URI'] = \
    f"sqlite:///{os.path.join(basedir, '../data/library.sqlite')}"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# set up tables once:

# with app.app_context():
#     db.create_all()

SORT_OPTIONS = [
    {
        "value": "no_sort",
        "label": "No sorting"
    },
    {
        "value": "author_asc",
        "label": "Author A-Z"
    },
    {
        "value": "author_desc",
        "label": "Author Z-A"
    },
    {
        "value": "title_asc",
        "label": "Title A-Z"
    },
    {
        "value": "title_desc",
        "label": "Title Z-A"
    }
]


@app.route('/', methods=['GET', 'POST'])
def home():
    """
    Main homepage route handling book listing, sorting, and searching.
    GET: Displays books with optional sorting/search from URL params (?sort=..., ?search=...)
    POST: Processes sort/search forms and redirects with PRG pattern
    :return: rendered template or redirect if POST request
    """
    sort_option = request.args.get('sort')
    search_term = request.args.get('search')

    if request.method == 'POST':
        sort_option = request.form.get('sort')
        search_term = request.form.get('search')
        return redirect(url_for('home', sort=sort_option, search=search_term))

    try:
        books_in_db = Book.query
        if books_in_db.count() == 0:
            flash('No books in the database yet. Start collecting!', 'warning')
        if sort_option:
            if sort_option == "no_sort":
                books = books_in_db
            elif sort_option == "author_asc":
                books = Book.query.join(Book.author).order_by(Author.name)
            elif sort_option == "author_desc":
                books = Book.query.join(Book.author).order_by(Author.name.desc())
            elif sort_option == "title_asc":
                books = Book.query.order_by(Book.title)
            elif sort_option == "title_desc":
                books = Book.query.order_by(Book.title.desc())
        elif search_term:
            books = Book.query.join(Book.author).filter(
                or_(Book.title.like(f"%{search_term}%"), Author.name.like(f"%{search_term}%")))
            if books.count() == 0:
                flash('No matching books or authors found.', 'warning')
            else:
                flash(f'{books.count()} book(s) found.', 'success')
        else:
            books = books_in_db
    except SQLAlchemyError:
        flash('Could not load books. Please try again.', 'danger')
        books = []
        books_in_db = []

    return render_template('home.html',
                           books=books,
                           books_in_db=books_in_db,
                           sort_options=SORT_OPTIONS)


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    """
    Add new author form handler.
    GET: Shows add_author.html form
    POST: Creates author with name, birthdate, optional date of death
          Success: Flash + redirect to self
          Error: Flash + render form with data preserved
    :return: rendered template or redirect
    """
    if request.method == 'POST':
        name = request.form['name']
        birth_str = request.form['birth_date']
        birth_date = datetime.strptime(birth_str, '%Y-%m-%d').date()
        death_str = request.form.get('date_of_death')
        if not death_str:
            date_of_death = sql.null()
        else:
            date_of_death = datetime.strptime(death_str, '%Y-%m-%d').date()
        author = Author(
            name=name,
            birth_date=birth_date,
            date_of_death=date_of_death
        )
        try:
            db.session.add(author)
            db.session.commit()
            flash(f'Author {name} added successfully!', 'success')
            return redirect(url_for('add_author'))
        except SQLAlchemyError:
            db.session.rollback()
            flash('Could not safe author. Please try again.', 'danger')
            return render_template('add_author.html', author=request.form)

    return render_template('add_author.html')


@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    """
    Add new book form handler with ISBN uniqueness check.
    GET: Shows add_book.html with authors dropdown
    POST: Creates book with ISBN/title/year/author_id
          Handles IntegrityError (duplicate ISBN) separately
          Success: Flash + redirect to self
          Error: Flash + render form with data preserved
    :return: rendered template or redirect
    """
    try:
        authors = Author.query
    except SQLAlchemyError:
        flash('Could not load authors. Please try again.', 'danger')
        authors = []
    current_year = datetime.now().year
    if request.method == 'POST':
        isbn = request.form['isbn']
        title = request.form['title']
        publication_year = request.form['publication_year']
        author_id = request.form['author_id']
        book = Book(
            isbn=isbn,
            title=title,
            publication_year=publication_year,
            author_id=author_id
        )
        try:
            db.session.add(book)
            db.session.commit()
            flash(f'{title} (by {book.author.name}) added successfully!', 'success')
            return redirect(url_for('add_book'))
        except IntegrityError:
            db.session.rollback()
            flash('ISBN already exists. Please use a different ISBN.', 'danger')
            return render_template('add_book.html',
                                   book=request.form,
                                   authors=authors,
                                   current_year=current_year)
        except SQLAlchemyError:
            db.session.rollback()
            flash('Could not safe book. Please try again.', 'danger')
            return render_template('add_book.html',
                                   book=request.form,
                                   authors=authors,
                                   current_year=current_year)

    return render_template('add_book.html', authors=authors, current_year=current_year)


@app.route('/book/delete', methods=['POST'])
# ich habe mich hier bewusst für eine andere Route entschieden als /book/<int:book_id>/delete, da weiter
# im Aufgabentext von EINEM "Buch löschen"-Button die Rede ist und ich es mit einem Button auch "sicherer" finde,
# da man nicht aus Versehen auf einen Button klicken kann, der dann direkt das Buch löscht
def delete_book():
    """
    Delete book by ID and optionally author if no books remain.
    POST: Deletes book from database
          Checks if author has remaining books
          Deletes orphaned author if applicable
          Flash for both actions (success or error)
    :return: redirect to home
    """
    book_id_to_delete = request.form['delete_book']
    try:
        book = Book.query.get(book_id_to_delete)
        title_to_remove = book.title
        related_author = book.author.name
        author_id = book.author_id
        db.session.delete(book)
        db.session.commit()
        flash(f'{title_to_remove} (by {related_author}) removed successfully!', 'success')
        remaining_books = Book.query.join(Book.author).filter(Author.name == related_author).count()
        if remaining_books == 0:
            author = Author.query.get(author_id)
            db.session.delete(author)
            db.session.commit()
            flash(f'No books from {related_author} left – author removed from database as well!',
                  'success')
    except SQLAlchemyError:
        db.session.rollback()
        flash('Could not delete book. Please try again.', 'danger')
    return redirect(url_for('home'))


@app.errorhandler(404)
def page_not_found(error):
    """
    Custom 404 error handler.
    :return: rendered 404.html with 404 status
    """
    return render_template('404.html'), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """
    Custom 405 error handler.
    :return: rendered 405.html with 405 status
    """
    return render_template('405.html'), 405


@app.errorhandler(500)
def internal_server_error(error):
    """
    Custom 500 error handler.
    :return: rendered 500.html with 500 status
    """
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)




