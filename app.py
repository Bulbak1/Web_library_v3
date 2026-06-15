from flask import Flask, render_template, send_from_directory, request
from flask_migrate import Migrate
from sqlalchemy import func, event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from models import db, Book, Cover, Genre


@event.listens_for(Engine, 'connect')
def _register_unicode_lower(dbapi_connection, connection_record):
    if dbapi_connection.__class__.__module__.startswith('sqlite3'):
        dbapi_connection.create_function('lower', 1, lambda s: s.lower() if s else s)
from auth import bp as auth_bp, init_login_manager
from books import bp as books_bp

app = Flask(__name__)
application = app

app.config.from_pyfile('config.py')

db.init_app(app)
migrate = Migrate(app, db)

init_login_manager(app)


@app.errorhandler(SQLAlchemyError)
def handle_sqlalchemy_error(err):
    error_msg = ('Возникла ошибка при подключении к базе данных. '
                 'Повторите попытку позже.')
    return f'{error_msg} (Подробнее: {err})', 500


app.register_blueprint(auth_bp)
app.register_blueprint(books_bp)


def search_params():
    return {
        'name': request.args.get('name', '').strip(),
        'author': request.args.get('author', '').strip(),
        'pages_from': request.args.get('pages_from', '').strip(),
        'pages_to': request.args.get('pages_to', '').strip(),
        'genre_ids': request.args.getlist('genre_ids', type=int),
        'years': request.args.getlist('years', type=int),
    }


def apply_filters(query, params):
    if params['name']:
        query = query.filter(func.lower(Book.name).like(f"%{params['name'].lower()}%"))
    if params['author']:
        query = query.filter(func.lower(Book.author).like(f"%{params['author'].lower()}%"))
    if params['genre_ids']:
        query = query.filter(Book.genres.any(Genre.id.in_(params['genre_ids'])))
    if params['years']:
        query = query.filter(Book.year.in_(params['years']))
    if params['pages_from'] and params['pages_from'].isdigit():
        query = query.filter(Book.pages >= int(params['pages_from']))
    if params['pages_to'] and params['pages_to'].isdigit():
        query = query.filter(Book.pages <= int(params['pages_to']))
    return query


@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    params = search_params()

    query = db.select(Book).order_by(Book.year.desc(), Book.id.desc())
    query = apply_filters(query, params)
    pagination = db.paginate(query, page=page, per_page=app.config['PER_PAGE'])

    genres = db.session.execute(db.select(Genre).order_by(Genre.name)).scalars().all()
    years = db.session.execute(
        db.select(Book.year).distinct().order_by(Book.year.desc())).scalars().all()

    search_args = {k: v for k, v in {
        'name': params['name'],
        'author': params['author'],
        'pages_from': params['pages_from'],
        'pages_to': params['pages_to'],
        'genre_ids': params['genre_ids'],
        'years': params['years'],
    }.items() if v}

    return render_template('index.html',
                           books=pagination.items,
                           pagination=pagination,
                           genres=genres,
                           years=years,
                           params=params,
                           search_args=search_args)


@app.route('/covers/<cover_id>')
def cover(cover_id):
    img = db.get_or_404(Cover, cover_id)
    return send_from_directory(app.config['UPLOAD_FOLDER'], img.storage_filename)
