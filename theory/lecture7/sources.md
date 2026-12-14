# Где в классических книгах искать ORM

К лонгриду [«Как ORM сохраняет заказ»](lecture7.md). Страницы относятся к указанным англоязычным изданиям. В переводах удобнее искать по названию главы и паттерна. У ссылок на издательства может быть доступен только фрагмент или оглавление.

В кавычках даны короткие выдержки из оригиналов. Русские пояснения передают смысл и показывают связь с примером заказа. Круг поиска — девять книг, доступные главы, указатели и авторские материалы к ним. Полнотекстовая проверка всех изданий не проводилась.

## По темам лонгрида

| Вопрос | Откуда начать | Что смотреть |
| --- | --- | --- |
| Зачем нужно отображение | Фаулер, гл. 3, с. 41–44. Клеппман и Риккомини, гл. 3, с. 68–71 | В объекте родитель хранит коллекцию. Во внешнем ключе дочерняя строка указывает на родителя. |
| Где оставить правила магазина | Фаулер, с. 160, 165. Мартин, *Clean Code*, с. 101 и *Clean Architecture*, с. 214–215 | Какой код отвечает за сохранение и что видит бизнес-логика. |
| Как запрос превращается в объекты | Байер, разделы 20.5–20.7 | Построение SQL, связь столбцов с полями и сборка результата. |
| Что помнит сессия | Фаулер, с. 184, 195. Байер, раздел 20.8 | Учет изменённых объектов и поиск уже загруженного экземпляра по ключу. |
| Как проверить запись | Байер, раздел 20.9. Фримен и Прайс, гл. 25 | В каком порядке идут команды и почему тесту важно выполнить фиксацию. |
| Почему запросов слишком много | Фаулер, с. 200. Клеппман и Риккомини, с. 68–69 | Когда чтение свойства запускает SQL. Сравнить 11 запросов и 2 в [примере](orm_demo.py). |

## 1. Мартин Фаулер — Patterns of Enterprise Application Architecture

В [ознакомительной главе издательства](https://www.informit.com/content/images/9780321127426/samplepages/9780321127426.pdf#page=40) доступен текст *Mapping to Relational Databases*. Отдельные паттерны можно открыть в [авторском каталоге](https://martinfowler.com/eaaCatalog/). Ссылки ниже ведут к описаниям и схемам, номера страниц — к книге.

> “An order object naturally has a collection of line item objects that don’t need any reference back to the order.” — Глава 3, с. 41.

В лекции о заказе используется та же связь. В памяти мы идём от заказа к позициям. Чтобы найти их в таблице, отбираем строки, ссылающиеся на этот заказ. См. [рис. 3.5–3.7, с. 42–43](https://www.informit.com/content/images/9780321127426/samplepages/9780321127426.pdf#page=49) — одиночная ссылка, коллекция и связь многие-ко-многим.

В той же главе стоит сопоставить четыре участка.

- [С. 33–38](https://www.informit.com/content/images/9780321127426/samplepages/9780321127426.pdf#page=40). Как выбрать, кто будет отвечать за SQL, и когда выделяется отдельный компонент для переноса данных.
- [С. 38–40](https://www.informit.com/content/images/9780321127426/samplepages/9780321127426.pdf#page=45). Отслеживание изменений, повторная загрузка одной строки и чтение по требованию.
- [С. 40–41](https://www.informit.com/content/images/9780321127426/samplepages/9780321127426.pdf#page=47). Стоимость повторных запросов, измерения на реальных данных и различие между тем, что уже есть в памяти, и тем, что видит поиск в базе.
- [С. 44](https://www.informit.com/content/images/9780321127426/samplepages/9780321127426.pdf#page=51). Порядок элементов коллекции и последовательность записи связанных строк. В коде примера у позиций явно задано упорядочивание по ключу.

### Главы 10–13. Все 20 паттернов доступа и отображения

| Страницы | Паттерн | Какой вопрос решает |
| --- | --- | --- |
| 144–151 | [Table Data Gateway](https://martinfowler.com/eaaCatalog/tableDataGateway.html) | Где собрать запросы к одной таблице. |
| 152–159 | [Row Data Gateway](https://martinfowler.com/eaaCatalog/rowDataGateway.html) | Как представить одну строку вместе с операциями доступа к ней. |
| 160–164 | [Active Record](https://martinfowler.com/eaaCatalog/activeRecord.html) | Как объект сам читает и сохраняет свои данные. |
| 165–182 | [Data Mapper](https://martinfowler.com/eaaCatalog/dataMapper.html) | Как вынести чтение и запись за пределы предметного класса. |
| 184–194 | [Unit of Work](https://martinfowler.com/eaaCatalog/unitOfWork.html) | Кто учитывает изменения за время операции и координирует запись. |
| 195–199 | [Identity Map](https://martinfowler.com/eaaCatalog/identityMap.html) | Почему две ссылки на один заказ могут вести к одному экземпляру. |
| 200–214 | [Lazy Load](https://martinfowler.com/eaaCatalog/lazyLoad.html) | Как отложить чтение до обращения к данным. |
| 216–235 | [Identity Field](https://martinfowler.com/eaaCatalog/identityField.html) | Где объект хранит ключ своей строки. |
| 236–247 | [Foreign Key Mapping](https://martinfowler.com/eaaCatalog/foreignKeyMapping.html) | Как преобразовать ссылку между объектами во внешний ключ. |
| 248–261 | [Association Table Mapping](https://martinfowler.com/eaaCatalog/associationTableMapping.html) | Как хранить связь многие-ко-многим через промежуточную таблицу. |
| 262–267 | [Dependent Mapping](https://martinfowler.com/eaaCatalog/dependentMapping.html) | Кто сохраняет позиции, если они существуют только внутри заказа. |
| 268–271 | [Embedded Value](https://martinfowler.com/eaaCatalog/embeddedValue.html) | Как хранить сумму и валюту в столбцах самого заказа. |
| 272–277 | [Serialized LOB](https://martinfowler.com/eaaCatalog/serializedLOB.html) | Когда целую группу объектов записывают в одно поле. |
| 278–284 | [Single Table Inheritance](https://martinfowler.com/eaaCatalog/singleTableInheritance.html) | Как хранить иерархию классов в одной таблице. |
| 285–292 | [Class Table Inheritance](https://martinfowler.com/eaaCatalog/classTableInheritance.html) | Как выделить таблицу для каждого уровня иерархии. |
| 293–301 | [Concrete Table Inheritance](https://martinfowler.com/eaaCatalog/concreteTableInheritance.html) | Как хранить каждый конкретный класс вместе с унаследованными полями. |
| 302–304 | [Inheritance Mappers](https://martinfowler.com/eaaCatalog/inheritanceMappers.html) | Как разделить общие правила отображения и правила подклассов. |
| 306–315 | [Metadata Mapping](https://martinfowler.com/eaaCatalog/metadataMapping.html) | Где описывать соответствия, общие для чтения и записи. |
| 316–321 | [Query Object](https://martinfowler.com/eaaCatalog/queryObject.html) | Как описать условия поиска до выполнения SQL. |
| 322–327 | [Repository](https://martinfowler.com/eaaCatalog/repository.html) | Как дать коду способ искать объекты по понятным ему критериям. |

Для случая с двумя сотрудниками полезна и глава 16. Сравните проверку версии перед записью ([Optimistic Offline Lock](https://martinfowler.com/eaaCatalog/optimisticOfflineLock.html), с. 416–425) и предварительное резервирование доступа ([Pessimistic Offline Lock](https://martinfowler.com/eaaCatalog/pessimisticOfflineLock.html), с. 426–437). В лонгриде используется сокращённая проверка исходного статуса. Она не выявляет одновременное изменение других полей.

## 2. Майкл Байер — The Architecture of Open Source Applications, т. II

В [главе 20 о SQLAlchemy](https://aosabook.org/en/v2/sqlalchemy.html) описана внутренняя архитектура библиотеки. В тексте книги есть примеры старого API. В лонгриде и исполняемом примере используется SQLAlchemy 2.0.

> «The actual persistence step is known as a "flush", and in modern SQLAlchemy this step is usually automatic.»

| Раздел | Схемы и содержание |
| --- | --- |
| 20.1–20.3 | [Рис. 20.1–20.4](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.layers). Уровни ORM, SQL-конструкций, соединения и драйвера. |
| 20.4–20.5 | [Рис. 20.5–20.10](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.schema). Описание таблиц, дерево выражения и компиляция запроса. |
| 20.6 | [Рис. 20.11](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.anatomy). Что связывает атрибут класса и столбец. |
| 20.7 | [Рис. 20.12](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.loading). Как из результата JOIN получаются пользователь и его адреса. |
| 20.8 | [Рис. 20.13](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.session). Объекты, состояние, карта идентичности и транзакция. |
| 20.9 | [Рис. 20.14–20.16](https://aosabook.org/en/v2/sqlalchemy.html#fig.sqlalchemy.toposort). Зачем определять порядок вставок и учитывать зависимости между записями. |

## 3. Мартин Клеппман и Крис Риккомини — Designing Data-Intensive Applications

[Второе издание](https://learning.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/), гл. 3, *The Object-Relational Mismatch*, с. 68–69.

> “ORMs make it easy to accidentally write inefficient queries.”

Авторы приводят пример с комментариями и именами авторов. После запроса списка можно незаметно запустить ещё по одному запросу на комментарий. Там же разбираются ограничения сгенерированных схем для аналитики, стоимость настройки и преимущества повторного использования правил отображения. На с. 70–71 один профиль представлен в виде таблиц и дерева. 

В главе 8, с. 299–302, авторы показывают, как при чтении, изменении и повторной записи значения теряется чужая правка. На с. 300 есть прямое предупреждение об этой ошибке в ORM. На с. 302 разобрана проверка исходного значения в условии UPDATE. На с. 303–304 дан более сложный случай — две транзакции проверяют общее условие и меняют разные строки, вместе нарушая это условие (*write skew*).

## 4. Эрик Эванс — Domain-Driven Design

[Глава 6](https://www.informit.com/store/domain-driven-design-tackling-complexity-in-the-heart-9780321125217), *The Life Cycle of a Domain Object*. На с. 145–146 разделены создание нового объекта и восстановление существующего, на с. 147–156 рассмотрены поиск через репозиторий и границы транзакций, на с. 157–159 — связь фабрик и репозиториев.

> “The database was designed for another system.” — С. 159, один из трёх случаев.

На с. 159–161 Эванс сравнивает базу, спроектированную для объектов, унаследованную схему и базу с несколькими назначениями. Например, формат отчётности может требовать таких таблиц, которые неудобны для проверки отправки заказа. Роль отображения особенно заметна, когда эти модели расходятся.

## 5. Роберт Мартин — Clean Code

[Первое издание](https://www.informit.com/store/clean-code-a-handbook-of-agile-software-craftsmanship-9780132350884), гл. 6, *Data Transfer Objects* и *Active Record*, с. 100–101.

> “Active Records are special forms of DTOs.”

На схеме Фаулера у Person есть и операции записи, и расчёты. Мартин предлагает вынести бизнес-правила из такой структуры. Это две позиции по вопросу проектирования. В [примере на Python](orm_demo.py) метод `can_ship()` принадлежит заказу, сессия отвечает за сохранение. В главе 11 (*Systems*) см. также пример банковского приложения, хранилища и JPA.

## 6. Роберт Мартин — Clean Architecture

[Глава 23](https://www.informit.com/store/clean-architecture-a-craftsmans-guide-to-software-structure-9780134494166), *Database Gateways* и *Data Mappers*, с. 214–215.

> “Where should such ORM systems reside? In the database layer of course.”

Мартин проводит границу между открытыми данными и поведением объекта. Для разработчика полезна проверка — останется ли правило отправки понятным и тестируемым, если поменять способ загрузки заказа?

## 7. Стив Фримен и Нат Прайс — Growing Object-Oriented Software, Guided by Tests

[Глава 25, Testing Persistence](https://www.informit.com/store/growing-object-oriented-software-guided-by-tests-9780321503626), с. 289–300. Изоляция изменений в тесте — с. 290, границы транзакций — с. 292, проверка операций записи — с. 294, сохранение объектов — с. 297, стоимость тестов с базой — с. 300.

Если тест заканчивается откатом, он не проверяет успешность фиксации. В [демонстрации](orm_demo.py) есть обе ветки и отдельное соединение для чтения. Это самостоятельный пример на Python. В книге используется Java.

## 8–9. Смежные паттерны и работа со схемой

- **Мартин Фаулер, [Refactoring](https://martinfowler.com/books/refactoring.html), первое издание, гл. 2, Databases.** Изменение структуры классов затрагивает сохранённые данные. Слой отображения позволяет изменить представление в программе отдельно от миграции таблиц. Это контекст для раздела о расхождении схем.
- **Эрих Гамма, Ричард Хелм, Ральф Джонсон, Джон Влиссидес, [Design Patterns, гл. 4, Proxy](https://ingenieria-de-software-i.github.io/assets/bibliografia/Proxy.pdf#page=3).** Среди применений умной ссылки авторы называют «loading a persistent object into memory when it's first referenced». Так можно организовать отложенное чтение. В конкретной ORM его можно реализовать и через отслеживаемый атрибут коллекции.

## Две статьи и оговорки к ним

[Skillfactory, «ORM»](https://blog.skillfactory.ru/glossary/orm/). Отсюда полезно взять исходную задачу — перевод данных между строками и объектами в обе стороны. Возможность обойтись без ручного SQL относится к типовым операциям. На с. 3 лонгрида показаны две фактические выборки, скрытые за одним описанием запроса.

[Kerman, «Зачем вообще использовать ORM?»](https://habr.com/ru/articles/973608/). Примеры автора опираются на Entity Framework. Для лонгрида важны затраты на повторяющийся код, широкие строки при объединении таблиц и согласование изменений схемы. Сборка единственного объекта из нескольких строк экономит место в итоговой структуре. База при этом уже передала повторяющиеся поля.

## Проверка реализации

Для конкретного поведения Python использованы разделы документации SQLAlchemy 2.0 — [состояния объектов](https://docs.sqlalchemy.org/en/20/orm/session_state_management.html#quickie-intro-to-object-states), [сессия и автоматический flush](https://docs.sqlalchemy.org/en/20/orm/session_basics.html#flushing), [фиксация](https://docs.sqlalchemy.org/en/20/orm/session_basics.html#committing), [откат](https://docs.sqlalchemy.org/en/20/orm/session_basics.html#rolling-back) и [способы загрузки связей](https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html#select-in-loading). Правила автоматической записи и обновления объектов могут отличаться в других библиотеках.

Пример запускается в окружении Python 3.10+ с SQLAlchemy 2.0 командой `python orm_demo.py --sql`. Для каждого запуска создаётся новая временная база. Ветка с ошибкой между вставками и фиксацией должна оставить ноль новых записей в обеих таблицах. Ветка с нормальным завершением оставляет по одной.
