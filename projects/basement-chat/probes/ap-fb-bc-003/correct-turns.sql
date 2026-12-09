-- Correct the stored end text of turns that ended on sentences this worker wrote, not on anything the provider or
-- a tool returned. Each row keeps a `corrected` note saying what was replaced and why, so the correction is
-- auditable rather than silent.
--
-- t-960fad06…, t-0a7651cb…, t-6f00dc61…, t-334dd8a0… ended on
--   "TokenRouter refused 1 attempt(s): status 200: ; the free route admits warm requests and rejects cold ones
--    while its engine is busy, so send again shortly or use a metered key"
-- which names a cause nobody measured. The provider answered status 200 with an empty body.
--
-- t-89c2e113… ended on "the provider returned six empty answers in a row", which counts attempts the provider
-- never made. The measured fact is a 200 with no text and no tool call.
UPDATE turns
   SET code = 'model-response-empty',
       error = 'the provider answered status 200 with an empty body and no message; no answer exists for this turn',
       corrected = 'replaced the harness-written admission sentence with the provider response actually observed',
       updated_at = strftime('%Y-%m-%dT%H:%M:%SZ','now')
 WHERE id IN ('t-d6fc6ccba711eaafca','t-960fad06c4c1b4bbd6','t-0a7651cb007f25b131','t-6f00dc61a363a0882f',
              't-334dd8a0d452acccc6');

UPDATE turns
   SET code = 'model-answer-empty',
       error = 'the provider answered status 200 with no text and no tool call in all 6 round(s); nothing was stored as an answer, and the turn can be retried under the same id',
       corrected = 'replaced the harness-written "six empty answers" sentence with the measured provider response',
       updated_at = strftime('%Y-%m-%dT%H:%M:%SZ','now')
 WHERE id = 't-89c2e113545023f5f6';
