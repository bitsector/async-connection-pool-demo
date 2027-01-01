-- Demo table and a read-only user for pool_demo.py.
-- Replace the password before you run this.
-- Remove it all with:
--   drop schema pool_demo cascade;
--   drop role pool_demo_reader;
create role pool_demo_reader login password 'CHANGE_ME';

create schema pool_demo;

create table pool_demo.greeting (
  greeting_id int primary key,
  message text not null
);

insert into pool_demo.greeting (greeting_id, message)
values (1, 'hello from Postgres');

grant usage on schema pool_demo to pool_demo_reader;
grant select on pool_demo.greeting to pool_demo_reader;
alter table pool_demo.greeting enable row level security;
create policy read_greeting on pool_demo.greeting for select to pool_demo_reader using (true);
