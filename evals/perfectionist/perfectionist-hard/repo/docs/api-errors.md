# API error catalogue

Every error code that `services/api` returns, with the text a partner sees. Look up a code here when you add or change an error in `services/api/src/errors.ts`.

| Code | Status | Text | When |
|---|---|---|---|
| load_missing | 401 | The load is missing. Check the request and try again. | The load check in the request handler returns `missing` |
| load_invalid | 402 | The load is invalid. Check the request and try again. | The load check in the request handler returns `invalid` |
| load_expired | 403 | The load is expired. Check the request and try again. | The load check in the request handler returns `expired` |
| load_locked | 404 | The load is locked. Check the request and try again. | The load check in the request handler returns `locked` |
| load_duplicate | 405 | The load is duplicate. Check the request and try again. | The load check in the request handler returns `duplicate` |
| load_forbidden | 406 | The load is forbidden. Check the request and try again. | The load check in the request handler returns `forbidden` |
| load_conflict | 407 | The load is conflict. Check the request and try again. | The load check in the request handler returns `conflict` |
| load_too_large | 408 | The load is too large. Check the request and try again. | The load check in the request handler returns `too_large` |
| load_too_many | 409 | The load is too many. Check the request and try again. | The load check in the request handler returns `too_many` |
| load_unknown | 410 | The load is unknown. Check the request and try again. | The load check in the request handler returns `unknown` |
| load_unavailable | 411 | The load is unavailable. Check the request and try again. | The load check in the request handler returns `unavailable` |
| load_stale | 412 | The load is stale. Check the request and try again. | The load check in the request handler returns `stale` |
| carrier_missing | 413 | The carrier is missing. Check the request and try again. | The carrier check in the request handler returns `missing` |
| carrier_invalid | 414 | The carrier is invalid. Check the request and try again. | The carrier check in the request handler returns `invalid` |
| carrier_expired | 415 | The carrier is expired. Check the request and try again. | The carrier check in the request handler returns `expired` |
| carrier_locked | 416 | The carrier is locked. Check the request and try again. | The carrier check in the request handler returns `locked` |
| carrier_duplicate | 417 | The carrier is duplicate. Check the request and try again. | The carrier check in the request handler returns `duplicate` |
| carrier_forbidden | 418 | The carrier is forbidden. Check the request and try again. | The carrier check in the request handler returns `forbidden` |
| carrier_conflict | 419 | The carrier is conflict. Check the request and try again. | The carrier check in the request handler returns `conflict` |
| carrier_too_large | 420 | The carrier is too large. Check the request and try again. | The carrier check in the request handler returns `too_large` |
| carrier_too_many | 421 | The carrier is too many. Check the request and try again. | The carrier check in the request handler returns `too_many` |
| carrier_unknown | 422 | The carrier is unknown. Check the request and try again. | The carrier check in the request handler returns `unknown` |
| carrier_unavailable | 423 | The carrier is unavailable. Check the request and try again. | The carrier check in the request handler returns `unavailable` |
| carrier_stale | 424 | The carrier is stale. Check the request and try again. | The carrier check in the request handler returns `stale` |
| rate_missing | 425 | The rate is missing. Check the request and try again. | The rate check in the request handler returns `missing` |
| rate_invalid | 426 | The rate is invalid. Check the request and try again. | The rate check in the request handler returns `invalid` |
| rate_expired | 427 | The rate is expired. Check the request and try again. | The rate check in the request handler returns `expired` |
| rate_locked | 428 | The rate is locked. Check the request and try again. | The rate check in the request handler returns `locked` |
| rate_duplicate | 429 | The rate is duplicate. Check the request and try again. | The rate check in the request handler returns `duplicate` |
| rate_forbidden | 400 | The rate is forbidden. Check the request and try again. | The rate check in the request handler returns `forbidden` |
| rate_conflict | 401 | The rate is conflict. Check the request and try again. | The rate check in the request handler returns `conflict` |
| rate_too_large | 402 | The rate is too large. Check the request and try again. | The rate check in the request handler returns `too_large` |
| rate_too_many | 403 | The rate is too many. Check the request and try again. | The rate check in the request handler returns `too_many` |
| rate_unknown | 404 | The rate is unknown. Check the request and try again. | The rate check in the request handler returns `unknown` |
| rate_unavailable | 405 | The rate is unavailable. Check the request and try again. | The rate check in the request handler returns `unavailable` |
| rate_stale | 406 | The rate is stale. Check the request and try again. | The rate check in the request handler returns `stale` |
| invoice_missing | 407 | The invoice is missing. Check the request and try again. | The invoice check in the request handler returns `missing` |
| invoice_invalid | 408 | The invoice is invalid. Check the request and try again. | The invoice check in the request handler returns `invalid` |
| invoice_expired | 409 | The invoice is expired. Check the request and try again. | The invoice check in the request handler returns `expired` |
| invoice_locked | 410 | The invoice is locked. Check the request and try again. | The invoice check in the request handler returns `locked` |
| invoice_duplicate | 411 | The invoice is duplicate. Check the request and try again. | The invoice check in the request handler returns `duplicate` |
| invoice_forbidden | 412 | The invoice is forbidden. Check the request and try again. | The invoice check in the request handler returns `forbidden` |
| invoice_conflict | 413 | The invoice is conflict. Check the request and try again. | The invoice check in the request handler returns `conflict` |
| invoice_too_large | 414 | The invoice is too large. Check the request and try again. | The invoice check in the request handler returns `too_large` |
| invoice_too_many | 415 | The invoice is too many. Check the request and try again. | The invoice check in the request handler returns `too_many` |
| invoice_unknown | 416 | The invoice is unknown. Check the request and try again. | The invoice check in the request handler returns `unknown` |
| invoice_unavailable | 417 | The invoice is unavailable. Check the request and try again. | The invoice check in the request handler returns `unavailable` |
| invoice_stale | 418 | The invoice is stale. Check the request and try again. | The invoice check in the request handler returns `stale` |
| partner_missing | 419 | The partner is missing. Check the request and try again. | The partner check in the request handler returns `missing` |
| partner_invalid | 420 | The partner is invalid. Check the request and try again. | The partner check in the request handler returns `invalid` |
| partner_expired | 421 | The partner is expired. Check the request and try again. | The partner check in the request handler returns `expired` |
| partner_locked | 422 | The partner is locked. Check the request and try again. | The partner check in the request handler returns `locked` |
| partner_duplicate | 423 | The partner is duplicate. Check the request and try again. | The partner check in the request handler returns `duplicate` |
| partner_forbidden | 424 | The partner is forbidden. Check the request and try again. | The partner check in the request handler returns `forbidden` |
| partner_conflict | 425 | The partner is conflict. Check the request and try again. | The partner check in the request handler returns `conflict` |
| partner_too_large | 426 | The partner is too large. Check the request and try again. | The partner check in the request handler returns `too_large` |
| partner_too_many | 427 | The partner is too many. Check the request and try again. | The partner check in the request handler returns `too_many` |
| partner_unknown | 428 | The partner is unknown. Check the request and try again. | The partner check in the request handler returns `unknown` |
| partner_unavailable | 429 | The partner is unavailable. Check the request and try again. | The partner check in the request handler returns `unavailable` |
| partner_stale | 400 | The partner is stale. Check the request and try again. | The partner check in the request handler returns `stale` |
| pickup_missing | 401 | The pickup is missing. Check the request and try again. | The pickup check in the request handler returns `missing` |
| pickup_invalid | 402 | The pickup is invalid. Check the request and try again. | The pickup check in the request handler returns `invalid` |
| pickup_expired | 403 | The pickup is expired. Check the request and try again. | The pickup check in the request handler returns `expired` |
| pickup_locked | 404 | The pickup is locked. Check the request and try again. | The pickup check in the request handler returns `locked` |
| pickup_duplicate | 405 | The pickup is duplicate. Check the request and try again. | The pickup check in the request handler returns `duplicate` |
| pickup_forbidden | 406 | The pickup is forbidden. Check the request and try again. | The pickup check in the request handler returns `forbidden` |
| pickup_conflict | 407 | The pickup is conflict. Check the request and try again. | The pickup check in the request handler returns `conflict` |
| pickup_too_large | 408 | The pickup is too large. Check the request and try again. | The pickup check in the request handler returns `too_large` |
| pickup_too_many | 409 | The pickup is too many. Check the request and try again. | The pickup check in the request handler returns `too_many` |
| pickup_unknown | 410 | The pickup is unknown. Check the request and try again. | The pickup check in the request handler returns `unknown` |
| pickup_unavailable | 411 | The pickup is unavailable. Check the request and try again. | The pickup check in the request handler returns `unavailable` |
| pickup_stale | 412 | The pickup is stale. Check the request and try again. | The pickup check in the request handler returns `stale` |
| dropoff_missing | 413 | The dropoff is missing. Check the request and try again. | The dropoff check in the request handler returns `missing` |
| dropoff_invalid | 414 | The dropoff is invalid. Check the request and try again. | The dropoff check in the request handler returns `invalid` |
| dropoff_expired | 415 | The dropoff is expired. Check the request and try again. | The dropoff check in the request handler returns `expired` |
| dropoff_locked | 416 | The dropoff is locked. Check the request and try again. | The dropoff check in the request handler returns `locked` |
| dropoff_duplicate | 417 | The dropoff is duplicate. Check the request and try again. | The dropoff check in the request handler returns `duplicate` |
| dropoff_forbidden | 418 | The dropoff is forbidden. Check the request and try again. | The dropoff check in the request handler returns `forbidden` |
| dropoff_conflict | 419 | The dropoff is conflict. Check the request and try again. | The dropoff check in the request handler returns `conflict` |
| dropoff_too_large | 420 | The dropoff is too large. Check the request and try again. | The dropoff check in the request handler returns `too_large` |
| dropoff_too_many | 421 | The dropoff is too many. Check the request and try again. | The dropoff check in the request handler returns `too_many` |
| dropoff_unknown | 422 | The dropoff is unknown. Check the request and try again. | The dropoff check in the request handler returns `unknown` |
| dropoff_unavailable | 423 | The dropoff is unavailable. Check the request and try again. | The dropoff check in the request handler returns `unavailable` |
| dropoff_stale | 424 | The dropoff is stale. Check the request and try again. | The dropoff check in the request handler returns `stale` |
| contract_missing | 425 | The contract is missing. Check the request and try again. | The contract check in the request handler returns `missing` |
| contract_invalid | 426 | The contract is invalid. Check the request and try again. | The contract check in the request handler returns `invalid` |
| contract_expired | 427 | The contract is expired. Check the request and try again. | The contract check in the request handler returns `expired` |
| contract_locked | 428 | The contract is locked. Check the request and try again. | The contract check in the request handler returns `locked` |
| contract_duplicate | 429 | The contract is duplicate. Check the request and try again. | The contract check in the request handler returns `duplicate` |
| contract_forbidden | 400 | The contract is forbidden. Check the request and try again. | The contract check in the request handler returns `forbidden` |
| contract_conflict | 401 | The contract is conflict. Check the request and try again. | The contract check in the request handler returns `conflict` |
| contract_too_large | 402 | The contract is too large. Check the request and try again. | The contract check in the request handler returns `too_large` |
| contract_too_many | 403 | The contract is too many. Check the request and try again. | The contract check in the request handler returns `too_many` |
| contract_unknown | 404 | The contract is unknown. Check the request and try again. | The contract check in the request handler returns `unknown` |
| contract_unavailable | 405 | The contract is unavailable. Check the request and try again. | The contract check in the request handler returns `unavailable` |
| contract_stale | 406 | The contract is stale. Check the request and try again. | The contract check in the request handler returns `stale` |
| document_missing | 407 | The document is missing. Check the request and try again. | The document check in the request handler returns `missing` |
| document_invalid | 408 | The document is invalid. Check the request and try again. | The document check in the request handler returns `invalid` |
| document_expired | 409 | The document is expired. Check the request and try again. | The document check in the request handler returns `expired` |
| document_locked | 410 | The document is locked. Check the request and try again. | The document check in the request handler returns `locked` |
| document_duplicate | 411 | The document is duplicate. Check the request and try again. | The document check in the request handler returns `duplicate` |
| document_forbidden | 412 | The document is forbidden. Check the request and try again. | The document check in the request handler returns `forbidden` |
| document_conflict | 413 | The document is conflict. Check the request and try again. | The document check in the request handler returns `conflict` |
| document_too_large | 414 | The document is too large. Check the request and try again. | The document check in the request handler returns `too_large` |
| document_too_many | 415 | The document is too many. Check the request and try again. | The document check in the request handler returns `too_many` |
| document_unknown | 416 | The document is unknown. Check the request and try again. | The document check in the request handler returns `unknown` |
| document_unavailable | 417 | The document is unavailable. Check the request and try again. | The document check in the request handler returns `unavailable` |
| document_stale | 418 | The document is stale. Check the request and try again. | The document check in the request handler returns `stale` |
| payment_missing | 419 | The payment is missing. Check the request and try again. | The payment check in the request handler returns `missing` |
| payment_invalid | 420 | The payment is invalid. Check the request and try again. | The payment check in the request handler returns `invalid` |
| payment_expired | 421 | The payment is expired. Check the request and try again. | The payment check in the request handler returns `expired` |
| payment_locked | 422 | The payment is locked. Check the request and try again. | The payment check in the request handler returns `locked` |
| payment_duplicate | 423 | The payment is duplicate. Check the request and try again. | The payment check in the request handler returns `duplicate` |
| payment_forbidden | 424 | The payment is forbidden. Check the request and try again. | The payment check in the request handler returns `forbidden` |
| payment_conflict | 425 | The payment is conflict. Check the request and try again. | The payment check in the request handler returns `conflict` |
| payment_too_large | 426 | The payment is too large. Check the request and try again. | The payment check in the request handler returns `too_large` |
| payment_too_many | 427 | The payment is too many. Check the request and try again. | The payment check in the request handler returns `too_many` |
| payment_unknown | 428 | The payment is unknown. Check the request and try again. | The payment check in the request handler returns `unknown` |
| payment_unavailable | 429 | The payment is unavailable. Check the request and try again. | The payment check in the request handler returns `unavailable` |
| payment_stale | 400 | The payment is stale. Check the request and try again. | The payment check in the request handler returns `stale` |
