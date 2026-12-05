-- ============================================================================
-- CheckDent - Hardening de Seguridad (RLS) e Índices en Supabase PostgreSQL
-- ============================================================================
-- CUÁNDO EJECUTARLO:
--   Ejecuta este script en el SQL Editor de Supabase DESPUÉS de correr:
--     python manage.py migrate
--     python manage.py poblar_datos
--
-- QUÉ HACE:
--   1. Habilita Row Level Security (RLS) en TODAS las tablas del esquema `public`
--      (incluyendo `auth_user`, `django_session` y las tablas de CheckDent) para
--      que la Data API pública de Supabase (`anon`/`authenticated`) NO pueda
--      leer ni modificar datos directamente. Django (rol `postgres`) sigue
--      funcionando sin interrupciones.
--   2. Agrega índices compuestos/parciales optimizados para las consultas más
--      frecuentes del catálogo de tratamientos y la agenda clínica.
-- ============================================================================

-- 1. Activar RLS en todas las tablas existentes dentro del esquema public
DO $$
DECLARE
    tbl record;
BEGIN
    FOR tbl IN
        SELECT tablename
        FROM pg_tables
        WHERE schemaname = 'public'
    LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY;', tbl.tablename);
    END LOOP;
END $$;

-- 2. Defensa en profundidad: revocar privilegios directos de anon y authenticated
--    sobre tablas gestionadas exclusivamente por el backend Django
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;

-- 3. Índices de rendimiento para consultas frecuentes en PostgreSQL
CREATE INDEX IF NOT EXISTS idx_tratamientos_vigentes_estado
    ON public.core_tratamientoodontologico (estado, arancel)
    WHERE vigente = true;

CREATE INDEX IF NOT EXISTS idx_bloques_disponibles_fecha
    ON public.disponibilidad_bloquedisponibilidad (fecha, hora_inicio)
    WHERE estado = 'disponible';

CREATE INDEX IF NOT EXISTS idx_bloques_dentista_fecha
    ON public.disponibilidad_bloquedisponibilidad (dentista_id, fecha);

CREATE INDEX IF NOT EXISTS idx_citas_estado
    ON public.citas_cita (estado);

CREATE INDEX IF NOT EXISTS idx_pacientes_apellidos_nombres
    ON public.citas_paciente (apellidos, nombres);
