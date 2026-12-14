"""Примеры к лонгриду «Как ORM сохраняет заказ».

Python 3.10+ и SQLAlchemy 2.0. Запуск в отдельном виртуальном окружении:
    python -m pip install "SQLAlchemy>=2.0,<2.1"
    python orm_demo.py
Для вывода фактического SQL передайте --sql. База создаётся во временной папке.
"""
from __future__ import annotations

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import ForeignKey, URL, create_engine, event, func, inspect, select, update
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, selectinload


class Base(DeclarativeBase):
    pass


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    orders: Mapped[list[Order]] = relationship(back_populates="customer")


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    status: Mapped[str]
    customer: Mapped[Customer] = relationship(back_populates="orders")
    items: Mapped[list[Item]] = relationship(order_by="Item.id")

    def can_ship(self) -> bool:
        return (self.status == "paid" and bool(self.items)
                and all(item.packed for item in self.items))


class Item(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    name: Mapped[str]
    packed: Mapped[bool]


class OrderEvent(Base):
    __tablename__ = "order_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    kind: Mapped[str]


def run(path: Path) -> None:
    engine = create_engine(URL.create("sqlite", database=str(path)))
    sql: list[str] = []

    @event.listens_for(engine, "connect")
    def enable_fk(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")

    @event.listens_for(engine, "before_cursor_execute")
    def log(_, __, statement, params, ___, ____):
        sql.append(statement.split()[0].upper())
        if "--sql" in sys.argv:
            print(" ".join(statement.split()), params)

    Base.metadata.create_all(engine)
    with Session(engine) as session, session.begin():
        session.add_all(Customer(id=i) for i in range(1, 11))
        session.add(Order(id=1, customer_id=1, status="paid", items=[
            Item(id=i, name=name, packed=True)
            for i, name in enumerate(("Книга", "Карандаш", "Блокнот"), 1)
        ]))

    def saved_status():
        # На каждом шаге читаем заново через отдельное соединение.
        with engine.connect() as conn:
            return conn.scalar(select(Order.status).where(Order.id == 1))

    with Session(engine) as session:
        sql.clear()
        stmt = select(Order).where(Order.id == 1).options(selectinload(Order.items))
        order = session.scalars(stmt).one()
        assert [item.name for item in order.items] == ["Книга", "Карандаш", "Блокнот"]
        assert order.can_ship()
        assert sql == ["SELECT", "SELECT"]
        order.status = "shipped"
        same_order = session.get(Order, 1)
        assert same_order is order and same_order.status == "shipped"
        assert sql == ["SELECT", "SELECT"]
        print("Заказ № 1, три позиции. Два SELECT, повторный get() без SQL.")
        assert order in session.dirty and sql.count("UPDATE") == 0
        # Используем Connection, чтобы чтение не вызвало автоматический flush.
        def current_status():
            return session.connection().scalar(select(Order.status).where(Order.id == 1))

        for label, expected in (("После присваивания", "paid"), ("После flush", "shipped")):
            if expected == "shipped":
                session.flush()
            here, other = current_status(), saved_status()
            assert (order.status, here, other) == ("shipped", expected, "paid")
            print(f"{label}. Объект / своя транзакция / другое соединение: {order.status} / {here} / {other}")
        session.rollback()
        assert inspect(order).expired
        assert order.status == saved_status() == "paid"
        print("После rollback и перечитывания — paid.")
        # Повторяем смену статуса, на этот раз с фиксацией.
        order.status = "shipped"
        assert saved_status() == "paid"
        session.flush()
        assert current_status() == "shipped" and saved_status() == "paid"
        session.commit()
        assert saved_status() == "shipped"
        print("После commit() покупатель видит shipped.")

    # Если второй шаг не удался, обе записи должны исчезнуть.
    class FailedStep(Exception):
        pass

    for fail in (True, False):
        try:
            with Session(engine) as session, session.begin():
                order = Order(customer_id=1, status="new")
                assert inspect(order).transient
                session.add(order)
                assert order.id is None and inspect(order).pending
                session.flush()
                number = order.id
                assert number == 2 and inspect(order).persistent
                before = sql.count("INSERT")
                session.add(OrderEvent(order_id=number, kind="created"))
                if fail:
                    session.flush()
                    raise FailedStep
            # При успешном выходе commit() сам отправляет INSERT события.
            assert sql.count("INSERT") == before + 1
        except FailedStep:
            pass
        with Session(engine) as reader:
            exists = reader.get(Order, number) is not None
            events = reader.scalar(select(func.count()).select_from(OrderEvent)
                                   .where(OrderEvent.order_id == number))
            assert (exists, events) == (not fail, int(not fail))
            print(f"Заказ № {number} и событие после", "ошибки" if fail else "успеха", int(exists), events)

    for eager in (False, True):
        with Session(engine) as session:
            stmt = select(Customer)
            if eager:
                stmt = stmt.options(selectinload(Customer.orders))
            sql.clear()
            customers = session.scalars(stmt).all()
            count = sum(len(c.orders) for c in customers)
            n = sql.count("SELECT")
            assert (len(customers), count, n) == (10, 2, 2 if eager else 11)
            print("Пакетная загрузка" if eager else "Ленивая загрузка", n, "SELECT")

    # Две попытки выполнить один переход. Условие проверяет сама БД.
    def transition(target: str):
        with engine.begin() as conn:
            return conn.execute(update(Order).where(
                Order.id == 1, Order.status == "shipped").values(status=target)).rowcount

    assert transition("delivered") == 1 and transition("returned") == 0
    assert saved_status() == "delivered"
    print("Повторная попытка сменить уже изменённый статус затронула 0 строк.")
    engine.dispose()


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        run(Path(tmp) / "orders.sqlite")
