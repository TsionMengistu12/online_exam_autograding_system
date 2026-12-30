\set ON_ERROR_STOP on

-- The bootstrap login is PostgreSQL's protected cluster superuser (OID 10),
-- so REASSIGN OWNED fails when it reaches system-owned objects. Transfer only
-- application relations in non-system schemas instead; this is safe to rerun.
SELECT format(
    CASE c.relkind
        WHEN 'S' THEN 'ALTER SEQUENCE %I.%I OWNER TO %I'
        ELSE 'ALTER TABLE %I.%I OWNER TO %I'
    END,
    n.nspname,
    c.relname,
    :'service_user'
)
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE c.relowner = (SELECT oid FROM pg_roles WHERE rolname = :'root_user')
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S')
  AND n.nspname <> 'information_schema'
  AND n.nspname NOT LIKE 'pg\_%' ESCAPE '\'
  AND NOT EXISTS (
      SELECT 1
      FROM pg_depend AS d
      WHERE d.classid = 'pg_class'::regclass
        AND d.objid = c.oid
        AND d.deptype = 'e'
  )
ORDER BY n.nspname, c.relname
\gexec
SELECT format('ALTER DATABASE postgres OWNER TO %I', :'root_user') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'root_db', :'root_user') \gexec
