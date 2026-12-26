-- Insertar roles
INSERT INTO usu_rol (nombre) VALUES ('super'), ('admin'), ('user');

-- Insertar usuarios
INSERT INTO usuarios (id_rol, tipo, nombre, apellido, email, contrasena, habilitado)
VALUES 
(1, 'super', 'Super', 'Admin', 'super@admin.com', SHA2('1234', 256), TRUE),
(2, 'admin', 'Admin', 'Uno', 'admin@admin.com', SHA2('1234', 256), TRUE),
(3, 'user', 'Pepe', 'García', 'pepe@correo.com', SHA2('1234', 256), TRUE);

-- Insertar cursos
INSERT INTO cursos (nombre, descripcion, duracion, disponibilidad)
VALUES 
('Curso de Python', 'Curso para aprender Python desde cero.', '10 horas', TRUE),
('APIs con FastAPI', 'Crea y documenta una API REST.', '12 horas', TRUE),
('Diseño web', 'HTML, CSS y accesibilidad.', '8 horas', FALSE),
('Bases de Datos', 'Aprende diseño y consultas SQL.', '15 horas', TRUE);

-- Insertar inscripciones
INSERT INTO inscripciones (id_usuario, id_curso)
VALUES (3, 1), (3, 2);

-- Insertar actividad
INSERT INTO actividad (id_usuario, accion)
VALUES 
(1, 'Creó un curso'),
(2, 'Modificó un usuario'),
(3, 'Se inscribió a un curso');