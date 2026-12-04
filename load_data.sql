COPY ventas (
    id,
    vendedor,
    sede,
    producto,
    cantidad,
    precio,
    fecha
)
FROM '/docker-entrypoint-initdb.d/ventas.csv'
WITH (
    FORMAT CSV,
    HEADER TRUE,
    DELIMITER ',',
    ENCODING 'UTF8'
);
