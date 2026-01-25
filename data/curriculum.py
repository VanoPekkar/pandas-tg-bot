CURRICULUM = [
    {
        "title": "1. Архитектура и внутренние механизмы Pandas",
        "description": "Структуры данных в памяти, BlockManager, Copy-on-Write, индексация.",
        "lessons": [
            {
                "title": "Структуры данных: Series и DataFrame",
                "content": "<code>Series</code> — одномерный массив с метками (индексом). <code>DataFrame</code> — двумерная таблица, состоящая из Series. Оба построены на NumPy arrays, что обеспечивает высокую производительность.",
                "quiz": {
                    "question": "Из чего состоит DataFrame?",
                    "options": ["Из списков Python", "Из словарей Python", "Из объектов Series", "Из кортежей"],
                    "correct_option_id": 2,
                    "explanation": "<code>DataFrame</code> — это коллекция <code>Series</code>, где каждый столбец является отдельным Series с общим индексом."
                }
            },
            {
                "title": "BlockManager — сердце Pandas",
                "content": "<code>BlockManager</code> — внутренняя структура, управляющая данными DataFrame. Данные одного типа хранятся в непрерывных блоках памяти (numpy arrays). Это критично для производительности: операции над одним типом данных выполняются векторизованно.",
                "quiz": {
                    "question": "Почему BlockManager группирует данные по типам?",
                    "options": ["Для красоты кода", "Для ускорения векторизованных операций", "Для экономии имен переменных", "Это устаревший подход"],
                    "correct_option_id": 1,
                    "explanation": "Группировка по типам позволяет выполнять операции над целыми блоками через оптимизированные NumPy функции, минуя Python-интерпретатор."
                }
            },
            {
                "title": "Copy-on-Write (CoW) — основы",
                "content": "CoW (стандарт с Pandas 3.0) предотвращает неожиданные изменения данных. При создании среза или присваивании данные не копируются сразу — копия создается только при попытке изменения. Это экономит память и предотвращает <code>SettingWithCopyWarning</code>.",
                "quiz": {
                    "question": "Когда CoW создает копию данных?",
                    "options": ["Сразу при создании среза", "При любом обращении к данным", "Только при попытке изменить данные", "Никогда не копирует"],
                    "correct_option_id": 2,
                    "explanation": "CoW откладывает копирование до момента мутации (изменения). Если вы только читаете данные, копия не создается."
                }
            },
            {
                "title": "Copy-on-Write — практическое применение",
                "content": "С CoW больше не нужно использовать <code>.copy()</code> везде. Код:\n\n<code>df2 = df[df['A'] &gt; 0]</code>\n\nсоздает view, и изменение df2 автоматически создаст копию, не затрагивая df.\n\nВключение:\n<code>pd.options.mode.copy_on_write = True</code>",
                "quiz": {
                    "question": "Что происходит с исходным DataFrame при изменении среза с включенным CoW?",
                    "options": ["Исходный DataFrame изменяется", "Выбрасывается ошибка", "Исходный DataFrame остается неизменным", "Оба DataFrame изменяются"],
                    "correct_option_id": 2,
                    "explanation": "CoW гарантирует, что изменение производного DataFrame никогда не затронет исходный — при мутации автоматически создается независимая копия."
                }
            },
            {
                "title": "Индексация: loc vs iloc vs []",
                "content": "• <code>df['col']</code> — доступ к столбцу\n• <code>df.loc[row, col]</code> — доступ по меткам\n• <code>df.iloc[row, col]</code> — доступ по позициям\n\nChained indexing <code>df['A']['B']</code> медленнее и может вызывать проблемы — используйте <code>df.loc[:, 'A']</code>.",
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
        "title": "2. Оптимизация использования памяти",
        "description": "Downcasting, категориальные типы, chunking, управление памятью.",
        "lessons": [
            {
                "title": "Downcasting числовых типов",
                "content": "По умолчанию Pandas использует <code>int64</code>/<code>float64</code>, занимающие 8 байт. Для небольших чисел достаточно <code>int8</code> (1 байт, -128 до 127) или <code>int16</code>.\n\nИспользуйте:\n<code>pd.to_numeric(col, downcast='integer')</code>",
                "quiz": {
                    "question": "Во сколько раз int8 экономнее int64 по памяти?",
                    "options": ["В 2 раза", "В 4 раза", "В 8 раз", "Одинаково"],
                    "correct_option_id": 2,
                    "explanation": "<code>int64</code> занимает 8 байт, <code>int8</code> — 1 байт. Экономия памяти в 8 раз."
                }
            },
            {
                "title": "Категориальные типы данных",
                "content": "Для строк с малым количеством уникальных значений используйте <code>dtype='category'</code>. Pandas хранит уникальные значения один раз и использует целочисленные коды-ссылки.\n\nЭкономия памяти может достигать 90%!",
                "quiz": {
                    "question": "Когда категориальный тип НЕ дает преимуществ?",
                    "options": ["При малом количестве уникальных значений", "При большом количестве уникальных значений", "При числовых данных", "При работе с датами"],
                    "correct_option_id": 1,
                    "explanation": "Если почти все значения уникальны (например, ID), категориальный тип не экономит память."
                }
            },
            {
                "title": "Эффективная загрузка: выбор столбцов и типов",
                "content": "При чтении CSV указывайте <code>usecols</code> для загрузки только нужных столбцов:\n\n<code>pd.read_csv('file.csv',\n    usecols=['A', 'B'],\n    dtype={'A': 'int32', 'B': 'category'})</code>\n\nЭто экономит и память, и время.",
                "quiz": {
                    "question": "Что эффективнее для памяти при загрузке большого CSV?",
                    "options": ["Загрузить всё, потом удалить лишнее", "Указать usecols и dtype при чтении", "Использовать только read_csv без параметров", "Загружать по одной строке"],
                    "correct_option_id": 1,
                    "explanation": "Указание <code>usecols</code> и <code>dtype</code> при чтении позволяет не выделять память под ненужные данные."
                }
            },
            {
                "title": "Chunking — работа с большими файлами",
                "content": "Для файлов, не помещающихся в память, используйте <code>chunksize</code>:\n\n<code>for chunk in pd.read_csv('big.csv', chunksize=100000):\n    process(chunk)</code>\n\nОбрабатывайте каждый chunk и агрегируйте результаты.",
                "quiz": {
                    "question": "Что делает параметр chunksize в read_csv?",
                    "options": ["Ограничивает размер файла", "Возвращает итератор по частям DataFrame", "Сжимает данные", "Ускоряет чтение в 10 раз"],
                    "correct_option_id": 1,
                    "explanation": "<code>chunksize</code> возвращает итератор, выдающий DataFrame указанного размера. Это позволяет обрабатывать файлы любого размера."
                }
            },
            {
                "title": "Мониторинг и освобождение памяти",
                "content": "• <code>df.info(memory_usage='deep')</code> — реальное потребление памяти\n• <code>df.memory_usage(deep=True)</code> — по столбцам\n\nДля освобождения:\n<code>del df</code>\n<code>gc.collect()</code>",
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
        "title": "3. Векторизация и производительность",
        "description": "Избежание циклов, оптимизация apply, эффективный groupby.",
        "lessons": [
            {
                "title": "Почему циклы — зло в Pandas",
                "content": "<code>iterrows()</code> создает Series для каждой строки — огромные накладные расходы. <code>itertuples()</code> быстрее, но всё ещё медленнее векторизации в 10-100 раз.\n\n⚠️ Правило: если видите <code>for</code> — ищите векторизованную альтернативу.",
                "quiz": {
                    "question": "Что быстрее для обработки 1 млн строк?",
                    "options": ["for row in df.iterrows()", "for row in df.itertuples()", "df['result'] = df['A'] + df['B']", "Все одинаково"],
                    "correct_option_id": 2,
                    "explanation": "Векторизованная операция работает на уровне C/NumPy, обрабатывая весь массив за один вызов."
                }
            },
            {
                "title": "Векторизованные операции",
                "content": "Используйте встроенные методы:\n• <code>df['A'] + df['B']</code>\n• <code>df['A'].str.upper()</code>\n• <code>df['date'].dt.year</code>\n\nДля условий:\n<code>np.where(condition, val_true, val_false)</code>",
                "quiz": {
                    "question": "Как векторизованно создать столбец 'is_adult' на основе возраста?",
                    "options": ["for + if/else", "df['is_adult'] = df['age'].apply(lambda x: x >= 18)", "df['is_adult'] = df['age'] >= 18", "Невозможно без цикла"],
                    "correct_option_id": 2,
                    "explanation": "Сравнение <code>df['age'] &gt;= 18</code> возвращает булев Series мгновенно. Это в десятки раз быстрее apply."
                }
            },
            {
                "title": "Оптимизация apply и map",
                "content": "<code>apply()</code> вызывает функцию для каждой строки — это медленно. Используйте только когда нет векторизованной альтернативы.\n\n<code>map()</code> для Series быстрее apply:\n<code>df['col'].map(some_dict)</code>",
                "quiz": {
                    "question": "Когда apply() оправдан?",
                    "options": ["Всегда, это универсальный метод", "Когда нужна сложная логика без векторизованного аналога", "Для простых математических операций", "apply() устарел"],
                    "correct_option_id": 1,
                    "explanation": "<code>apply()</code> — последнее средство. Используйте его только для сложной бизнес-логики."
                }
            },
            {
                "title": "Эффективный groupby",
                "content": "<code>groupby()</code> ленивый — вычисления происходят при вызове агрегации.\n\n✅ <code>df.groupby('A')['B'].sum()</code>\n❌ <code>df.groupby('A').apply(lambda x: x['B'].sum())</code>\n\nВстроенные функции оптимизированы на C-уровне.",
                "quiz": {
                    "question": "Что эффективнее для суммы по группам?",
                    "options": ["df.groupby('A').apply(lambda x: x['B'].sum())", "df.groupby('A')['B'].sum()", "for group in df.groupby('A'): sum(...)", "Все одинаково"],
                    "correct_option_id": 1,
                    "explanation": "Встроенный <code>.sum()</code> оптимизирован на C-уровне и работает без накладных расходов Python."
                }
            },
            {
                "title": "transform и pipe",
                "content": "<code>transform()</code> возвращает результат того же размера — удобно для нормализации:\n\n<code>df.groupby('A')['B'].transform('mean')</code>\n\n<code>pipe()</code> для читаемых цепочек:\n<code>df.pipe(clean).pipe(transform)</code>",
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
        "title": "4. Продвинутые операции",
        "description": "Оптимизация join/merge, reshape, временные ряды.",
        "lessons": [
            {
                "title": "Оптимизация merge",
                "content": "При merge больших таблиц:\n1️⃣ Приведите ключи к одному типу\n2️⃣ Используйте <code>category</code> для строковых ключей\n3️⃣ Сортируйте по ключу перед merge\n4️⃣ Выбирайте только нужные столбцы до merge",
                "quiz": {
                    "question": "Почему category-ключи ускоряют merge?",
                    "options": ["Меньше памяти", "Сравнение целых чисел быстрее сравнения строк", "category автоматически сортирует", "Это миф"],
                    "correct_option_id": 1,
                    "explanation": "<code>category</code> хранит строки как целочисленные коды. При merge сравниваются числа — это на порядок быстрее."
                }
            },
            {
                "title": "join vs merge",
                "content": "• <code>merge()</code> — универсальный, по любым столбцам\n• <code>join()</code> — по индексу, быстрее\n• <code>concat()</code> — вертикальное/горизонтальное объединение\n\n💡 Если часто джойните по одному полю — сделайте его индексом.",
                "quiz": {
                    "question": "Когда join() эффективнее merge()?",
                    "options": ["Всегда", "При соединении по индексу", "При соединении по столбцам", "Никогда, merge универсальнее"],
                    "correct_option_id": 1,
                    "explanation": "<code>join()</code> оптимизирован для работы с индексами. Если ключ — индекс обоих DataFrame, join() будет быстрее."
                }
            },
            {
                "title": "Reshape: pivot, melt, stack",
                "content": "• <code>pivot_table()</code> — из длинного в широкий формат\n• <code>melt()</code> — из широкого в длинный\n• <code>stack()/unstack()</code> — работа с MultiIndex\n\nВыбор формата влияет на производительность последующих операций.",
                "quiz": {
                    "question": "Какой метод превращает столбцы в строки (wide to long)?",
                    "options": ["pivot()", "pivot_table()", "melt()", "transpose()"],
                    "correct_option_id": 2,
                    "explanation": "<code>melt()</code> 'расплавляет' DataFrame: столбцы становятся значениями в новом столбце."
                }
            },
            {
                "title": "Временные ряды: индексация",
                "content": "Для временных рядов сделайте дату индексом:\n\n<code>df.set_index('date')</code>\n\nЭто открывает мощные возможности:\n• <code>df['2024']</code> — все данные за год\n• <code>df['2024-01':'2024-06']</code> — срез",
                "quiz": {
                    "question": "Что позволяет делать DatetimeIndex?",
                    "options": ["Только хранить даты", "Срезы по датам и временную агрегацию", "Ускоряет все операции в 10 раз", "Только сортировку"],
                    "correct_option_id": 1,
                    "explanation": "<code>DatetimeIndex</code> позволяет делать срезы по датам, использовать <code>resample()</code> и <code>rolling()</code>."
                }
            },
            {
                "title": "resample и rolling",
                "content": "• <code>resample('M').mean()</code> — среднее по месяцам\n• <code>rolling(window=7).mean()</code> — скользящее среднее\n\nОба требуют <code>DatetimeIndex</code>:\n<code>df.resample('W').sum()</code> — сумма по неделям",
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
        "title": "5. Продвинутые паттерны и best practices",
        "description": "Method chaining, query/eval, антипаттерны.",
        "lessons": [
            {
                "title": "Method Chaining — читаемый код",
                "content": "Цепочки методов делают код декларативным:\n\n<code>(df\n  .query('age &gt; 18')\n  .assign(status='adult')\n  .groupby('city')\n  .agg(...))</code>\n\nИзбегайте промежуточных переменных!",
                "quiz": {
                    "question": "В чем главное преимущество method chaining?",
                    "options": ["Код работает быстрее", "Меньше промежуточных переменных, читаемый поток данных", "Это обязательный стиль в Pandas", "Экономия памяти"],
                    "correct_option_id": 1,
                    "explanation": "Method chaining позволяет читать код как последовательность трансформаций данных."
                }
            },
            {
                "title": "query() — SQL-подобная фильтрация",
                "content": "✅ <code>df.query('age &gt; 18 and city == \"Moscow\"')</code>\n\n❌ <code>df[(df['age'] &gt; 18) &amp; (df['city'] == 'Moscow')]</code>\n\nПеременные через <code>@</code>:\n<code>df.query('age &gt; @min_age')</code>",
                "quiz": {
                    "question": "Как использовать внешнюю переменную в query()?",
                    "options": ["query('age > ' + str(min_age))", "query('age > {min_age}')", "query('age > @min_age')", "Невозможно"],
                    "correct_option_id": 2,
                    "explanation": "Префикс <code>@</code> позволяет обращаться к переменным Python из выражения query()."
                }
            },
            {
                "title": "eval() — быстрые вычисления",
                "content": "<code>df.eval('C = A + B * 2')</code>\n\nВычисляет выражение без создания промежуточных массивов. Для больших DataFrame может быть в 2-3 раза быстрее!\n\nИспользует numexpr под капотом.",
                "quiz": {
                    "question": "Когда eval() дает выигрыш в производительности?",
                    "options": ["На маленьких DataFrame", "На больших DataFrame со сложными выражениями", "Всегда одинаково", "Только для строковых данных"],
                    "correct_option_id": 1,
                    "explanation": "<code>eval()</code> использует numexpr, который оптимизирует вычисления для больших массивов."
                }
            },
            {
                "title": "Антипаттерн: SettingWithCopyWarning",
                "content": "❌ <code>df[df['A'] &gt; 0]['B'] = 1</code>\n\n✅ <code>df.loc[df['A'] &gt; 0, 'B'] = 1</code>\n\nПервый вариант может изменять копию вместо оригинала. Всегда используйте <code>.loc</code> для присваивания!",
                "quiz": {
                    "question": "Почему df[mask]['col'] = value — плохо?",
                    "options": ["Это медленно", "Может изменять копию вместо оригинала", "Синтаксическая ошибка", "Это предпочтительный способ"],
                    "correct_option_id": 1,
                    "explanation": "Chained indexing может создать промежуточную копию. Изменение этой копии не затронет исходный DataFrame."
                }
            },
            {
                "title": "Другие антипаттерны",
                "content": "❌ <code>inplace=True</code> — будет удален\n❌ Наращивание DataFrame в цикле\n\n✅ Собирайте в list, затем:\n<code>pd.concat(list_of_dfs)</code>\n\n❌ <code>apply</code> для простых операций",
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
        "title": "6. Профилирование и debugging",
        "description": "Измерение производительности, memory profiling, поиск узких мест.",
        "lessons": [
            {
                "title": "Измерение времени выполнения",
                "content": "В Jupyter:\n• <code>%%timeit</code> — микробенчмарки (несколько запусков)\n• <code>%time</code> — одноразовый замер\n\nБиблиотека <code>line_profiler</code> показывает время каждой строки.",
                "quiz": {
                    "question": "Чем %%timeit лучше обычного time.time()?",
                    "options": ["Ничем", "Автоматически делает несколько запусков и усредняет", "Работает только в Jupyter", "Показывает использование памяти"],
                    "correct_option_id": 1,
                    "explanation": "<code>%%timeit</code> автоматически определяет нужное количество итераций и усредняет результаты."
                }
            },
            {
                "title": "Memory profiling",
                "content": "<code>memory_profiler</code> показывает потребление памяти построчно с декоратором <code>@profile</code>.\n\nДля DataFrame:\n<code>df.info(memory_usage='deep')</code>\n\n⚠️ <code>sys.getsizeof()</code> не работает корректно с Pandas!",
                "quiz": {
                    "question": "Какой инструмент покажет память каждой строки кода?",
                    "options": ["%%timeit", "memory_profiler с @profile", "df.info()", "sys.getsizeof()"],
                    "correct_option_id": 1,
                    "explanation": "<code>memory_profiler</code> с <code>@profile</code> показывает инкрементальное потребление памяти для каждой строки."
                }
            },
            {
                "title": "Поиск узких мест в Pandas",
                "content": "Типичные узкие места:\n\n1️⃣ Циклы вместо векторизации\n2️⃣ Неоптимальные типы данных\n3️⃣ Лишние копирования\n4️⃣ Чтение всего файла вместо нужных столбцов\n5️⃣ Повторные вычисления",
                "quiz": {
                    "question": "Что чаще всего замедляет Pandas-код?",
                    "options": ["Медленный CPU", "Использование циклов вместо векторизации", "Слишком много столбцов", "Версия Python"],
                    "correct_option_id": 1,
                    "explanation": "Циклы (<code>iterrows</code>, <code>apply</code> с lambda) — главный источник проблем. Векторизация дает ускорение в 10-1000 раз."
                }
            },
            {
                "title": "Отладка pipeline'ов",
                "content": "Для отладки цепочек используйте <code>pipe()</code> с функцией-логгером:\n\n<code>def log_shape(df):\n    print(df.shape)\n    return df\n\ndf.pipe(log_shape).query(...)</code>",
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
        "title": "7. Интеграция и экосистема",
        "description": "NumPy, Dask, Polars, PyArrow backend.",
        "lessons": [
            {
                "title": "Pandas + NumPy",
                "content": "Pandas построен на NumPy:\n• <code>df.to_numpy()</code> — получить массив\n• <code>np.where(cond, val1, val2)</code> — условия\n\n⚠️ <code>np.vectorize()</code> — не настоящая векторизация, внутри Python-цикл!",
                "quiz": {
                    "question": "Почему np.vectorize() — не настоящая векторизация?",
                    "options": ["Это баг NumPy", "Под капотом всё равно Python-цикл", "Она медленнее обычного цикла", "Работает только со списками"],
                    "correct_option_id": 1,
                    "explanation": "<code>np.vectorize()</code> — это обертка для удобства, внутри которой обычный Python-цикл."
                }
            },
            {
                "title": "Когда Pandas недостаточно: Dask",
                "content": "Dask — 'ленивый Pandas' для данных больше RAM:\n\n<code>import dask.dataframe as dd\ndf = dd.read_csv('huge.csv')\nresult = df.groupby('A').sum().compute()</code>\n\nВычисления откладываются до <code>.compute()</code>",
                "quiz": {
                    "question": "Чем Dask отличается от Pandas?",
                    "options": ["Другой синтаксис", "Ленивые вычисления и работа с данными больше RAM", "Только для числовых данных", "Быстрее во всех случаях"],
                    "correct_option_id": 1,
                    "explanation": "Dask разбивает данные на партиции и вычисляет лениво. Это позволяет работать с терабайтами данных."
                }
            },
            {
                "title": "Polars — альтернатива Pandas",
                "content": "Polars написан на Rust, быстрее Pandas в 5-10 раз:\n\n<code>import polars as pl\ndf = pl.read_csv('file.csv')\ndf.filter(pl.col('A') &gt; 0)</code>\n\nДругой API (ближе к SQL), ленивые вычисления.",
                "quiz": {
                    "question": "Главное преимущество Polars перед Pandas?",
                    "options": ["Такой же API", "Производительность и эффективность памяти", "Больше функций", "Лучшая документация"],
                    "correct_option_id": 1,
                    "explanation": "Polars написан на Rust с нуля для производительности. Использует многопоточность и SIMD-инструкции."
                }
            },
            {
                "title": "PyArrow backend в Pandas",
                "content": "Pandas 2.0+ поддерживает PyArrow:\n\n<code>df = pd.read_csv('file.csv',\n    dtype_backend='pyarrow')</code>\n\n✅ Меньше памяти для строк\n✅ Правильная работа с null\n✅ Совместимость с Arrow-экосистемой",
                "quiz": {
                    "question": "Что дает PyArrow backend для строковых столбцов?",
                    "options": ["Ничего, это эксперимент", "Меньше памяти и правильная работа с null", "Быстрее любых операций в 100 раз", "Только совместимость с Spark"],
                    "correct_option_id": 1,
                    "explanation": "Arrow-строки используют меньше памяти и поддерживают настоящий null (не NaN)."
                }
            },
            {
                "title": "Выбор инструмента",
                "content": "📊 <b>Pandas</b> — интерактивный анализ, прототипирование\n📦 <b>Dask</b> — данные больше RAM, ETL\n🚀 <b>Polars</b> — максимальная производительность\n🔗 <b>PyArrow</b> — улучшение Pandas без смены API",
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
