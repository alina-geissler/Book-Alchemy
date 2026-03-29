# :open_book: Book Alchemy - Flask Digital Library

**The Feminist Reading Room - a Digital Library for Feminist Literature with Book & Author Management**

Flask web application to manage a collection of feminist books and authors.
Features CRD operations (no updating yet), sorting, searching, ISBN validation, and automatic
author cleanup when no books remain.

## :sparkles: Features

- **CRD Operations**: Add books/authors, delete books (auto-author cleanup)
- **Sorting**: Sort books by author name or title (A-Z, Z-A, no sort)
- **Search**: Filter books by title or author name (substring match)
- **ISBN Validation**: Unique constraint with user-friendly error messages
- **Flash Messages**: Success/error feedback with Bootstrap styling
- **Book Covers**: Automatic OpenLibrary API covers with fallback image
- **Error Handling**: Comprehensive SQLAlchemy exception handling
- **PRG Pattern**: POST/Redirect/GET for robust form handling

## :file_folder: Project Structure

```
Book-Alchemy/
├── data/
│   └── library.sqlite   # SQLite database
├── static/
│   ├── images/
│   │   └── fallback_cover.png   # default book cover
│   └── style.css
├── templates/
│   ├── home.html   # main book listing
│   ├── add_author.html   # add author form
│   ├── add_book.html   # add book form
│   ├── 404.html
│   ├── 405.html
│   └── 500.html
├── app.py   # main Flask application with all routes
├── data_models.py   # SQLAlchemy Book/Author models
├── .env   # store SECRET_KEY
├── README.md
└── requirements.txt 
```

## :wrench: Setup & Usage

1. **Clone the repository**  
`git clone ...`
2. **Install virtual env**  
Windows: `python -m venv .venv`  
Linux / macOS: `python3 -m venv .venv`
3. **Create database folder & file**  
Create folder:  
`mkdir data`  
Create database file:  
Windows: `type nul > data\library.sqlite`  
Linux / macOS: `touch data/library.sqlite`  
Edit `app.py` -> uncomment these lines ONCE:  
`# with app.app_context():`  
`#` &nbsp; `db.create_all()`  
Run `app.py` once to create tables and re-comment / delete the lines after
3. **Generate a strong secret key, for example:**  
Windows: `python -c "import secrets; print(secrets.token_hex(32))"`  
Linux / macOS: `python3 -c "import secrets; print(secrets.token_hex(32))"`  
4. **Create .env file in project root and store key here**
`SECRET_KEY='your_secret_key_here'`
5. **Install dependencies**  
Windows: `pip install -r requirements.txt`  
Linux / macOS: `pip3 install -r requirements.txt`
6. **Start the application**  
Windows: `python app.py`  
Linux / macOS: `python3 app.py`
7. **Open in browser**  
`http://127.0.0.1:5000`

## :clipboard: Routes & Features

| Route                      | Method   | Description                                         |
|----------------------------|----------|-----------------------------------------------------|
| `/`                        | GET/POST | Home: List books with sorting/search                |
| `/add_author`              | GET/POST | Add new author with birth/death dates               |
| `/add_book`                | GET/POST | Add book with ISBN validation + author selection    |
| `/book/delete`             | POST     | Delete book (+ orphaned author cleanup)             |

## :mag: Sorting Options

**Home page dropdown** – `POST /` with `sort=` parameter

| Value        | Label        | Description          |
|--------------|--------------|----------------------|
| `no_sort`    | No sorting   | Default order        |
| `author_asc` | Author A-Z   | Alphabetical authors |
| `author_desc`| Author Z-A   | Reverse authors      |
| `title_asc`  | Title A-Z    | Alphabetical titles  |
| `title_desc` | Title Z-A    | Reverse titles       |

## :package: Dependencies

`python-dotenv` - loads SECRET_KEY from .env into environment variable  
`flask` - Core web framework + routing  
`flask-sqlalchemy` - Database ORM integration  
`jinja2` - HTML templating engine  
`sqlalchemy` - Core database toolkit  


