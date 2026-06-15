from app import app
from models import db, Role, User, Genre, Book


def seed():
    with app.app_context():
        db.create_all()

        if db.session.execute(db.select(Role)).scalars().first():
            print('Данные уже существуют.')
            return

        roles = [
            Role(name='администратор', description='Суперпользователь, полный доступ к системе'),
            Role(name='модератор', description='Может редактировать данные книг'),
            Role(name='пользователь', description='Может оставлять рецензии'),
        ]
        db.session.add_all(roles)
        db.session.flush()

        genres = [Genre(name=n) for n in
                  ['Приключения', 'Триллер', 'Историческая проза', 'Биография', 'Фэнтези']]
        db.session.add_all(genres)
        db.session.flush()

        root = User(login='root', last_name='Соколова', first_name='Анна',
                    middle_name='Викторовна', role=roles[0])
        root.set_password('rootpass')
        editor = User(login='editor', last_name='Морозов', first_name='Дмитрий',
                      middle_name='Сергеевич', role=roles[1])
        editor.set_password('editorpass')
        reader = User(login='reader', last_name='Зайцева', first_name='Елена',
                      middle_name='Олеговна', role=roles[2])
        reader.set_password('readerpass')
        db.session.add_all([root, editor, reader])

        books = [
            Book(name='Остров сокровищ', short_desc='Приключенческий роман о поиске пиратского клада.',
                 year=1883, publisher='Cassell', author='Роберт Стивенсон', pages=292,
                 genres=[genres[0]]),
            Book(name='Молчание ягнят', short_desc='Психологический триллер о маньяке и стажёре ФБР.',
                 year=1988, publisher="St. Martin's Press", author='Томас Харрис', pages=352,
                 genres=[genres[1]]),
            Book(name='Хождение по мукам', short_desc='Трилогия о судьбах людей в эпоху революции.',
                 year=1941, publisher='Художественная литература', author='Алексей Толстой', pages=896,
                 genres=[genres[2]]),
            Book(name='Стив Джобс', short_desc='Биография основателя Apple.',
                 year=2011, publisher='Simon & Schuster', author='Уолтер Айзексон', pages=656,
                 genres=[genres[3]]),
            Book(name='Хоббит', short_desc='Фэнтезийная повесть о путешествии Бильбо Бэггинса.',
                 year=1937, publisher='George Allen & Unwin', author='Джон Толкин', pages=310,
                 genres=[genres[4], genres[0]]),
            Book(name='Властелин колец', short_desc='Эпическое фэнтези о Кольце Всевластья.',
                 year=1954, publisher='George Allen & Unwin', author='Джон Толкин', pages=1178,
                 genres=[genres[4]]),
            Book(name='Граф Монте-Кристо', short_desc='Роман о мести и справедливости.',
                 year=1844, publisher='Журнал des Débats', author='Александр Дюма', pages=1276,
                 genres=[genres[0]]),
            Book(name='Три мушкетёра', short_desc='Приключения гасконца д’Артаньяна.',
                 year=1844, publisher='Le Siècle', author='Александр Дюма', pages=625,
                 genres=[genres[0]]),
            Book(name='Десять негритят', short_desc='Классический детективный триллер.',
                 year=1939, publisher='Collins Crime Club', author='Агата Кристи', pages=272,
                 genres=[genres[1]]),
            Book(name='Убийство в Восточном экспрессе', short_desc='Расследование Эркюля Пуаро.',
                 year=1934, publisher='Collins Crime Club', author='Агата Кристи', pages=256,
                 genres=[genres[1]]),
            Book(name='Война и мир', short_desc='Роман-эпопея об эпохе наполеоновских войн.',
                 year=1869, publisher='Русский вестник', author='Лев Толстой', pages=1225,
                 genres=[genres[2]]),
            Book(name='Анна Каренина', short_desc='Роман о любви и трагедии.',
                 year=1877, publisher='Русский вестник', author='Лев Толстой', pages=864,
                 genres=[genres[2]]),
            Book(name='Робинзон Крузо', short_desc='История о выживании на необитаемом острове.',
                 year=1719, publisher='William Taylor', author='Даниель Дефо', pages=320,
                 genres=[genres[0]]),
            Book(name='Стивен Хокинг. Жизнь', short_desc='Биография великого физика.',
                 year=2017, publisher='HarperCollins', author='Кристина Леррен', pages=400,
                 genres=[genres[3]]),
            Book(name='Гарри Поттер и философский камень', short_desc='Начало истории юного волшебника.',
                 year=1997, publisher='Bloomsbury', author='Джоан Роулинг', pages=223,
                 genres=[genres[4], genres[0]]),
        ]
        db.session.add_all(books)

        db.session.commit()
        print('База данных наполнена.')


if __name__ == '__main__':
    seed()