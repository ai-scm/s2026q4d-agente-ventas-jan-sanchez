CREATE TABLE IF NOT EXISTS ventas (
    id VARCHAR(10) PRIMARY KEY,
    vendedor VARCHAR(100) NOT NULL,
    sede VARCHAR(100) NOT NULL,
    producto VARCHAR(100) NOT NULL,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio NUMERIC(12, 2) NOT NULL CHECK (precio >= 0),
    fecha DATE NOT NULL
);

-- Consultas:

-- “Top 5 productos más vendidos en Medellín”
SELECT producto, SUM(cantidad) AS total_vendido FROM ventas
WHERE sede = 'Medellín'
GROUP BY producto 
ORDER BY total_vendido DESC LIMIT 5;

-- Guarda las ventas por vendedor en un archivo CSV

SELECT vendedor, SUM(cantidad*precio) AS total_ventas FROM ventas
GROUP BY vendedor;

-- “Quién fue el vendedor con más ventas en Bogotá”
SELECT vendedor, SUM(cantidad * precio) AS total_ventas FROM ventas
WHERE sede = 'Bogotá'
GROUP BY vendedor
ORDER BY total_ventas DESC LIMIT 1;
