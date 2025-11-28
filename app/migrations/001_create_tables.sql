-- app/migrations/001_create_base_tables.sql
-- -----------------------------
-- Crear tablas base (idempotente: IF NOT EXISTS)
-- Incluye: account, rol, permiso, account_rol, municipios_qr, tipo_denuncia,
-- status, denunciante_profile, staff_profile, audit_log, password_reset_token,
-- refresh_token, denuncia_new, denuncia_asignacion, denuncia_comentario,
-- denuncia_tipo, rol_permiso
-- -----------------------------

-- --------------------------------------------------
-- Tabla: account
-- Usuarios / cuentas del sistema
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.account (
  account_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email character varying(255) NOT NULL UNIQUE,
  password_hash text NOT NULL,
  is_active boolean NOT NULL DEFAULT true,
  email_verified boolean NOT NULL DEFAULT false,
  failed_attempts smallint NOT NULL DEFAULT 0,
  locked_until timestamp with time zone,
  created_at timestamp with time zone NOT NULL DEFAULT now(),
  last_login timestamp with time zone,
  token_version integer NOT NULL DEFAULT 0,
  name_account character varying(200)
);

-- --------------------------------------------------
-- Tabla: rol
-- Roles del sistema
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.rol (
  rol_id smallint PRIMARY KEY,
  nombre character varying(100) NOT NULL UNIQUE,
  descripcion text
);

-- --------------------------------------------------
-- Tabla: permiso
-- (se crea porque rol_permiso referencia permiso)
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.permiso (
  permiso_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre character varying(200) NOT NULL UNIQUE,
  descripcion text
);

-- --------------------------------------------------
-- Tabla: account_rol
-- Relación many-to-many account <-> rol
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.account_rol (
  account_id integer NOT NULL,
  rol_id smallint NOT NULL,
  asignado_en timestamp with time zone NOT NULL DEFAULT now(),
  PRIMARY KEY (account_id, rol_id),
  FOREIGN KEY (account_id) REFERENCES public.account(account_id) ON DELETE CASCADE,
  FOREIGN KEY (rol_id) REFERENCES public.rol(rol_id) ON DELETE CASCADE
);

-- --------------------------------------------------
-- Tabla: municipios_qr
-- Catálogo de municipios
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.municipios_qr (
  municipio_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  municipio character varying(100) NOT NULL UNIQUE
);

-- --------------------------------------------------
-- Tabla: tipo_denuncia
-- Catálogo de tipos de denuncia
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.tipo_denuncia (
  tipo_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  descripcion character varying(200) NOT NULL UNIQUE
);

-- --------------------------------------------------
-- Tabla: status
-- Catálogo de estatus
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.status (
  status_id smallint PRIMARY KEY,
  descripcion character varying(100) NOT NULL UNIQUE
);

-- --------------------------------------------------
-- Tabla: denunciante_profile
-- Perfil del denunciante (vinculado a account)
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.denunciante_profile (
  denunciante_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id integer NOT NULL UNIQUE,
  nombre character varying(200) NOT NULL,
  primer_apellido character varying(200) NOT NULL,
  segundo_apellido character varying(200),
  fecha_nacimiento date,
  curp character varying(18) UNIQUE,
  FOREIGN KEY (account_id) REFERENCES public.account(account_id) ON DELETE CASCADE
);

-- --------------------------------------------------
-- Tabla: staff_profile
-- Perfil del personal (staff)
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.staff_profile (
  staff_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id integer NOT NULL UNIQUE,
  nombre character varying(200) NOT NULL,
  puesto character varying(100),
  FOREIGN KEY (account_id) REFERENCES public.account(account_id) ON DELETE CASCADE
);

-- --------------------------------------------------
-- Tabla: audit_log
-- Registro de auditoría
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.audit_log (
  audit_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  account_id integer,
  action text NOT NULL,
  resource text NOT NULL,
  created_at timestamp with time zone NOT NULL DEFAULT now(),
  meta jsonb,
  ip_address inet,
  user_agent text,
  FOREIGN KEY (account_id) REFERENCES public.account(account_id)
);

CREATE INDEX IF NOT EXISTS idx_audit_account ON public.audit_log (account_id);
CREATE INDEX IF NOT EXISTS idx_audit_action ON public.audit_log (action);

-- --------------------------------------------------
-- Tabla: password_reset_token
-- Tokens para recuperación de contraseña
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.password_reset_token (
  token text PRIMARY KEY,
  account_id integer NOT NULL,
  expires_at timestamp with time zone NOT NULL,
  used boolean DEFAULT false,
  FOREIGN KEY (account_id) REFERENCES public.account(account_id) ON DELETE CASCADE
);

-- --------------------------------------------------
-- Tabla: refresh_token
-- (token de refresco, si tu app lo usa; es referenciada en earlier schema)
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.refresh_token (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id integer NOT NULL,
    jti_hash text NOT NULL,
    created_at timestamp with time zone NOT NULL DEFAULT now(),
    expires_at timestamp with time zone,
    revoked boolean DEFAULT false,
    replaced_by integer,
    FOREIGN KEY (account_id) REFERENCES public.account(account_id) ON DELETE CASCADE,
    UNIQUE(account_id, jti_hash)
);

-- Índice para búsqueda por account
CREATE INDEX IF NOT EXISTS idx_refresh_token_account ON public.refresh_token (account_id);

-- --------------------------------------------------
-- Tabla: denuncia_new
-- Nueva tabla de denuncias (estructura limpia)
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.denuncia_new (
  denuncia_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  folio character varying(100),
  municipio_id integer,
  descripcion_hechos text,
  fecha_registro timestamp with time zone NOT NULL DEFAULT now(),
  fecha_hechos date,
  status_id smallint NOT NULL,
  asignado_a integer,
  denunciante_id integer,
  tipo_denuncia_id integer,
  CONSTRAINT chk_denuncia_new_fecha_hechos CHECK (fecha_hechos IS NULL OR fecha_hechos <= now()::date),
  FOREIGN KEY (municipio_id) REFERENCES public.municipios_qr(municipio_id),
  FOREIGN KEY (status_id) REFERENCES public.status(status_id),
  FOREIGN KEY (asignado_a) REFERENCES public.account(account_id) ON DELETE SET NULL,
  FOREIGN KEY (denunciante_id) REFERENCES public.denunciante_profile(denunciante_id) ON DELETE RESTRICT,
  FOREIGN KEY (tipo_denuncia_id) REFERENCES public.tipo_denuncia(tipo_id) ON DELETE RESTRICT
);

CREATE UNIQUE INDEX IF NOT EXISTS denuncia_new_folio_key ON public.denuncia_new (folio);
CREATE INDEX IF NOT EXISTS idx_denuncia_new_asignado ON public.denuncia_new (asignado_a);
CREATE INDEX IF NOT EXISTS idx_denuncia_new_denunciante ON public.denuncia_new (denunciante_id);
CREATE INDEX IF NOT EXISTS idx_denuncia_new_fecha ON public.denuncia_new (fecha_registro);
CREATE INDEX IF NOT EXISTS idx_denuncia_new_status ON public.denuncia_new (status_id);

-- --------------------------------------------------
-- Tabla: denuncia_asignacion
-- Historial de asignaciones a orientadores/staff
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.denuncia_asignacion (
  asignacion_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  denuncia_id integer NOT NULL,
  asignado_a integer NOT NULL,
  asignado_por integer,
  asignado_en timestamp with time zone NOT NULL DEFAULT now(),
  FOREIGN KEY (denuncia_id) REFERENCES public.denuncia_new(denuncia_id) ON DELETE CASCADE,
  FOREIGN KEY (asignado_a) REFERENCES public.account(account_id),
  FOREIGN KEY (asignado_por) REFERENCES public.account(account_id)
);

-- --------------------------------------------------
-- Tabla: denuncia_comentario
-- Comentarios relacionados a una denuncia
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.denuncia_comentario (
  comentario_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  denuncia_id integer NOT NULL,
  creado_por integer,
  texto text NOT NULL,
  creado_en timestamp with time zone NOT NULL DEFAULT now(),
  FOREIGN KEY (denuncia_id) REFERENCES public.denuncia_new(denuncia_id) ON DELETE CASCADE,
  FOREIGN KEY (creado_por) REFERENCES public.account(account_id)
);

-- --------------------------------------------------
-- Tabla: denuncia_tipo
-- Relación denuncia <-> tipo_denuncia (si necesitas múltiple)
-- --------------------------------------------------
--CREATE TABLE IF NOT EXISTS public.denuncia_tipo (
  --denuncia_id integer NOT NULL,
  --tipo_id integer NOT NULL,
  --PRIMARY KEY (denuncia_id, tipo_id),
  --FOREIGN KEY (denuncia_id) 
    --REFERENCES public.denuncia_new(denuncia_id) 
    --ON DELETE CASCADE,
  --FOREIGN KEY (tipo_id) 
    --REFERENCES public.tipo_denuncia(tipo_id) 
    --ON DELETE RESTRICT # Ya no se ocupará esta tabla
--);--------


-- --------------------------------------------------
-- Tabla: rol_permiso
-- Asociación rol <-> permiso
-- --------------------------------------------------
CREATE TABLE IF NOT EXISTS public.rol_permiso (
  rol_id smallint NOT NULL,
  permiso_id integer NOT NULL,
  PRIMARY KEY (rol_id, permiso_id),
  FOREIGN KEY (rol_id) REFERENCES public.rol(rol_id) ON DELETE CASCADE,
  FOREIGN KEY (permiso_id) REFERENCES public.permiso(permiso_id) ON DELETE CASCADE
);

-- --------------------------------------------------
-- Índices útiles adicionales (si no existen)
-- --------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_account_email ON public.account (email);
CREATE INDEX IF NOT EXISTS idx_denuncia_asignacion_denuncia ON public.denuncia_asignacion (denuncia_id);
CREATE INDEX IF NOT EXISTS idx_denuncia_comentario_denuncia ON public.denuncia_comentario (denuncia_id);

-- End of file
