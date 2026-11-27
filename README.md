Импорт json через sql:

INSERT INTO ИМЯ_ТАБЛИЦЫ
SELECT * FROM json_populate_recordset(
    NULL::ИМЯ_ТАБЛИЦЫ,
    $$ СЮДА СОДЕРЖИМОЕ JSON-ФАЙЛА $$
);
