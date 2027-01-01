# Async connection pool demo

Runs the same Postgres query two ways and prints the median time of each:

1. **Without a pool:** open a connection, run the query, close the connection.
2. **With a pool:** borrow an open connection from psycopg's `AsyncConnectionPool`, run the query, give it back.

A new connection needs several network round trips (TCP, TLS, sign-in) before its first query. The pool does not make connecting faster. It reuses connections, so most requests skip that step. The farther the database, the more time this saves.

## Run it

Needs Python 3.10+ and a Postgres database you can reach, for example a Supabase project.

1. Set a password in `schema.sql`, then run the file on your database, for example in the Supabase SQL editor. It creates one table with one row, and a user that can only read it.
2. Install the driver:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python3 -m pip install -r requirements.txt
   ```

3. Run the script:

   ```bash
   read -rs DB_PASSWORD && export DB_PASSWORD   # type the password, then Enter
   DB_HOST=<pooler host> DB_USER=pool_demo_reader.<project ref> python3 pool_demo.py
   ```

In Supabase, the host and the project ref are under "Connect", in the transaction pooler string. For another Postgres, set `DB_USER=pool_demo_reader` and `DB_PORT=5432`. A local one without TLS also needs `DB_SSLMODE=disable`.

## Clean up

```sql
drop schema pool_demo cascade;
drop role pool_demo_reader;
```

## License

MIT, see [LICENSE](LICENSE).
