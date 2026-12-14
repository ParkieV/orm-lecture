# Как ORM сохраняет заказ

Сотрудник склада отметил заказ как отправленный. Почему покупатель всё ещё видит «Оплачен»? В лекции проследим путь от присваивания `order.status` до запроса, который увидит покупатель.

**[Читать лекцию](lecture7.md)** · **[Открыть PDF](lecture7.pdf)** · [Книги и статьи](sources.md) · [Пример на Python](orm_demo.py)

## О чём лекция

1. [Как ORM связывает объекты и таблицы](lecture7.md#что-такое-orm)
2. [Какую работу ORM берёт на себя](lecture7.md#зачем-нужна-orm)
3. [Как запрос превращается в SQL и откуда берутся объекты](lecture7.md#как-проходит-запрос-через-orm)
4. [Почему состояние объекта и строки в базе может различаться](lecture7.md#что-такое-состояние-объекта-в-orm-и-в-бд)
5. [Чем отличаются flush() и commit()](lecture7.md#чем-flush-отличается-от-commit)
6. [Откуда берутся лишние запросы и как избежать потери изменений](lecture7.md#основные-проблемы-orm)

## Как запустить пример

Понадобятся Python 3.10 или новее и SQLAlchemy 2.0. В каталоге с материалами выполните команды в виртуальном окружении.

```bash
python -m pip install -r requirements.txt
python orm_demo.py
```

Сценарий создаст временную базу SQLite и проверит, что видят два соединения при изменении статуса заказа. Затем он сравнит два способа загрузить заказы десяти клиентов. В первом случае получится 11 запросов, во втором — 2. Чтобы увидеть команды SQL и их параметры, запустите `python orm_demo.py --sql`.

## Источники иллюстраций

- Майкл Байер. [Session overview, рис. 20.13](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.session), *The Architecture of Open Source Applications*, том II. Рисунок приведён без изменений, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- Мартин Фаулер. [Lazy Load](https://martinfowler.com/eaaCatalog/lazyLoad.html), *Patterns of Enterprise Application Architecture*, с. 200.
