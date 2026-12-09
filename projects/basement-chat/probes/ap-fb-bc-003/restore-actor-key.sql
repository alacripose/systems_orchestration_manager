-- The event row needs an actor key so a review can tell this civilian's calls from another's. The key is not a
-- name and the page does not print it. Every row was written by this harness, so every empty actor takes the key.
UPDATE events SET civilian = 'basement-chat-civilian' WHERE civilian = '';
.mode list
select 'empty_actor_rows', count(*) from events where civilian = '';
select 'rows_with_actor_key', count(*) from events where civilian = 'basement-chat-civilian';
select 'distinct_actors', count(distinct civilian) from events;
