-- Criação do role avaliador (executado antes dos demais scripts de init)

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'avaliador') THEN
        CREATE ROLE avaliador
            WITH LOGIN PASSWORD 'avaliador123'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE northwind TO avaliador;
GRANT USAGE  ON SCHEMA public TO avaliador;
GRANT CREATE ON SCHEMA public TO avaliador;

GRANT SELECT ON ALL TABLES    IN SCHEMA public TO avaliador;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO avaliador;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES    TO avaliador;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON SEQUENCES TO avaliador;
