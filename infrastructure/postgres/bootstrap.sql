\set ON_ERROR_STOP on

SELECT format('CREATE ROLE %I LOGIN', :'auth_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'auth_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'auth_user', :'auth_password') \gexec

SELECT format('CREATE ROLE %I LOGIN', :'question_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'question_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'question_user', :'question_password') \gexec

SELECT format('CREATE ROLE %I LOGIN', :'exam_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'exam_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'exam_user', :'exam_password') \gexec

SELECT format('CREATE ROLE %I LOGIN', :'attempt_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'attempt_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'attempt_user', :'attempt_password') \gexec

SELECT format('CREATE ROLE %I LOGIN', :'grading_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'grading_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'grading_user', :'grading_password') \gexec

SELECT format('CREATE ROLE %I LOGIN', :'notification_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'notification_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'notification_user', :'notification_password') \gexec

SELECT format('CREATE ROLE %I LOGIN', :'reporting_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'reporting_user') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'reporting_user', :'reporting_password') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'auth_db', :'auth_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'auth_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'auth_db', :'auth_user') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'question_db', :'question_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'question_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'question_db', :'question_user') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'exam_db', :'exam_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'exam_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'exam_db', :'exam_user') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'attempt_db', :'attempt_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'attempt_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'attempt_db', :'attempt_user') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'grading_db', :'grading_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'grading_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'grading_db', :'grading_user') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'notification_db', :'notification_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'notification_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'notification_db', :'notification_user') \gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'reporting_db', :'reporting_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'reporting_db') \gexec
SELECT format('ALTER DATABASE %I OWNER TO %I', :'reporting_db', :'reporting_user') \gexec

SELECT format('REVOKE CONNECT ON DATABASE %I FROM PUBLIC', datname)
FROM pg_database
WHERE datallowconn AND datname NOT IN ('template0', 'template1') \gexec

SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'auth_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'auth_db', :'auth_user') \gexec
SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'question_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'question_db', :'question_user') \gexec
SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'exam_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'exam_db', :'exam_user') \gexec
SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'attempt_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'attempt_db', :'attempt_user') \gexec
SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'grading_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'grading_db', :'grading_user') \gexec
SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'notification_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'notification_db', :'notification_user') \gexec
SELECT format('REVOKE ALL PRIVILEGES ON DATABASE %I FROM PUBLIC', :'reporting_db') \gexec
SELECT format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', :'reporting_db', :'reporting_user') \gexec
