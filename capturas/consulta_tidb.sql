-- Selecciono mi base en el SQL Editor de TiDB Cloud y ejecuto estas consultas.
USE mi_crud;
SHOW TABLES;
SHOW TABLES FROM mi_crud LIKE 'miapp_%';
SELECT id, nombre, valor, fecha_creacion, activo FROM miapp_dato ORDER BY id;
SELECT id, nombre, precio, stock, disponible FROM miapp_producto ORDER BY id;
