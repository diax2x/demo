from dataclasses import dataclass
from hashlib import sha256
from os import getenv
from pathlib import Path
from random import sample

import psycopg
import streamlit as st
from psycopg.rows import dict_row

DB = getenv("MODULE4_DSN", "host=localhost dbname=V4 user=postgres connect_timeout=3")
PICTURE = [1, 2, 3, 4]
WRONG = "Вы ввели неверный логин или пароль. Пожалуйста проверьте ещё раз введенные данные"
BLOCKED = "Вы заблокированы. Обратитесь к администратору"
state = st.session_state

@dataclass
class User:
    login: str
    role: str

def query(sql, *values):
    with psycopg.connect(DB, row_factory=dict_row) as db:
        return db.execute(sql, values).fetchall()

def hash_password(password):
    return "sha256:" + sha256(password.encode()).hexdigest()

def message(text, success=False):
    @st.dialog("Успех" if success else "Ошибка", on_dismiss="rerun")
    def dialog():
        render = st.success if success else st.error
        render(text, icon="✅" if success else "❌")
        if st.button("Понятно"):
            st.rerun()
    dialog()

def login():
    if "order" not in state:
        order = sample(PICTURE, 4)
        state.order = order if order != PICTURE else [2, 1, 4, 3]
    columns = st.columns(2)
    for position, tile in enumerate(state.order):
        columns[position % 2].image(Path(__file__).with_name("images") / f"{tile}.png", caption=f"Позиция {position + 1}", width=160)
    first = st.selectbox("Первая позиция для обмена", PICTURE) - 1
    second = st.selectbox("Вторая позиция для обмена", PICTURE) - 1
    if st.button("Поменять местами"):
        state.order[first], state.order[second] = state.order[second], state.order[first]
        st.rerun()
    name = st.text_input("Логин", max_chars=50).strip()
    password = st.text_input("Пароль", type="password", max_chars=200)
    if not st.button("Войти"):
        return
    if not name or not password:
        return message("Заполните логин и пароль.")
    solved = state.pop("order") == PICTURE
    rows = query("SELECT password_hash,is_blocked FROM public.users WHERE login=%s", name)
    if not rows or rows[0]["is_blocked"]:
        return message(BLOCKED if rows else WRONG)
    if solved and rows[0]["password_hash"] == hash_password(password):
        updated = query("UPDATE public.users SET failed_attempts=0 WHERE login=%s AND NOT is_blocked RETURNING login", name)
        if not updated:
            return message(BLOCKED)
        state.login = name
        return message("Вы успешно авторизовались", True)
    rows = query("UPDATE public.users SET failed_attempts=failed_attempts+1,is_blocked=failed_attempts+1>=3 WHERE login=%s AND NOT is_blocked RETURNING is_blocked", name)
    if not rows or rows[0]["is_blocked"]:
        return message(BLOCKED)
    message(WRONG if solved else "Капча собрана неверно. Соберите новую картинку и повторите вход.")

def admin():
    st.dataframe(query('SELECT login AS "Логин", role AS "Роль", is_blocked AS "Заблокирован" FROM public.users ORDER BY login'), hide_index=True)
    action = st.selectbox("Действие", ["Добавить", "Изменить", "Разблокировать"])
    name = st.text_input("Логин пользователя", max_chars=50).strip()
    if action == "Изменить":
        new_name = st.text_input("Новый логин (для изменения)", max_chars=50).strip()
    if action != "Разблокировать":
        password = st.text_input("Новый пароль (необязательно)", type="password", max_chars=200)
        role = st.selectbox("Роль", ["user", "admin"])
    if not st.button("Выполнить"):
        return
    if not name:
        return message("Введите логин пользователя.")
    if action == "Добавить":
        rows = query("INSERT INTO public.users(login,password_hash,role) VALUES(%s,%s,%s) RETURNING login", name, hash_password(password or "12345"), role)
    elif action == "Изменить":
        if name == state.login:
            return message("Для изменения выберите другого пользователя.")
        rows = query("UPDATE public.users SET login=%s,role=%s,password_hash=COALESCE(%s,password_hash) WHERE login=%s RETURNING login", new_name or name, role, hash_password(password) if password else None, name)
    else:
        rows = query("UPDATE public.users SET is_blocked=FALSE,failed_attempts=0 WHERE login=%s RETURNING login", name)
    if not rows:
        return message("Пользователь не найден. Проверьте логин.")
    message("Пользователь добавлен" if action == "Добавить" else "Действие выполнено", True)

st.set_page_config(page_title="ООО «Два сеньора»", layout="wide")
st.title("ООО «Два сеньора»")
try:
    rows = query("SELECT login,role FROM public.users WHERE login=%s AND NOT is_blocked", state.login) if "login" in state else []
    if rows:
        user = User(**rows[0])
        st.subheader("Панель администратора" if user.role == "admin" else "Рабочий стол")
        st.write("Здравствуйте,", user.login, "Роль:", user.role)
        st.button("Выйти", on_click=state.clear)
        if user.role == "admin":
            admin()
    else:
        state.pop("login", None)
        login()
except psycopg.errors.UniqueViolation:
    message("Пользователь с таким логином уже существует. Выберите другой логин.")
except psycopg.Error:
    message("Ошибка PostgreSQL. Проверьте подключение и таблицу public.users.")
