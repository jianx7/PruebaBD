-- -----------------------------
-- Seeds: tipo_denuncia, status, municipios_qr
-- Usamos ON CONFLICT DO NOTHING para idempotencia
-- -----------------------------

-- tipos de denuncia solicitados
INSERT INTO tipo_denuncia (descripcion) VALUES
('Psicologica'),
('Fisica'),
('Patrimonial'),
('Economica'),
('Sexual'),
('Familiar'),
('Laboral y docente'),
('Institucional'),
('Digital')
ON CONFLICT (descripcion) DO NOTHING;

-- status solicitados
INSERT INTO status (status_id, descripcion) VALUES
(1, 'En revision'),
(2, 'Procesada')
ON CONFLICT (status_id) DO NOTHING;

-- municipios solicitados
INSERT INTO municipios_qr (municipio) VALUES
('Benito Juáres'),
('Cozumel'),
('Felipe Carrillo Puerto'),
('Isla Mujeres'),
('José María Morelos'),
('Lázaro Cárdenas'),
('Othón P. Blanco'),
('Solidaridad'),
('Tulum'),
('Bacalar'),
('Puerto Morelos')
ON CONFLICT (municipio) DO NOTHING;

INSERT INTO rol(rol_id, nombre, descripcion) VALUES
(1, 'denunciante', 'Cuenta para personas que realizan denuncias'),
(2, 'orientador', 'Personal con permisos limitados para revisar denuncias'),
(3, 'usuario', 'Personal administrativo con permisos ampliados')
ON CONFLICT (rol_id) DO NOTHING;

INSERT INTO permiso( nombre, descripcion) VALUES
( 'denuncia:create', 'Crear una denuncia'),
( 'denuncia:view_own ', 'Ver denuncias propias (denunciante)'),
( 'denuncia:view_all', 'Ver todas las denuncias (staff)'),
( 'denuncia:update_status', 'Actualizar estado de una denuncia'),
( 'denuncia:assign', 'Asignar denuncia a un usuario'),
( 'denuncia:comment', 'Agregar comentarios a denuncia'),
( 'user:manage', 'Crear/editar/inactivar cuentas de staff')
ON CONFLICT (permiso_id) DO NOTHING;

INSERT INTO rol_permiso( rol_id, permiso_id) VALUES
(1, 1),
(1, 2),
(2, 3),
(2, 4),
(2, 6),
(3, 3),
(3, 4),
(3, 5),
(3, 6),
(3, 7)
ON CONFLICT (rol_id,permiso_id) DO NOTHING;
