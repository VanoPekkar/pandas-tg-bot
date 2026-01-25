CURRICULUM = [
    {
        "title": "1. Архитектура Pandas",
        "description": "Структуры данных, BlockManager, Copy-on-Write, индексация.",
        "lessons": [
            {
                "title": "Series и DataFrame: глубокое погружение",
                "content": """<b>Series</b> — одномерный массив с метками (индексом). Под капотом это обёртка над NumPy array с дополнительными метаданными.

<code>s = pd.Series([1, 2, 3], index=['a', 'b', 'c'])
s.values  # numpy.ndarray
s.index   # Index(['a', 'b', 'c'])</code>

<b>DataFrame</b> — двумерная структура, состоящая из Series. Каждый столбец — отдельный Series с общим индексом.

<code>df = pd.DataFrame({
    'A': [1, 2, 3],
    'B': ['x', 'y', 'z']
})
type(df['A'])  # pandas.Series</code>

<b>Важные детали реализации:</b>
• Индекс — неизменяемый (immutable) для безопасности хеширования
• Один DataFrame может содержать столбцы разных типов
• Данные хранятся column-major (по столбцам), что оптимально для аналитических запросов

<b>Атрибуты для инспекции:</b>
<code>df.dtypes      # типы каждого столбца
df.shape       # (rows, cols)
df.columns     # имена столбцов
df.index       # метки строк</code>""",
                "quiz": {
                    "question": "Из чего состоит DataFrame?",
                    "options": ["Из списков Python", "Из словарей Python", "Из объектов Series", "Из кортежей"],
                    "correct_option_id": 2,
                    "explanation": "<code>DataFrame</code> — это коллекция <code>Series</code>, где каждый столбец является отдельным Series с общим индексом."
                }
            },
            {
                "title": "BlockManager — сердце Pandas",
                "content": """<b>BlockManager</b> — внутренняя структура, управляющая хранением данных DataFrame. Это один из ключей к пониманию производительности Pandas.

<b>Как это работает:</b>
• Данные одного типа группируются в непрерывные блоки памяти (numpy arrays)
• Каждый блок — это 2D-массив, где строки соответствуют столбцам одного типа
• При операциях Pandas работает с целыми блоками, а не с отдельными ячейками

<code># Визуализация блоков (внутренний API)
df._data.blocks
# (IntBlock: [col1, col2], FloatBlock: [col3])</code>

<b>Почему это важно для производительности:</b>

1️⃣ <b>Векторизация</b> — операции над блоком используют SIMD-инструкции CPU
2️⃣ <b>Cache locality</b> — данные одного типа лежат рядом в памяти
3️⃣ <b>Меньше накладных расходов</b> — один вызов NumPy вместо тысяч

<code># Плохо: столбцы разных типов чередуются
df = pd.DataFrame({
    'int1': [1], 'str1': ['a'],
    'int2': [2], 'str2': ['b']
})

# Лучше: группировка по типам
df = pd.DataFrame({
    'int1': [1], 'int2': [2],
    'str1': ['a'], 'str2': ['b']
})</code>

<b>Consolidation:</b>
Pandas автоматически объединяет фрагментированные блоки:
<code>df._consolidate_inplace()</code>""",
                "quiz": {
                    "question": "Почему BlockManager группирует данные по типам?",
                    "options": ["Для красоты кода", "Для ускорения векторизованных операций", "Для экономии имен переменных", "Это устаревший подход"],
                    "correct_option_id": 1,
                    "explanation": "Группировка по типам позволяет выполнять операции над целыми блоками через оптимизированные NumPy функции, минуя Python-интерпретатор."
                }
            },
            {
                "title": "Copy-on-Write (CoW) — революция Pandas 3.0",
                "content": """<b>Copy-on-Write (CoW)</b> — механизм ленивого копирования, ставший стандартом в Pandas 3.0. Это фундаментальное изменение поведения.

<b>Проблема до CoW:</b>
<code># Старое поведение — неопределённость!
df2 = df[df['A'] > 0]  # View или копия?
df2['B'] = 999  # Изменится ли df?
# SettingWithCopyWarning 😱</code>

<b>Как работает CoW:</b>
1. При создании среза данные НЕ копируются — создаётся view
2. Оба DataFrame ссылаются на одни данные
3. При попытке изменить любой из них — автоматически создаётся копия
4. Оригинал остаётся неизменным

<code># С CoW — предсказуемое поведение
df2 = df[df['A'] > 0]  # View (без копирования)
df2['B'] = 999  # Автоматическое копирование!
# df остаётся неизменным ✅</code>

<b>Преимущества:</b>
• ⚡ Экономия памяти — копия только при необходимости
• 🛡️ Безопасность — нет случайных мутаций
• 🚫 Прощай, SettingWithCopyWarning!

<b>Включение до Pandas 3.0:</b>
<code>pd.options.mode.copy_on_write = True</code>

<b>Детали реализации:</b>
Внутри Pandas отслеживает reference count для каждого блока данных. Копирование происходит только когда count > 1 и кто-то пытается изменить блок.""",
                "quiz": {
                    "question": "Когда CoW создает копию данных?",
                    "options": ["Сразу при создании среза", "При любом обращении к данным", "Только при попытке изменить данные", "Никогда не копирует"],
                    "correct_option_id": 2,
                    "explanation": "CoW откладывает копирование до момента мутации (изменения). Если вы только читаете данные, копия не создается."
                }
            },
            {
                "title": "Copy-on-Write — практические паттерны",
                "content": """<b>Практическое применение CoW в реальном коде:</b>

<b>До CoW — защитное копирование:</b>
<code># Старый стиль — .copy() везде "на всякий случай"
df_filtered = df[df['status'] == 'active'].copy()
df_filtered['processed'] = True</code>

<b>С CoW — чистый код:</b>
<code># Новый стиль — без лишних копий
df_filtered = df[df['status'] == 'active']
df_filtered['processed'] = True  # Копия создастся автоматически</code>

<b>Паттерн 1: Безопасная фильтрация</b>
<code>def process_subset(df, condition):
    subset = df.query(condition)
    subset['flag'] = True  # Безопасно — оригинал не изменится
    return subset</code>

<b>Паттерн 2: Цепочки без побочных эффектов</b>
<code>result = (df
    .query('amount > 100')
    .assign(category='high')  # assign() возвращает копию
    .groupby('region')
    .agg({'amount': 'sum'}))</code>

<b>⚠️ Когда копия всё же создаётся сразу:</b>
• <code>df.copy()</code> — явный вызов
• <code>df.copy(deep=False)</code> — shallow copy (только метаданные)

<b>Проверка поведения:</b>
<code># Проверить, включён ли CoW
pd.options.mode.copy_on_write  # True/False

# Проверить, разделяют ли память
np.shares_memory(df['A'].values, df2['A'].values)</code>""",
                "quiz": {
                    "question": "Что происходит с исходным DataFrame при изменении среза с включенным CoW?",
                    "options": ["Исходный DataFrame изменяется", "Выбрасывается ошибка", "Исходный DataFrame остается неизменным", "Оба DataFrame изменяются"],
                    "correct_option_id": 2,
                    "explanation": "CoW гарантирует, что изменение производного DataFrame никогда не затронет исходный — при мутации автоматически создается независимая копия."
                }
            },
            {
                "title": "Индексация: loc, iloc и подводные камни",
                "content": """<b>Три способа индексации и их различия:</b>

<b>1️⃣ df['col'] — доступ к столбцу</b>
<code>df['name']           # один столбец → Series
df[['name', 'age']]  # несколько → DataFrame</code>

<b>2️⃣ df.loc[row, col] — по меткам</b>
<code>df.loc[0, 'name']              # ячейка
df.loc[0:5, 'name']            # включая 5!
df.loc[0:5, ['name', 'age']]   # несколько столбцов
df.loc[df['age'] > 18, 'name'] # с условием</code>

<b>3️⃣ df.iloc[row, col] — по позициям</b>
<code>df.iloc[0, 0]     # первая ячейка
df.iloc[0:5, 0]   # НЕ включая 5 (как в Python)
df.iloc[:, 0:3]   # первые 3 столбца</code>

<b>⚠️ Подводные камни:</b>

<b>Chained indexing — ПЛОХО:</b>
<code># Может работать с копией!
df['A'][0] = 100  # ❌ Непредсказуемо
df[df['B'] > 0]['A'] = 100  # ❌ SettingWithCopyWarning

# Правильно:
df.loc[0, 'A'] = 100  # ✅
df.loc[df['B'] > 0, 'A'] = 100  # ✅</code>

<b>Разница loc vs iloc при срезах:</b>
<code>df = pd.DataFrame({'A': [1,2,3,4,5]}, index=[10,20,30,40,50])

df.loc[10:30]   # Строки с метками 10, 20, 30 (3 строки)
df.iloc[0:3]    # Позиции 0, 1, 2 (тоже 3 строки)
df.loc[10:30]   # ВКЛЮЧАЕТ конец!
df.iloc[0:3]    # НЕ включает конец!</code>

<b>Производительность:</b>
<code>.loc</code> и <code>.iloc</code> — O(1) для одиночного доступа, оптимизированы через хеш-таблицы.""",
                "quiz": {
                    "question": "Какой способ индексации предпочтительнее для изменения данных?",
                    "options": ["df['A'][0] = value", "df.loc[0, 'A'] = value", "df.iloc['A'] = value", "df[0]['A'] = value"],
                    "correct_option_id": 1,
                    "explanation": "<code>df.loc</code> обеспечивает прямой доступ без промежуточных объектов. Chained indexing может работать с копией, а не оригиналом."
                }
            }
        ]
    },
    {
        "title": "2. Оптимизация памяти",
        "description": "Downcasting, категории, chunking, мониторинг.",
        "lessons": [
            {
                "title": "Downcasting: экономия в 8 раз",
                "content": """<b>Проблема:</b> По умолчанию Pandas использует максимальные типы — <code>int64</code> и <code>float64</code> (по 8 байт каждый).

<b>Типы целых чисел и их диапазоны:</b>
<code>int8:   -128 до 127              (1 байт)
int16:  -32,768 до 32,767        (2 байта)
int32:  -2.1 млрд до 2.1 млрд    (4 байта)
int64:  ±9.2 квинтиллиона        (8 байт)</code>

<b>Пример экономии:</b>
Столбец возраста (0-120): <code>int64</code> → <code>int8</code> = экономия 87.5%!

<b>Автоматический downcast:</b>
<code># Для существующего столбца
df['age'] = pd.to_numeric(df['age'], downcast='integer')
df['price'] = pd.to_numeric(df['price'], downcast='float')

# При чтении CSV
df = pd.read_csv('file.csv', dtype={
    'age': 'int8',
    'count': 'int16',
    'price': 'float32'
})</code>

<b>Функция для автоматического downcast всего DataFrame:</b>
<code>def downcast_dtypes(df):
    for col in df.select_dtypes(include=['int64']).columns:
        df[col] = pd.to_numeric(df[col], downcast='integer')
    for col in df.select_dtypes(include=['float64']).columns:
        df[col] = pd.to_numeric(df[col], downcast='float')
    return df

# Использование
df = downcast_dtypes(df)
print(df.info(memory_usage='deep'))</code>

<b>⚠️ Предостережения:</b>
• Проверьте диапазон данных перед downcast
• <code>float32</code> теряет точность после 7 значащих цифр
• Для денежных расчётов может потребоваться <code>float64</code>""",
                "quiz": {
                    "question": "Во сколько раз int8 экономнее int64 по памяти?",
                    "options": ["В 2 раза", "В 4 раза", "В 8 раз", "Одинаково"],
                    "correct_option_id": 2,
                    "explanation": "<code>int64</code> занимает 8 байт, <code>int8</code> — 1 байт. Экономия памяти в 8 раз."
                }
            },
            {
                "title": "Категориальные типы: строки на диете",
                "content": """<b>Проблема:</b> Строки в Python — объекты, каждый занимает минимум 50+ байт плюс сами символы. При повторяющихся значениях это расточительство.

<b>Решение — category dtype:</b>
Pandas хранит уникальные значения один раз и использует целочисленные коды-ссылки.

<code># Без категорий: каждое "male"/"female" — отдельный объект
df['gender'].memory_usage(deep=True)  # 8 МБ

# С категориями: хранятся только коды
df['gender'] = df['gender'].astype('category')
df['gender'].memory_usage(deep=True)  # 100 КБ (-98%!)</code>

<b>Когда использовать:</b>
✅ Столбцы с повторяющимися строками (пол, статус, страна)
✅ Небольшое количество уникальных значений (<1000)
✅ Ускорение groupby и merge

<b>Когда НЕ использовать:</b>
❌ Много уникальных значений (email, ID)
❌ Постоянно добавляются новые категории
❌ Нужны строковые операции (slice, regex)

<b>Упорядоченные категории:</b>
<code>size_order = ['S', 'M', 'L', 'XL']
df['size'] = pd.Categorical(
    df['size'], 
    categories=size_order, 
    ordered=True
)

# Теперь работают сравнения!
df[df['size'] > 'M']  # L и XL</code>

<b>При чтении файла:</b>
<code>df = pd.read_csv('file.csv', dtype={
    'country': 'category',
    'status': 'category'
})</code>

<b>Проверка эффективности:</b>
<code># Правило большого пальца:
unique_ratio = df['col'].nunique() / len(df)
if unique_ratio < 0.5:
    print("Категория будет эффективна!")</code>""",
                "quiz": {
                    "question": "Когда категориальный тип НЕ дает преимуществ?",
                    "options": ["При малом количестве уникальных значений", "При большом количестве уникальных значений", "При числовых данных", "При работе с датами"],
                    "correct_option_id": 1,
                    "explanation": "Если почти все значения уникальны (например, ID), категориальный тип не экономит память."
                }
            },
            {
                "title": "Эффективная загрузка CSV",
                "content": """<b>Большинство оптимизаций применяются при загрузке!</b>

<b>Базовые оптимизации:</b>
<code>df = pd.read_csv('large.csv',
    # Загружать только нужные столбцы
    usecols=['id', 'date', 'amount', 'category'],
    
    # Указать типы сразу
    dtype={
        'id': 'int32',
        'amount': 'float32',
        'category': 'category'
    },
    
    # Парсить даты
    parse_dates=['date'],
    
    # Индекс для быстрого доступа
    index_col='id'
)</code>

<b>Для очень больших файлов:</b>
<code># Пропустить начальные строки (заголовки отчётов)
skiprows=10,

# Ограничить количество строк
nrows=1_000_000,

# Указать разделитель и кодировку
sep=';',
encoding='utf-8'</code>

<b>Сравнение форматов файлов:</b>
<code># CSV — медленно, много памяти
%time df = pd.read_csv('data.csv')        # 45 сек

# Parquet — быстро, компактно
%time df = pd.read_parquet('data.parquet') # 3 сек

# Feather — очень быстро для временного хранения
%time df = pd.read_feather('data.feather') # 1 сек</code>

<b>Бенчмарк размера файлов:</b>
<code>CSV:     1000 МБ (100%)
Parquet:  150 МБ (15%)
Feather:  250 МБ (25%)</code>

<b>Конвертация для последующих загрузок:</b>
<code># Один раз сконвертировать
df = pd.read_csv('huge.csv', ...)
df.to_parquet('huge.parquet')

# Потом всегда загружать быстро
df = pd.read_parquet('huge.parquet')</code>""",
                "quiz": {
                    "question": "Что эффективнее для памяти при загрузке большого CSV?",
                    "options": ["Загрузить всё, потом удалить лишнее", "Указать usecols и dtype при чтении", "Использовать только read_csv без параметров", "Загружать по одной строке"],
                    "correct_option_id": 1,
                    "explanation": "Указание <code>usecols</code> и <code>dtype</code> при чтении позволяет не выделять память под ненужные данные."
                }
            },
            {
                "title": "Chunking: файлы больше RAM",
                "content": """<b>Проблема:</b> Файл 50 ГБ, RAM 16 ГБ. Как обработать?

<b>Решение — итератор чанков:</b>
<code>chunks = pd.read_csv('huge.csv', chunksize=500_000)

results = []
for chunk in chunks:
    # Обработка каждой части
    processed = chunk.groupby('category').sum()
    results.append(processed)

# Объединение результатов
final = pd.concat(results).groupby(level=0).sum()</code>

<b>Паттерн: фильтрация большого файла</b>
<code>def filter_chunks(filepath, condition_col, condition_val):
    chunks = pd.read_csv(filepath, chunksize=100_000)
    filtered = []
    
    for chunk in chunks:
        mask = chunk[condition_col] == condition_val
        filtered.append(chunk[mask])
    
    return pd.concat(filtered, ignore_index=True)

# Получить только активных пользователей из файла 50 ГБ
active_users = filter_chunks('users.csv', 'status', 'active')</code>

<b>Паттерн: агрегация без загрузки всего файла</b>
<code>def chunked_groupby_sum(filepath, groupby_col, sum_col):
    chunks = pd.read_csv(filepath, chunksize=100_000)
    aggregated = None
    
    for chunk in chunks:
        chunk_agg = chunk.groupby(groupby_col)[sum_col].sum()
        if aggregated is None:
            aggregated = chunk_agg
        else:
            aggregated = aggregated.add(chunk_agg, fill_value=0)
    
    return aggregated</code>

<b>Оптимальный размер чанка:</b>
<code># Эмпирическое правило:
# chunksize = RAM / (размер_строки * 10)

# Для 16 ГБ RAM и строки ~1 КБ:
chunksize = 16_000_000_000 // (1000 * 10)  # ~1.6 млн строк</code>

<b>Прогресс-бар с tqdm:</b>
<code>from tqdm import tqdm

chunks = pd.read_csv('huge.csv', chunksize=100_000)
total = sum(1 for _ in open('huge.csv')) // 100_000

for chunk in tqdm(chunks, total=total):
    process(chunk)</code>""",
                "quiz": {
                    "question": "Что делает параметр chunksize в read_csv?",
                    "options": ["Ограничивает размер файла", "Возвращает итератор по частям DataFrame", "Сжимает данные", "Ускоряет чтение в 10 раз"],
                    "correct_option_id": 1,
                    "explanation": "<code>chunksize</code> возвращает итератор, выдающий DataFrame указанного размера. Это позволяет обрабатывать файлы любого размера."
                }
            },
            {
                "title": "Мониторинг памяти и GC",
                "content": """<b>Измерение реального потребления памяти:</b>

<code># Общий размер DataFrame
df.info(memory_usage='deep')

# По столбцам (в байтах)
df.memory_usage(deep=True)

# Человекочитаемый формат
def sizeof_fmt(num):
    for unit in ['B','KB','MB','GB']:
        if abs(num) < 1024:
            return f"{num:.1f} {unit}"
        num /= 1024
    return f"{num:.1f} TB"

for col in df.columns:
    size = df[col].memory_usage(deep=True)
    print(f"{col}: {sizeof_fmt(size)}")</code>

<b>⚠️ Почему <code>sys.getsizeof()</code> врёт:</b>
<code>import sys
sys.getsizeof(df)  # ~200 байт — НЕПРАВИЛЬНО!
# Показывает только размер объекта-обёртки, не данных

df.memory_usage(deep=True).sum()  # 500 МБ — правильно</code>

<b>Освобождение памяти:</b>
<code>import gc

# Удалить ненужные переменные
del df_temp, df_intermediate

# Запустить сборщик мусора
gc.collect()

# Проверить освобождение
import psutil
print(f"RAM: {psutil.virtual_memory().percent}%")</code>

<b>Мониторинг в реальном времени:</b>
<code>from memory_profiler import profile

@profile
def process_data():
    df = pd.read_csv('data.csv')  # +500 MB
    df_filtered = df[df['x'] > 0]  # +250 MB
    del df  # -500 MB
    gc.collect()
    return df_filtered</code>

<b>Практика: найти "жирные" столбцы</b>
<code>memory = df.memory_usage(deep=True).sort_values(ascending=False)
print("Топ потребители памяти:")
print(memory.head(10))

# Часто это object-столбцы (строки)
# → кандидаты на категоризацию</code>""",
                "quiz": {
                    "question": "Почему memory_usage(deep=True) важен для строковых столбцов?",
                    "options": ["Строки не занимают память", "Без deep=True показывается только размер указателей", "deep=True сжимает строки", "Это устаревший параметр"],
                    "correct_option_id": 1,
                    "explanation": "Без <code>deep=True</code> Pandas показывает только размер указателей на объекты, а не реальный размер строк."
                }
            }
        ]
    },
    {
        "title": "3. Векторизация",
        "description": "Почему циклы медленны, оптимизация apply и groupby.",
        "lessons": [
            {
                "title": "Почему циклы — главный враг",
                "content": """<b>Pandas построен на NumPy, который работает с массивами целиком на уровне C.</b> Каждый Python-цикл — это тысячи переключений между C и Python.

<b>Бенчмарк (1 млн строк):</b>
<code># ❌ ПЛОХО: iterrows — 45 секунд
for idx, row in df.iterrows():
    df.loc[idx, 'C'] = row['A'] + row['B']

# ⚠️ ЛУЧШЕ: itertuples — 4 секунды
for row in df.itertuples():
    df.loc[row.Index, 'C'] = row.A + row.B

# ✅ ИДЕАЛЬНО: векторизация — 0.01 секунды
df['C'] = df['A'] + df['B']</code>

<b>Почему iterrows() так медленный:</b>
1. Создаёт новый Series для каждой строки
2. Копирует данные из C в Python
3. Type checking на каждой итерации
4. Огромные накладные расходы интерпретатора

<b>itertuples() быстрее, но всё равно плохо:</b>
<code># Возвращает namedtuple — меньше накладных расходов
for row in df.itertuples(index=False, name=None):
    # row — обычный tuple, быстрый доступ
    a, b = row[0], row[1]</code>

<b>Когда цикл неизбежен:</b>
• Рекурсивные вычисления (каждая строка зависит от предыдущей)
• Сложная бизнес-логика с внешними API-вызовами
• Но даже тогда — ищите способы минимизировать!

<b>Правило:</b>
<code>if "for" in your_code and "df" in your_code:
    print("🚨 Ищи векторизованную альтернативу!")</code>""",
                "quiz": {
                    "question": "Что быстрее для обработки 1 млн строк?",
                    "options": ["for row in df.iterrows()", "for row in df.itertuples()", "df['result'] = df['A'] + df['B']", "Все одинаково"],
                    "correct_option_id": 2,
                    "explanation": "Векторизованная операция работает на уровне C/NumPy, обрабатывая весь массив за один вызов."
                }
            },
            {
                "title": "Арсенал векторизованных операций",
                "content": """<b>Математика:</b>
<code>df['total'] = df['price'] * df['quantity']
df['discount'] = df['price'] * 0.1
df['tax'] = df['total'] * 1.2</code>

<b>Строки (через .str accessor):</b>
<code>df['name_upper'] = df['name'].str.upper()
df['first_char'] = df['name'].str[0]
df['word_count'] = df['text'].str.split().str.len()
df['has_email'] = df['contact'].str.contains('@')</code>

<b>Даты (через .dt accessor):</b>
<code>df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month
df['weekday'] = df['date'].dt.day_name()
df['is_weekend'] = df['date'].dt.dayofweek >= 5</code>

<b>Условия с np.where:</b>
<code>import numpy as np

# Простое условие
df['status'] = np.where(df['age'] >= 18, 'adult', 'minor')

# Множественные условия с np.select
conditions = [
    df['score'] >= 90,
    df['score'] >= 70,
    df['score'] >= 50
]
choices = ['A', 'B', 'C']
df['grade'] = np.select(conditions, choices, default='F')</code>

<b>Сравнение с apply:</b>
<code># ❌ apply — 10 секунд
df['grade'] = df['score'].apply(
    lambda x: 'A' if x >= 90 else 'B' if x >= 70 else 'C'
)

# ✅ np.select — 0.01 секунды
df['grade'] = np.select(conditions, choices, default='C')</code>

<b>Операции между столбцами:</b>
<code>df['diff'] = df['A'] - df['B']
df['ratio'] = df['A'] / df['B'].replace(0, np.nan)
df['max_ab'] = df[['A', 'B']].max(axis=1)
df['any_null'] = df[['A', 'B', 'C']].isna().any(axis=1)</code>""",
                "quiz": {
                    "question": "Как векторизованно создать столбец 'is_adult' на основе возраста?",
                    "options": ["for + if/else", "df['is_adult'] = df['age'].apply(lambda x: x >= 18)", "df['is_adult'] = df['age'] >= 18", "Невозможно без цикла"],
                    "correct_option_id": 2,
                    "explanation": "Сравнение <code>df['age'] &gt;= 18</code> возвращает булев Series мгновенно. Это в десятки раз быстрее apply."
                }
            },
            {
                "title": "apply() — последнее средство",
                "content": """<b>apply() — не векторизация!</b> Это удобная обёртка над Python-циклом.

<b>Когда apply() приемлем:</b>
<code># Сложная бизнес-логика без векторизованного аналога
def complex_calc(row):
    if row['type'] == 'A':
        return row['value'] * get_rate(row['region'])
    elif row['type'] == 'B':
        return calculate_special(row['value'], row['date'])
    return row['value']

df['result'] = df.apply(complex_calc, axis=1)</code>

<b>Ускорение apply:</b>
<code># 1. Используйте raw=True для числовых данных
df['sum'] = df[['A', 'B', 'C']].apply(sum, axis=1, raw=True)
# raw=True передаёт numpy array вместо Series — быстрее

# 2. Swifter — автопараллелизация
import swifter
df['result'] = df['col'].swifter.apply(my_func)

# 3. Numba для числовых функций
from numba import jit

@jit(nopython=True)
def fast_func(a, b):
    return a ** 2 + b ** 2

df['result'] = fast_func(df['A'].values, df['B'].values)</code>

<b>map() — быстрая альтернатива для Series:</b>
<code># Замена по словарю — очень быстро
status_map = {'A': 'Active', 'I': 'Inactive', 'P': 'Pending'}
df['status_full'] = df['status'].map(status_map)

# Сравнение скорости (1 млн строк):
# apply(lambda x: status_map.get(x)) — 2 сек
# map(status_map) — 0.05 сек</code>

<b>Когда искать альтернативу apply:</b>
<code>❌ df['y'] = df['x'].apply(lambda x: x * 2)
✅ df['y'] = df['x'] * 2

❌ df['y'] = df['x'].apply(lambda x: x.upper())
✅ df['y'] = df['x'].str.upper()

❌ df['y'] = df['x'].apply(lambda x: x in valid_set)
✅ df['y'] = df['x'].isin(valid_set)</code>""",
                "quiz": {
                    "question": "Когда apply() оправдан?",
                    "options": ["Всегда, это универсальный метод", "Когда нужна сложная логика без векторизованного аналога", "Для простых математических операций", "apply() устарел"],
                    "correct_option_id": 1,
                    "explanation": "<code>apply()</code> — последнее средство. Используйте его только для сложной бизнес-логики."
                }
            },
            {
                "title": "groupby: правильное использование",
                "content": """<b>groupby() — ленивая операция.</b> Вычисления происходят только при вызове агрегирующей функции.

<code># Создание объекта группировки (мгновенно)
grouped = df.groupby('category')

# Вычисление (здесь происходит работа)
result = grouped['value'].sum()</code>

<b>Встроенные агрегации — оптимизированы на C:</b>
<code>df.groupby('cat')['val'].sum()
df.groupby('cat')['val'].mean()
df.groupby('cat')['val'].count()
df.groupby('cat')['val'].min()
df.groupby('cat')['val'].max()
df.groupby('cat')['val'].std()
df.groupby('cat')['val'].first()
df.groupby('cat')['val'].last()</code>

<b>Множественная агрегация:</b>
<code>df.groupby('category').agg({
    'price': ['sum', 'mean', 'max'],
    'quantity': 'sum',
    'date': 'max'
})

# Или с именованием результатов
df.groupby('category').agg(
    total_price=('price', 'sum'),
    avg_price=('price', 'mean'),
    max_date=('date', 'max')
)</code>

<b>❌ apply внутри groupby — медленно:</b>
<code># ПЛОХО — Python-функция для каждой группы
df.groupby('cat')['val'].apply(lambda x: x.sum())

# ХОРОШО — C-оптимизированная функция
df.groupby('cat')['val'].sum()</code>

<b>Группировка по нескольким столбцам:</b>
<code>df.groupby(['region', 'product'])['sales'].sum()

# Reset index для плоского DataFrame
df.groupby(['region', 'product'])['sales'].sum().reset_index()</code>

<b>Оптимизации:</b>
<code># sort=False — не сортировать группы (быстрее)
df.groupby('cat', sort=False)['val'].sum()

# observed=True для категориальных (пропустить пустые)
df.groupby('cat', observed=True)['val'].sum()</code>""",
                "quiz": {
                    "question": "Что эффективнее для суммы по группам?",
                    "options": ["df.groupby('A').apply(lambda x: x['B'].sum())", "df.groupby('A')['B'].sum()", "for group in df.groupby('A'): sum(...)", "Все одинаково"],
                    "correct_option_id": 1,
                    "explanation": "Встроенный <code>.sum()</code> оптимизирован на C-уровне и работает без накладных расходов Python."
                }
            },
            {
                "title": "transform и pipe — мощные паттерны",
                "content": """<b>transform() — агрегация с сохранением размера</b>

<code># Проблема: добавить среднее группы к каждой строке
# ПЛОХО: сложный merge
means = df.groupby('cat')['val'].mean()
df = df.merge(means, on='cat', suffixes=('', '_mean'))

# ХОРОШО: transform
df['cat_mean'] = df.groupby('cat')['val'].transform('mean')</code>

<b>Применения transform:</b>
<code># Нормализация внутри групп (z-score)
df['normalized'] = df.groupby('cat')['val'].transform(
    lambda x: (x - x.mean()) / x.std()
)

# Процент от суммы группы
df['pct_of_cat'] = df['val'] / df.groupby('cat')['val'].transform('sum')

# Ранг внутри группы
df['rank_in_cat'] = df.groupby('cat')['val'].transform('rank')

# Фильтрация по статистике группы
df_filtered = df[df.groupby('cat')['val'].transform('count') >= 10]</code>

<b>pipe() — читаемые цепочки</b>

<code>def clean_data(df):
    return df.dropna().drop_duplicates()

def add_features(df):
    df['total'] = df['price'] * df['qty']
    return df

def filter_outliers(df, col, n_std=3):
    mean, std = df[col].mean(), df[col].std()
    return df[df[col].between(mean - n_std*std, mean + n_std*std)]

# Читаемый pipeline
result = (df
    .pipe(clean_data)
    .pipe(add_features)
    .pipe(filter_outliers, col='total', n_std=2)
    .groupby('category')
    .agg({'total': 'sum'})
)</code>

<b>pipe() для отладки:</b>
<code>def log_shape(df, step_name):
    print(f"{step_name}: {df.shape}")
    return df

result = (df
    .pipe(log_shape, "start")
    .query('amount > 0')
    .pipe(log_shape, "after filter")
    .groupby('cat').sum()
    .pipe(log_shape, "after groupby")
)</code>""",
                "quiz": {
                    "question": "Для чего используется groupby().transform()?",
                    "options": ["Для агрегации в одну строку", "Для получения результата размером с исходный DataFrame", "Для изменения структуры данных", "Для удаления групп"],
                    "correct_option_id": 1,
                    "explanation": "<code>transform</code> возвращает Series того же размера. Например, добавит среднее группы к каждой строке."
                }
            }
        ]
    },
    {
        "title": "4. Сложные операции",
        "description": "Merge, join, reshape, временные ряды.",
        "lessons": [
            {
                "title": "merge — соединение таблиц",
                "content": """<b>merge() — аналог SQL JOIN, основной инструмент соединения.</b>

<code># Базовый inner join
result = pd.merge(orders, customers, on='customer_id')

# Эквивалентно
result = orders.merge(customers, on='customer_id')</code>

<b>Типы соединений (how=):</b>
<code># inner — только совпадающие (по умолчанию)
pd.merge(df1, df2, on='id', how='inner')

# left — все из левой + совпадения из правой
pd.merge(df1, df2, on='id', how='left')

# right — все из правой + совпадения из левой
pd.merge(df1, df2, on='id', how='right')

# outer — все записи из обеих таблиц
pd.merge(df1, df2, on='id', how='outer')</code>

<b>Разные имена ключей:</b>
<code>pd.merge(orders, customers, 
         left_on='cust_id', 
         right_on='customer_id')</code>

<b>Несколько ключей:</b>
<code>pd.merge(df1, df2, on=['year', 'month', 'product_id'])</code>

<b>Оптимизация merge для больших таблиц:</b>
<code># 1. Приведите ключи к одному типу
df1['id'] = df1['id'].astype('int32')
df2['id'] = df2['id'].astype('int32')

# 2. Используйте category для строковых ключей
df1['region'] = df1['region'].astype('category')
df2['region'] = df2['region'].astype('category')

# 3. Выбирайте только нужные столбцы ДО merge
df1_slim = df1[['id', 'value1']]
df2_slim = df2[['id', 'value2']]
result = pd.merge(df1_slim, df2_slim, on='id')

# 4. Сортировка может ускорить merge
df1_sorted = df1.sort_values('id')
df2_sorted = df2.sort_values('id')</code>

<b>Индикатор источника строки:</b>
<code>result = pd.merge(df1, df2, on='id', 
                  how='outer', 
                  indicator=True)
# _merge: left_only, right_only, both</code>""",
                "quiz": {
                    "question": "Почему category-ключи ускоряют merge?",
                    "options": ["Меньше памяти", "Сравнение целых чисел быстрее сравнения строк", "category автоматически сортирует", "Это миф"],
                    "correct_option_id": 1,
                    "explanation": "<code>category</code> хранит строки как целочисленные коды. При merge сравниваются числа — это на порядок быстрее."
                }
            },
            {
                "title": "join vs merge vs concat",
                "content": """<b>Три инструмента объединения — каждый для своих задач:</b>

<b>merge() — универсальный, по столбцам:</b>
<code># Любые столбцы, любые таблицы
pd.merge(orders, products, on='product_id')</code>

<b>join() — по индексу, быстрее:</b>
<code># Требует индекс в правом DataFrame
customers_indexed = customers.set_index('customer_id')
result = orders.join(customers_indexed, on='customer_id')

# Или если индекс у обоих
df1.set_index('id').join(df2.set_index('id'))</code>

<b>concat() — склейка по оси:</b>
<code># Вертикально (добавить строки)
all_months = pd.concat([jan_df, feb_df, mar_df], ignore_index=True)

# Горизонтально (добавить столбцы)
combined = pd.concat([df1, df2], axis=1)</code>

<b>Когда что использовать:</b>

<code>┌─────────────┬──────────────────────────────────┐
│ Задача      │ Инструмент                       │
├─────────────┼──────────────────────────────────┤
│ SQL-like    │ merge()                          │
│ join        │                                  │
├─────────────┼──────────────────────────────────┤
│ По индексу  │ join() — быстрее merge!          │
├─────────────┼──────────────────────────────────┤
│ Объединить  │ concat([df1, df2, df3])          │
│ одинаковые  │                                  │
├─────────────┼──────────────────────────────────┤
│ Добавить    │ concat([df1, df2], axis=1)       │
│ столбцы     │                                  │
└─────────────┴──────────────────────────────────┘</code>

<b>Частая ошибка с concat:</b>
<code># ❌ append в цикле — O(n²)
result = pd.DataFrame()
for file in files:
    result = pd.concat([result, pd.read_csv(file)])

# ✅ Собрать список, потом concat — O(n)
dfs = [pd.read_csv(file) for file in files]
result = pd.concat(dfs, ignore_index=True)</code>""",
                "quiz": {
                    "question": "Когда join() эффективнее merge()?",
                    "options": ["Всегда", "При соединении по индексу", "При соединении по столбцам", "Никогда, merge универсальнее"],
                    "correct_option_id": 1,
                    "explanation": "<code>join()</code> оптимизирован для работы с индексами. Если ключ — индекс обоих DataFrame, join() будет быстрее."
                }
            },
            {
                "title": "Reshape: pivot, melt, stack",
                "content": """<b>Преобразование формата данных — ключевой навык.</b>

<b>Wide → Long (melt):</b>
<code># Исходный (wide):
# name  | Jan | Feb | Mar
# Alice | 100 | 150 | 200
# Bob   | 80  | 90  | 110

df_long = df.melt(
    id_vars=['name'],
    value_vars=['Jan', 'Feb', 'Mar'],
    var_name='month',
    value_name='sales'
)

# Результат (long):
# name  | month | sales
# Alice | Jan   | 100
# Alice | Feb   | 150
# ...</code>

<b>Long → Wide (pivot / pivot_table):</b>
<code># Обратное преобразование
df_wide = df_long.pivot(
    index='name', 
    columns='month', 
    values='sales'
)

# pivot_table для агрегации дубликатов
df_wide = df_long.pivot_table(
    index='name',
    columns='month',
    values='sales',
    aggfunc='sum'  # если есть дубликаты
)</code>

<b>stack / unstack для MultiIndex:</b>
<code># unstack — превращает уровень индекса в столбцы
df.groupby(['region', 'product']).sum().unstack('product')

# stack — обратно, столбцы в индекс
df_wide.stack()</code>

<b>crosstab — частотные таблицы:</b>
<code># Сколько заказов по регионам и категориям
pd.crosstab(df['region'], df['category'])

# С нормализацией
pd.crosstab(df['region'], df['category'], normalize='index')
# Доля каждой категории внутри региона</code>

<b>Выбор формата:</b>
<code>Long формат лучше для:
✅ groupby и агрегации
✅ Визуализации (seaborn, plotly)
✅ Machine Learning

Wide формат лучше для:
✅ Читаемости отчётов
✅ Корреляций между столбцами
✅ Временных рядов</code>""",
                "quiz": {
                    "question": "Какой метод превращает столбцы в строки (wide to long)?",
                    "options": ["pivot()", "pivot_table()", "melt()", "transpose()"],
                    "correct_option_id": 2,
                    "explanation": "<code>melt()</code> 'расплавляет' DataFrame: столбцы становятся значениями в новом столбце."
                }
            },
            {
                "title": "Временные ряды: DatetimeIndex",
                "content": """<b>DatetimeIndex — основа работы с временными рядами.</b>

<b>Создание DatetimeIndex:</b>
<code># Из строки
df['date'] = pd.to_datetime(df['date_str'])

# Указание формата (быстрее!)
df['date'] = pd.to_datetime(df['date_str'], format='%Y-%m-%d')

# Установка как индекса
df = df.set_index('date')
df.index  # DatetimeIndex</code>

<b>Удобные срезы по датам:</b>
<code># По году
df['2024']

# По месяцу
df['2024-03']

# Диапазон (включая концы!)
df['2024-01':'2024-06']

# Конкретный день
df['2024-03-15']</code>

<b>Атрибуты даты:</b>
<code>df['year'] = df.index.year
df['month'] = df.index.month
df['day'] = df.index.day
df['weekday'] = df.index.dayofweek  # 0=Mon, 6=Sun
df['is_weekend'] = df.index.dayofweek >= 5
df['quarter'] = df.index.quarter
df['week'] = df.index.isocalendar().week</code>

<b>Генерация дат:</b>
<code># Диапазон дат
dates = pd.date_range('2024-01-01', '2024-12-31', freq='D')

# Бизнес-дни
bdays = pd.bdate_range('2024-01-01', '2024-12-31')

# Первый день каждого месяца
months = pd.date_range('2024-01-01', '2024-12-31', freq='MS')</code>

<b>Частые операции:</b>
<code># Сдвиг на N периодов
df['prev_value'] = df['value'].shift(1)
df['next_value'] = df['value'].shift(-1)

# Изменение за период
df['daily_change'] = df['value'].diff()
df['pct_change'] = df['value'].pct_change()

# Заполнение пропущенных дат
df = df.asfreq('D', method='ffill')  # forward fill</code>""",
                "quiz": {
                    "question": "Что позволяет делать DatetimeIndex?",
                    "options": ["Только хранить даты", "Срезы по датам и временную агрегацию", "Ускоряет все операции в 10 раз", "Только сортировку"],
                    "correct_option_id": 1,
                    "explanation": "<code>DatetimeIndex</code> позволяет делать срезы по датам, использовать <code>resample()</code> и <code>rolling()</code>."
                }
            },
            {
                "title": "resample и rolling",
                "content": """<b>resample() — группировка по временным интервалам</b>

<code># Ежедневные данные → понедельные
df.resample('W').sum()

# Часовые → дневные
df.resample('D').mean()

# Частые периоды:
# 'D' — день, 'W' — неделя, 'M' — месяц
# 'Q' — квартал, 'Y' — год
# 'H' — час, 'T'/'min' — минута</code>

<b>Множественная агрегация:</b>
<code>df.resample('M').agg({
    'price': ['mean', 'max', 'min'],
    'volume': 'sum',
    'orders': 'count'
})</code>

<b>rolling() — скользящее окно</b>

<code># Скользящее среднее за 7 дней
df['ma_7'] = df['value'].rolling(window=7).mean()

# Скользящая сумма
df['sum_30'] = df['value'].rolling(window=30).sum()

# Стандартное отклонение за окно
df['std_14'] = df['value'].rolling(window=14).std()</code>

<b>Параметры rolling:</b>
<code># min_periods — минимум значений для расчёта
df['ma'] = df['value'].rolling(7, min_periods=1).mean()

# center — центрировать окно
df['ma_centered'] = df['value'].rolling(7, center=True).mean()

# По времени вместо количества строк
df['ma_7d'] = df['value'].rolling('7D').mean()</code>

<b>expanding() — накопительное окно</b>
<code># Кумулятивное среднее (от начала до текущей точки)
df['cumulative_mean'] = df['value'].expanding().mean()

# Максимум за всё время
df['all_time_high'] = df['value'].expanding().max()</code>

<b>Комбинирование:</b>
<code># Bollinger Bands
df['ma_20'] = df['close'].rolling(20).mean()
df['std_20'] = df['close'].rolling(20).std()
df['upper_band'] = df['ma_20'] + 2 * df['std_20']
df['lower_band'] = df['ma_20'] - 2 * df['std_20']</code>""",
                "quiz": {
                    "question": "Как посчитать среднее за каждый месяц?",
                    "options": ["df.groupby(df.index.month).mean()", "df.resample('M').mean()", "df.rolling('M').mean()", "df.pivot_table(columns='month')"],
                    "correct_option_id": 1,
                    "explanation": "<code>resample('M').mean()</code> группирует данные по месяцам и вычисляет среднее."
                }
            }
        ]
    },
    {
        "title": "5. Best Practices",
        "description": "Method chaining, query/eval, антипаттерны.",
        "lessons": [
            {
                "title": "Method Chaining — читаемый код",
                "content": """<b>Method chaining — декларативный стиль, где данные "протекают" через цепочку преобразований.</b>

<b>❌ Императивный стиль (много переменных):</b>
<code>df_filtered = df[df['age'] > 18]
df_with_status = df_filtered.copy()
df_with_status['status'] = 'adult'
df_grouped = df_with_status.groupby('city')
result = df_grouped.agg({'income': 'mean'})</code>

<b>✅ Method chaining:</b>
<code>result = (df
    .query('age > 18')
    .assign(status='adult')
    .groupby('city')
    .agg({'income': 'mean'})
)</code>

<b>Ключевые методы для chaining:</b>
<code>.query()    — фильтрация
.assign()   — добавление/изменение столбцов
.rename()   — переименование
.drop()     — удаление
.sort_values()  — сортировка
.reset_index()  — сброс индекса
.pipe()     — кастомные функции</code>

<b>assign() — добавление столбцов в цепочке:</b>
<code>df = (df
    .assign(
        full_name=lambda x: x['first'] + ' ' + x['last'],
        age_group=lambda x: pd.cut(x['age'], bins=[0,18,65,100]),
        is_active=True
    )
)</code>

<b>Форматирование для читаемости:</b>
<code># Каждый метод на отдельной строке
# Скобки позволяют разбивать на строки без \\
result = (
    df
    .query('status == "active"')
    .groupby('department')
    .agg(
        total_sales=('sales', 'sum'),
        avg_sales=('sales', 'mean'),
        employee_count=('id', 'nunique')
    )
    .sort_values('total_sales', ascending=False)
    .head(10)
)</code>

<b>Преимущества:</b>
✅ Читается как последовательность шагов
✅ Нет промежуточных переменных
✅ Легко добавить/удалить шаг
✅ Меньше ошибок (нет путаницы с именами)""",
                "quiz": {
                    "question": "В чем главное преимущество method chaining?",
                    "options": ["Код работает быстрее", "Меньше промежуточных переменных, читаемый поток данных", "Это обязательный стиль в Pandas", "Экономия памяти"],
                    "correct_option_id": 1,
                    "explanation": "Method chaining позволяет читать код как последовательность трансформаций данных."
                }
            },
            {
                "title": "query() — SQL в Pandas",
                "content": """<b>query() — читаемая альтернатива булевой индексации.</b>

<b>Стандартная фильтрация vs query:</b>
<code># ❌ Много скобок и &
df[(df['age'] > 18) & (df['city'] == 'Moscow') & (df['status'] == 'active')]

# ✅ Читаемо как SQL
df.query('age > 18 and city == "Moscow" and status == "active"')</code>

<b>Синтаксис:</b>
<code># Сравнения
df.query('age >= 18')
df.query('name != "Unknown"')

# Логические операторы
df.query('age > 18 and age < 65')
df.query('city == "Moscow" or city == "SPb"')
df.query('not (status == "deleted")')

# in для списков
df.query('city in ["Moscow", "SPb", "Kazan"]')
df.query('status not in ["deleted", "banned"]')</code>

<b>Переменные Python через @:</b>
<code>min_age = 18
cities = ['Moscow', 'SPb']

df.query('age >= @min_age')
df.query('city in @cities')

# Даже сложные выражения
threshold = df['value'].mean()
df.query('value > @threshold')</code>

<b>Работа с индексом:</b>
<code>df.query('index > 100')
df.query('index in @selected_ids')</code>

<b>Особые случаи:</b>
<code># Столбцы с пробелами — backticks
df.query('`user name` == "John"')

# Столбцы-даты
df.query('date > "2024-01-01"')

# NaN значения
df.query('value.notna()')
df.query('value.isna()')</code>

<b>Когда query() лучше:</b>
✅ Сложные условия с and/or
✅ Внешние переменные
✅ Код должен быть читаемым

<b>Когда булева индексация лучше:</b>
✅ Простые условия
✅ Нужна производительность на малых данных
✅ Динамические имена столбцов""",
                "quiz": {
                    "question": "Как использовать внешнюю переменную в query()?",
                    "options": ["query('age > ' + str(min_age))", "query('age > {min_age}')", "query('age > @min_age')", "Невозможно"],
                    "correct_option_id": 2,
                    "explanation": "Префикс <code>@</code> позволяет обращаться к переменным Python из выражения query()."
                }
            },
            {
                "title": "eval() — быстрые вычисления",
                "content": """<b>eval() выполняет выражения без создания промежуточных массивов.</b>

<b>Базовое использование:</b>
<code># Создание нового столбца
df.eval('C = A + B')

# Вычисление без изменения df
df.eval('A + B * 2')

# inplace=True для изменения df
df.eval('C = A + B', inplace=True)</code>

<b>Почему это быстрее?</b>
<code># Обычный способ:
df['C'] = df['A'] + df['B'] * df['D'] / df['E']
# Создаёт 4 промежуточных массива!

# eval():
df.eval('C = A + B * D / E')
# Один проход, без промежуточных массивов</code>

<b>Выигрыш на больших данных:</b>
<code># 10 млн строк, сложное выражение
%timeit df['C'] = df['A'] + df['B'] * df['D']  # 120 мс
%timeit df.eval('C = A + B * D')                # 45 мс
# 2.5x быстрее!</code>

<b>Множественные выражения:</b>
<code>df.eval('''
    total = price * quantity
    tax = total * 0.2
    final = total + tax
''')</code>

<b>С переменными Python:</b>
<code>tax_rate = 0.2
df.eval('tax = price * @tax_rate')</code>

<b>pd.eval() — глобальная функция:</b>
<code># Для операций между DataFrame
result = pd.eval('df1 + df2 * df3')</code>

<b>Ограничения eval:</b>
❌ Не работает со строковыми операциями
❌ Не все функции доступны (только +, -, *, /, **, %, //, &, |, ~)
❌ Нет методов (.str, .dt)

<b>Когда использовать:</b>
✅ Много арифметических операций
✅ Большие DataFrame (>100k строк)
✅ Цепочка вычислений""",
                "quiz": {
                    "question": "Когда eval() дает выигрыш в производительности?",
                    "options": ["На маленьких DataFrame", "На больших DataFrame со сложными выражениями", "Всегда одинаково", "Только для строковых данных"],
                    "correct_option_id": 1,
                    "explanation": "<code>eval()</code> использует numexpr, который оптимизирует вычисления для больших массивов."
                }
            },
            {
                "title": "SettingWithCopyWarning — разбор",
                "content": """<b>SettingWithCopyWarning — самое частое предупреждение в Pandas.</b>

<b>Проблема:</b>
<code># Этот код МОЖЕТ не работать!
df[df['A'] > 0]['B'] = 1
# SettingWithCopyWarning: 
# A value is trying to be set on a copy of a slice...</code>

<b>Почему возникает:</b>
<code># Chained indexing создаёт промежуточный объект
temp = df[df['A'] > 0]  # View или Copy? Зависит от данных!
temp['B'] = 1           # Изменяем temp, не df!

# Pandas не знает, view это или copy
# Поэтому предупреждает</code>

<b>Правильные способы:</b>
<code># ✅ Использовать .loc
df.loc[df['A'] > 0, 'B'] = 1

# ✅ Явная копия если нужна отдельная переменная
df_positive = df[df['A'] > 0].copy()
df_positive['B'] = 1  # Безопасно, это копия

# ✅ С CoW (Pandas 3.0+) — всё безопасно автоматически
pd.options.mode.copy_on_write = True
df_positive = df[df['A'] > 0]
df_positive['B'] = 1  # Автоматически создаст копию</code>

<b>Распространённые ошибки:</b>
<code># ❌ Цепочка индексации
df['A']['B'][0] = 1

# ❌ Фильтрация + присваивание
df[df['x'] > 0]['y'] = 5

# ❌ iloc + присваивание через []
df.iloc[0]['A'] = 1</code>

<b>Правильные эквиваленты:</b>
<code># ✅ 
df.loc[df.index[0], 'A'] = 1

# ✅
df.loc[df['x'] > 0, 'y'] = 5

# ✅
df.iloc[0, df.columns.get_loc('A')] = 1</code>

<b>Совет:</b>
С включённым CoW это предупреждение исчезает, но понимать проблему всё равно важно!""",
                "quiz": {
                    "question": "Почему df[mask]['col'] = value — плохо?",
                    "options": ["Это медленно", "Может изменять копию вместо оригинала", "Синтаксическая ошибка", "Это предпочтительный способ"],
                    "correct_option_id": 1,
                    "explanation": "Chained indexing может создать промежуточную копию. Изменение этой копии не затронет исходный DataFrame."
                }
            },
            {
                "title": "Главные антипаттерны",
                "content": """<b>Антипаттерны — код, который работает, но неэффективен или опасен.</b>

<b>1️⃣ inplace=True — устарел!</b>
<code># ❌ Будет удалён в будущих версиях
df.drop('col', axis=1, inplace=True)
df.reset_index(inplace=True)

# ✅ Переприсваивание
df = df.drop('col', axis=1)
df = df.reset_index()</code>

<b>2️⃣ Наращивание DataFrame в цикле — O(n²)!</b>
<code># ❌ Каждый append копирует весь DataFrame
result = pd.DataFrame()
for row in data:
    result = pd.concat([result, pd.DataFrame([row])])

# ✅ Собрать в список, потом concat — O(n)
rows = []
for row in data:
    rows.append(row)
result = pd.DataFrame(rows)

# ✅ Или list comprehension
result = pd.DataFrame([process(row) for row in data])</code>

<b>3️⃣ iterrows() для вычислений:</b>
<code># ❌ 1000x медленнее
for idx, row in df.iterrows():
    df.loc[idx, 'result'] = row['a'] + row['b']

# ✅ Векторизация
df['result'] = df['a'] + df['b']</code>

<b>4️⃣ apply для простых операций:</b>
<code># ❌ 
df['upper'] = df['name'].apply(lambda x: x.upper())

# ✅
df['upper'] = df['name'].str.upper()</code>

<b>5️⃣ Изменение DataFrame при итерации:</b>
<code># ❌ Непредсказуемое поведение
for idx, row in df.iterrows():
    if row['x'] < 0:
        df.drop(idx, inplace=True)

# ✅ Булева фильтрация
df = df[df['x'] >= 0]</code>

<b>6️⃣ Глобальные опции без контекста:</b>
<code># ❌ Влияет на весь код
pd.set_option('display.max_rows', 1000)

# ✅ Контекстный менеджер
with pd.option_context('display.max_rows', 1000):
    print(df)</code>

<b>Чеклист код-ревью:</b>
☐ Нет inplace=True
☐ Нет append/concat в цикле
☐ Нет iterrows для вычислений
☐ apply только для сложной логики
☐ Нет chained indexing для присваивания""",
                "quiz": {
                    "question": "Как правильно собрать DataFrame из результатов цикла?",
                    "options": ["df = df.append(row) в цикле", "Собрать в список, затем pd.concat()", "Использовать inplace=True", "Создать пустой DataFrame с нужным размером"],
                    "correct_option_id": 1,
                    "explanation": "Наращивание DataFrame в цикле — O(n²). Сбор в список и один <code>concat</code> в конце — O(n)."
                }
            }
        ]
    },
    {
        "title": "6. Профилирование",
        "description": "Измерение времени, памяти, поиск узких мест.",
        "lessons": [
            {
                "title": "Измерение времени выполнения",
                "content": """<b>Правильное измерение — основа оптимизации.</b>

<b>В Jupyter — magic commands:</b>
<code># %%timeit — множественные запуски, среднее
%%timeit
df.groupby('cat').sum()
# 10 loops, best of 5: 45.2 ms per loop

# %time — один запуск
%time result = df.groupby('cat').sum()
# CPU times: user 42ms, sys: 3ms, total: 45ms
# Wall time: 46ms</code>

<b>В обычном Python:</b>
<code>import time

start = time.perf_counter()
result = df.groupby('cat').sum()
elapsed = time.perf_counter() - start
print(f"Elapsed: {elapsed:.3f} sec")</code>

<b>Контекстный менеджер для удобства:</b>
<code>from contextlib import contextmanager
import time

@contextmanager
def timer(name=""):
    start = time.perf_counter()
    yield
    elapsed = time.perf_counter() - start
    print(f"{name}: {elapsed:.3f} sec")

# Использование
with timer("groupby"):
    result = df.groupby('cat').sum()</code>

<b>line_profiler — время каждой строки:</b>
<code># Установка: pip install line_profiler

from line_profiler import profile

@profile
def process_data(df):
    df = df[df['x'] > 0]        # 10% времени
    df['y'] = df['x'] ** 2      # 5% времени
    result = df.groupby('cat')['y'].sum()  # 85% времени
    return result

# Запуск: kernprof -l -v script.py</code>

<b>Сравнение подходов:</b>
<code>import timeit

# Сравнение двух способов
t1 = timeit.timeit(
    lambda: df['x'].apply(lambda x: x*2), 
    number=100
)
t2 = timeit.timeit(
    lambda: df['x'] * 2, 
    number=100
)
print(f"apply: {t1:.3f}s, vectorized: {t2:.3f}s")
print(f"Speedup: {t1/t2:.1f}x")</code>""",
                "quiz": {
                    "question": "Чем %%timeit лучше обычного time.time()?",
                    "options": ["Ничем", "Автоматически делает несколько запусков и усредняет", "Работает только в Jupyter", "Показывает использование памяти"],
                    "correct_option_id": 1,
                    "explanation": "<code>%%timeit</code> автоматически определяет нужное количество итераций и усредняет результаты."
                }
            },
            {
                "title": "Memory profiling",
                "content": """<b>Понимание потребления памяти критично для больших данных.</b>

<b>memory_profiler — построчный анализ:</b>
<code># pip install memory_profiler

from memory_profiler import profile

@profile
def load_and_process():
    df = pd.read_csv('data.csv')     # +500 MiB
    df_filtered = df[df['x'] > 0]    # +250 MiB
    del df                            # -500 MiB
    result = df_filtered.groupby('cat').sum()  # +10 MiB
    return result

# Вывод:
# Line #    Mem usage    Increment
#     3    100.0 MiB    100.0 MiB    df = pd.read_csv...
#     4    600.0 MiB    500.0 MiB
#     5    850.0 MiB    250.0 MiB    df_filtered = ...</code>

<b>Встроенные методы Pandas:</b>
<code># Общая информация
df.info(memory_usage='deep')

# По столбцам (в байтах)
mem = df.memory_usage(deep=True)
print(mem.sort_values(ascending=False))

# В человекочитаемом формате
def format_bytes(size):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024

for col in df.columns:
    size = df[col].memory_usage(deep=True)
    print(f"{col}: {format_bytes(size)}")</code>

<b>Мониторинг процесса:</b>
<code>import psutil
import os

def memory_usage_mb():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

print(f"Before: {memory_usage_mb():.1f} MB")
df = pd.read_csv('big.csv')
print(f"After load: {memory_usage_mb():.1f} MB")</code>

<b>tracemalloc — отслеживание аллокаций:</b>
<code>import tracemalloc

tracemalloc.start()

df = pd.read_csv('data.csv')
df['new'] = df['old'] * 2

current, peak = tracemalloc.get_traced_memory()
print(f"Current: {current/1024/1024:.1f} MB")
print(f"Peak: {peak/1024/1024:.1f} MB")

tracemalloc.stop()</code>""",
                "quiz": {
                    "question": "Какой инструмент покажет память каждой строки кода?",
                    "options": ["%%timeit", "memory_profiler с @profile", "df.info()", "sys.getsizeof()"],
                    "correct_option_id": 1,
                    "explanation": "<code>memory_profiler</code> с <code>@profile</code> показывает инкрементальное потребление памяти для каждой строки."
                }
            },
            {
                "title": "Поиск узких мест",
                "content": """<b>Типичные узкие места и как их найти:</b>

<b>1️⃣ Циклы вместо векторизации</b>
<code># Признак: for + iterrows/itertuples
# Решение: заменить на векторизованные операции

# Поиск в коде:
import ast
code = open('script.py').read()
if 'iterrows' in code or 'itertuples' in code:
    print("⚠️ Найден цикл по DataFrame!")</code>

<b>2️⃣ Неоптимальные типы данных</b>
<code># Признак: object dtype для числовых столбцов
# Признак: int64 для маленьких чисел

# Диагностика:
for col in df.columns:
    if df[col].dtype == 'object':
        unique = df[col].nunique()
        total = len(df)
        if unique / total < 0.1:
            print(f"⚠️ {col}: рассмотри category")</code>

<b>3️⃣ Лишние копирования</b>
<code># Признак: .copy() везде "на всякий случай"
# Решение: использовать CoW

pd.options.mode.copy_on_write = True
# Теперь копии создаются только при необходимости</code>

<b>4️⃣ Загрузка всего файла</b>
<code># Признак: read_csv без usecols/dtype
# Решение: явно указать нужные столбцы и типы

df = pd.read_csv('file.csv',
    usecols=['col1', 'col2'],
    dtype={'col1': 'int32', 'col2': 'category'}
)</code>

<b>5️⃣ Повторные вычисления</b>
<code># Признак: один и тот же groupby несколько раз

# ❌ 
mean_by_cat = df.groupby('cat')['val'].mean()
sum_by_cat = df.groupby('cat')['val'].sum()

# ✅ Одна группировка
grouped = df.groupby('cat')['val'].agg(['mean', 'sum'])</code>

<b>Чеклист оптимизации:</b>
<code>☐ Профилирование показало узкое место?
☐ Типы данных оптимальны?
☐ Нет циклов по DataFrame?
☐ apply() только для сложной логики?
☐ Нет лишних копирований?
☐ groupby вызывается один раз?
☐ Файл загружается с usecols/dtype?</code>""",
                "quiz": {
                    "question": "Что чаще всего замедляет Pandas-код?",
                    "options": ["Медленный CPU", "Использование циклов вместо векторизации", "Слишком много столбцов", "Версия Python"],
                    "correct_option_id": 1,
                    "explanation": "Циклы (<code>iterrows</code>, <code>apply</code> с lambda) — главный источник проблем. Векторизация дает ускорение в 10-1000 раз."
                }
            },
            {
                "title": "Отладка pipeline'ов",
                "content": """<b>Отладка сложных цепочек преобразований.</b>

<b>pipe() с функцией-логгером:</b>
<code>def log_step(df, step_name):
    print(f"[{step_name}]")
    print(f"  Shape: {df.shape}")
    print(f"  Memory: {df.memory_usage(deep=True).sum() / 1024**2:.1f} MB")
    print(f"  Columns: {list(df.columns)}")
    return df

result = (df
    .pipe(log_step, "Start")
    .query('amount > 0')
    .pipe(log_step, "After filter")
    .groupby('category').sum()
    .pipe(log_step, "After groupby")
)</code>

<b>Логирование с сохранением промежуточных результатов:</b>
<code>debug_data = {}

def debug_save(df, name):
    debug_data[name] = df.copy()
    return df

result = (df
    .pipe(debug_save, "original")
    .query('x > 0')
    .pipe(debug_save, "filtered")
    .groupby('cat').sum()
    .pipe(debug_save, "aggregated")
)

# Потом можно проверить каждый шаг
debug_data['filtered'].head()</code>

<b>Валидация данных в pipeline:</b>
<code>def validate(df, checks):
    for check_name, check_func in checks.items():
        if not check_func(df):
            raise ValueError(f"Validation failed: {check_name}")
    return df

result = (df
    .pipe(validate, {
        "no_nulls": lambda d: d['id'].notna().all(),
        "positive_amount": lambda d: (d['amount'] > 0).all(),
        "unique_ids": lambda d: d['id'].is_unique
    })
    .groupby('category').sum()
)</code>

<b>Breakpoint в цепочке:</b>
<code>def breakpoint_step(df):
    breakpoint()  # Остановка для отладки
    return df

result = (df
    .query('x > 0')
    .pipe(breakpoint_step)  # <-- Здесь остановится
    .groupby('cat').sum()
)</code>

<b>Визуализация промежуточных шагов:</b>
<code>def show_sample(df, n=5):
    display(df.head(n))  # В Jupyter
    return df

result = (df
    .query('amount > 1000')
    .pipe(show_sample)
    .assign(tax=lambda d: d['amount'] * 0.2)
)</code>""",
                "quiz": {
                    "question": "Как отладить длинную цепочку методов?",
                    "options": ["Запустить всё и надеяться на лучшее", "Разбить на части или вставить pipe(debug_func)", "Использовать print внутри цепочки", "Цепочки не отлаживаются"],
                    "correct_option_id": 1,
                    "explanation": "<code>pipe()</code> позволяет вставить отладочную функцию в цепочку без её разрыва."
                }
            }
        ]
    },
    {
        "title": "7. Экосистема",
        "description": "NumPy, Dask, Polars, PyArrow — когда что использовать.",
        "lessons": [
            {
                "title": "Pandas + NumPy: глубокая интеграция",
                "content": """<b>Pandas построен на NumPy. Понимание этой связи критично.</b>

<b>Получение NumPy массива:</b>
<code># Современный способ
arr = df['col'].to_numpy()
arr = df.to_numpy()

# Устаревший (но работает)
arr = df['col'].values</code>

<b>NumPy функции для Pandas:</b>
<code>import numpy as np

# Условные операции
df['status'] = np.where(df['age'] >= 18, 'adult', 'minor')

# Множественные условия
conditions = [
    df['score'] >= 90,
    df['score'] >= 70,
    df['score'] >= 50
]
choices = ['A', 'B', 'C']
df['grade'] = np.select(conditions, choices, default='F')

# Математические функции
df['log_value'] = np.log(df['value'])
df['sqrt_value'] = np.sqrt(df['value'])
df['clipped'] = np.clip(df['value'], 0, 100)</code>

<b>⚠️ np.vectorize() — не настоящая векторизация!</b>
<code># Выглядит красиво, но это обёртка над Python-циклом
@np.vectorize
def custom_func(x):
    return x ** 2 if x > 0 else 0

df['result'] = custom_func(df['value'])
# Не быстрее обычного apply!</code>

<b>Когда использовать чистый NumPy:</b>
<code># Для тяжёлых числовых вычислений
arr = df[['a', 'b', 'c']].to_numpy()

# Вычисления на массиве
result = np.sum(arr ** 2, axis=1)

# Обратно в Pandas
df['result'] = result</code>

<b>Numba для ускорения:</b>
<code>from numba import jit

@jit(nopython=True)
def fast_compute(a, b):
    result = np.empty(len(a))
    for i in range(len(a)):
        result[i] = a[i] ** 2 + b[i] ** 2
    return result

# 100x быстрее Python-цикла
df['result'] = fast_compute(
    df['a'].to_numpy(), 
    df['b'].to_numpy()
)</code>

<b>Совместимость типов:</b>
<code># Pandas nullable types ↔ NumPy
df['int_col'].to_numpy(dtype='float', na_value=np.nan)

# PyArrow backend → NumPy
df['arrow_col'].to_numpy()</code>""",
                "quiz": {
                    "question": "Почему np.vectorize() — не настоящая векторизация?",
                    "options": ["Это баг NumPy", "Под капотом всё равно Python-цикл", "Она медленнее обычного цикла", "Работает только со списками"],
                    "correct_option_id": 1,
                    "explanation": "<code>np.vectorize()</code> — это обертка для удобства, внутри которой обычный Python-цикл."
                }
            },
            {
                "title": "Dask: Pandas для Big Data",
                "content": """<b>Dask — "ленивый Pandas" для данных, не помещающихся в память.</b>

<b>Ключевые отличия от Pandas:</b>
• Ленивые вычисления — ничего не выполняется до .compute()
• Параллельное выполнение на всех ядрах
• Работа с данными больше RAM (разбивает на партиции)

<b>Установка и базовый пример:</b>
<code># pip install dask[dataframe]
import dask.dataframe as dd

# Загрузка (мгновенно — данные не читаются!)
ddf = dd.read_csv('huge_file_*.csv')  # Можно с wildcard

# Построение графа вычислений (мгновенно)
result = ddf[ddf['amount'] > 1000].groupby('category')['amount'].sum()

# Выполнение (здесь происходит реальная работа)
result.compute()</code>

<b>API похож на Pandas:</b>
<code># Фильтрация
ddf_filtered = ddf[ddf['status'] == 'active']

# Агрегация
totals = ddf.groupby('region')['sales'].sum()

# Сортировка (дорогая операция!)
sorted_ddf = ddf.sort_values('date')

# Merge
result = dd.merge(ddf1, ddf2, on='id')</code>

<b>Визуализация графа вычислений:</b>
<code># Посмотреть план без выполнения
result.visualize()  # Создаёт PNG с графом</code>

<b>Конвертация Pandas ↔ Dask:</b>
<code># Pandas → Dask
ddf = dd.from_pandas(df, npartitions=10)

# Dask → Pandas (осторожно с памятью!)
df = ddf.compute()</code>

<b>Когда использовать Dask:</b>
<code>✅ Файл > 50% RAM
✅ Много CSV-файлов с одинаковой структурой
✅ Нужно параллельное выполнение
✅ ETL-пайплайны

❌ Интерактивный анализ (ленивость мешает)
❌ Сложная бизнес-логика
❌ Данные помещаются в память</code>

<b>Типичные ошибки:</b>
<code># ❌ Забыли compute()
result = ddf.groupby('cat').sum()  # Это не данные!

# ❌ Слишком много партиций
ddf = dd.read_csv('file.csv', blocksize='1MB')  # Overhead!

# ✅ Оптимальный размер партиции: 100-200 MB
ddf = ddf.repartition(partition_size='200MB')</code>""",
                "quiz": {
                    "question": "Чем Dask отличается от Pandas?",
                    "options": ["Другой синтаксис", "Ленивые вычисления и работа с данными больше RAM", "Только для числовых данных", "Быстрее во всех случаях"],
                    "correct_option_id": 1,
                    "explanation": "Dask разбивает данные на партиции и вычисляет лениво. Это позволяет работать с терабайтами данных."
                }
            },
            {
                "title": "Polars: максимальная производительность",
                "content": """<b>Polars — DataFrame-библиотека на Rust, в 5-50 раз быстрее Pandas.</b>

<b>Установка и базовый пример:</b>
<code># pip install polars
import polars as pl

# Чтение данных
df = pl.read_csv('data.csv')
df = pl.read_parquet('data.parquet')

# Базовые операции
print(df.shape)
print(df.schema)  # Типы столбцов
print(df.head())</code>

<b>API отличается от Pandas (ближе к SQL):</b>
<code># Выбор столбцов
df.select(['col1', 'col2'])
df.select(pl.col('col1'), pl.col('col2'))

# Фильтрация
df.filter(pl.col('age') > 18)
df.filter((pl.col('age') > 18) & (pl.col('city') == 'Moscow'))

# Создание столбцов
df.with_columns(
    (pl.col('price') * pl.col('quantity')).alias('total'),
    pl.col('name').str.to_uppercase().alias('name_upper')
)

# Агрегация
df.group_by('category').agg(
    pl.col('amount').sum().alias('total'),
    pl.col('amount').mean().alias('average'),
    pl.col('id').count().alias('count')
)</code>

<b>Lazy API — построение плана:</b>
<code># Lazy mode — оптимизация запроса
result = (
    pl.scan_csv('huge.csv')  # Не читает файл!
    .filter(pl.col('amount') > 100)
    .group_by('category')
    .agg(pl.col('amount').sum())
    .sort('amount', descending=True)
    .collect()  # Выполнение с оптимизацией
)</code>

<b>Сравнение производительности (1 млн строк):</b>
<code># Groupby + Sum
# Pandas:  450 мс
# Polars:  45 мс (10x быстрее)

# Чтение CSV
# Pandas:  2.1 сек
# Polars:  0.3 сек (7x быстрее)

# Join двух таблиц
# Pandas:  1.2 сек
# Polars:  0.08 сек (15x быстрее)</code>

<b>Конвертация Pandas ↔ Polars:</b>
<code># Pandas → Polars
pl_df = pl.from_pandas(pd_df)

# Polars → Pandas
pd_df = pl_df.to_pandas()</code>

<b>Когда выбрать Polars:</b>
<code>✅ Критична производительность
✅ Большие данные в памяти
✅ ETL-пайплайны
✅ Готовы изучить новый API

❌ Нужна совместимость с экосистемой Pandas
❌ Интерактивная работа в Jupyter
❌ Нужны специфичные функции Pandas</code>""",
                "quiz": {
                    "question": "Главное преимущество Polars перед Pandas?",
                    "options": ["Такой же API", "Производительность и эффективность памяти", "Больше функций", "Лучшая документация"],
                    "correct_option_id": 1,
                    "explanation": "Polars написан на Rust с нуля для производительности. Использует многопоточность и SIMD-инструкции."
                }
            },
            {
                "title": "PyArrow backend в Pandas",
                "content": """<b>PyArrow — columnar-формат Apache Arrow как backend для Pandas.</b>

<b>Активация PyArrow:</b>
<code># При чтении файлов
df = pd.read_csv('data.csv', dtype_backend='pyarrow')
df = pd.read_parquet('data.parquet', dtype_backend='pyarrow')

# Для существующего DataFrame
df = df.convert_dtypes(dtype_backend='pyarrow')</code>

<b>Преимущества PyArrow backend:</b>
<code># 1. Меньше памяти для строк
# Обычный Pandas: object dtype → Python strings
# PyArrow: Arrow StringArray → 30-90% экономии

# 2. Правильная работа с null
# Pandas: NaN (float) для пропусков → конвертация типов
# PyArrow: настоящий null → типы сохраняются

# 3. Совместимость с Arrow-экосистемой
# DuckDB, Spark, BigQuery — без конвертации</code>

<b>Сравнение типов:</b>
<code>┌─────────────────┬─────────────────┬────────────────┐
│ Данные          │ Pandas classic  │ PyArrow        │
├─────────────────┼─────────────────┼────────────────┤
│ Целые с null    │ float64 😞      │ int64[pyarrow] │
│ Строки          │ object          │ string[pyarrow]│
│ Даты            │ datetime64[ns]  │ timestamp      │
│ Boolean с null  │ object 😞       │ bool[pyarrow]  │
└─────────────────┴─────────────────┴────────────────┘</code>

<b>Практический пример:</b>
<code># Обычный Pandas — целые с пропусками
df = pd.DataFrame({'id': [1, 2, None, 4]})
df['id'].dtype  # float64 (из-за NaN!)

# PyArrow backend
df = pd.DataFrame({'id': [1, 2, None, 4]}, 
                  dtype='Int64[pyarrow]')
df['id'].dtype  # int64[pyarrow] ✅</code>

<b>Чтение Parquet напрямую в Arrow:</b>
<code>import pyarrow.parquet as pq

# Очень быстрое чтение
table = pq.read_table('data.parquet')

# Конвертация в Pandas с Arrow-типами
df = table.to_pandas(types_mapper=pd.ArrowDtype)</code>

<b>Когда использовать PyArrow backend:</b>
<code>✅ Много строковых столбцов
✅ Целые/boolean с пропусками
✅ Интеграция со Spark/BigQuery/DuckDB
✅ Работа с Parquet

❌ Старый код с object dtype ожиданиями
❌ Сложные строковые операции (regex)</code>""",
                "quiz": {
                    "question": "Что дает PyArrow backend для строковых столбцов?",
                    "options": ["Ничего, это эксперимент", "Меньше памяти и правильная работа с null", "Быстрее любых операций в 100 раз", "Только совместимость с Spark"],
                    "correct_option_id": 1,
                    "explanation": "Arrow-строки используют меньше памяти и поддерживают настоящий null (не NaN)."
                }
            },
            {
                "title": "Выбор инструмента: дерево решений",
                "content": """<b>Какой инструмент выбрать для вашей задачи?</b>

<b>Дерево решений:</b>
<code>Данные помещаются в RAM?
├─ НЕТ → Dask или Polars с lazy mode
│        └─ Нужен Pandas API? → Dask
│        └─ Максимум скорости? → Polars
│
└─ ДА → Критична производительность?
         ├─ НЕТ → Pandas (удобство, экосистема)
         │        └─ Много строк? → PyArrow backend
         │
         └─ ДА → Polars (или Pandas + NumPy/Numba)</code>

<b>Сравнительная таблица:</b>
<code>┌──────────┬────────────┬─────────────┬────────────┐
│          │ Pandas     │ Polars      │ Dask       │
├──────────┼────────────┼─────────────┼────────────┤
│ Скорость │ ⭐⭐       │ ⭐⭐⭐⭐⭐ │ ⭐⭐⭐     │
│ Память   │ ⭐⭐       │ ⭐⭐⭐⭐   │ ⭐⭐⭐⭐⭐ │
│ API      │ ⭐⭐⭐⭐⭐ │ ⭐⭐⭐     │ ⭐⭐⭐⭐   │
│ Экосист. │ ⭐⭐⭐⭐⭐ │ ⭐⭐       │ ⭐⭐⭐     │
│ Обучение │ ⭐⭐⭐⭐⭐ │ ⭐⭐⭐     │ ⭐⭐⭐⭐   │
└──────────┴────────────┴─────────────┴────────────┘</code>

<b>Типичные сценарии:</b>

<b>📊 Интерактивный анализ в Jupyter:</b>
<code>→ Pandas (+ PyArrow для строк)
Причина: быстрый feedback, огромная экосистема</code>

<b>🏭 ETL-пайплайны:</b>
<code>→ Polars (если помещается) или Dask
Причина: производительность, воспроизводимость</code>

<b>📈 Дашборды и отчёты:</b>
<code>→ Pandas (интеграция с plotly, seaborn)
Причина: совместимость с визуализацией</code>

<b>🤖 Machine Learning pipeline:</b>
<code>→ Pandas (совместимость со sklearn, pytorch)
Альтернатива: Polars → .to_pandas() перед моделью</code>

<b>📦 Big Data (терабайты):</b>
<code>→ Dask или PySpark
Причина: кластерные вычисления, out-of-core</code>

<b>Гибридный подход:</b>
<code># Тяжёлая обработка в Polars
df_pl = pl.scan_csv('huge.csv')
result_pl = (df_pl
    .filter(pl.col('amount') > 0)
    .group_by('category')
    .agg(pl.col('amount').sum())
    .collect()
)

# Визуализация в Pandas
df_pd = result_pl.to_pandas()
df_pd.plot.bar(x='category', y='amount')</code>""",
                "quiz": {
                    "question": "Для каких задач Pandas остается лучшим выбором?",
                    "options": ["Обработка терабайтов данных", "Интерактивный анализ данных в памяти, прототипирование", "Продакшн-системы с максимальной производительностью", "Работа с потоковыми данными"],
                    "correct_option_id": 1,
                    "explanation": "Pandas идеален для исследовательского анализа и прототипирования. Огромная экосистема — его сильная сторона."
                }
            }
        ]
    }
]

# Flatten lessons with module information
ALL_LESSONS = []
for module_idx, module in enumerate(CURRICULUM):
    for lesson_idx, lesson in enumerate(module['lessons']):
        ALL_LESSONS.append({
            **lesson,
            'module_index': module_idx,
            'lesson_index': lesson_idx,
            'module_title': module['title']
        })

def get_total_lessons():
    return len(ALL_LESSONS)
