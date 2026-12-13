# Rehearsal: restoring for real while two phones keep a sale, each first signed in after the night — the first run

> **First run; its full log was lost.** Started 2026-12-13 about 01:36 Kyiv at main, `1a8a2bb`. Two of its checks
> did not hold. One was the script's: the people's rows are listed by Telegram id, Ліна's first, and the check took
> the first row for Віра's; the rows themselves show Віра's id as before and Ліна's new. The other is the finding,
> the same in the second run: Ліна's kept sale was never sent to the new server. Its `rehearsal.md` was overwritten
> by mistake when the corrected script was started (a note like this one failed to write first, and the run went
> on), and that run was stopped at once. What is below are the lines of the first run as they were read before
> that, copied as they were. The corrected run: [rehearsal.md](rehearsal.md).

- held: the API runs `1a8a2bb`
- held: the owner's computer holds birka-20261212T233840Z: no sale; Віра has her row, Ліна none (`700000431 b9310189-0f42-46de-af1c-a560c35f72b9`)

The phones' kept sales, by key: {'vira': ['birka:sale-pending:69aef4c7-db64-4b63-9af6-97e82e5aab31:b9310189-0f42-46de-af1c-a560c35f72b9:d7dd5d01-bd8f-4580-9649-5a7479b32726'], 'lina': ['birka:sale-pending:69aef4c7-db64-4b63-9af6-97e82e5aab31:21f681ac-7078-4091-8ec4-74acdc3f9df5:d7dd5d01-bd8f-4580-9649-5a7479b32726']}

- held: 01:38:46 Віра's and Ліна's sales recorded on the old server, each answer lost, each kept: «Продаж ще не підтверджено»; the old server holds 2 sales
- held: 7: nobody erased; 8: Ліна's grant alone, Віра's first sign-in no line
- held: restoring for real's steps 1-2: `birka-20261212T233840Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

The people's rows: old `700000405 21f681ac-7078-4091-8ec4-74acdc3f9df5, 700000431 b9310189-0f42-46de-af1c-a560c35f72b9`; new `700000405 506d076a-18c4-44f8-ab58-fb91b60bcfe0, 700000431 b9310189-0f42-46de-af1c-a560c35f72b9`

- DID NOT HOLD: the new server runs `1a8a2bb`, the night's sales (0); Віра's row as before; Ліна's made again with a new id

Віра's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps []

- held: Віра's sale sent once to the new server and recorded once (1 sale); her phone keeps nothing; no sign-in asked: sent ['POST /api/v1/sales 201']

# Part 5. Ліна's page back on the network; then the app opened again from the bot

Ліна's page back on the network: it asked ['GET /api/v1/cash/drawer 401', 'GET /api/v1/ready 200', 'GET /api/v1/stock-locations 401', 'GET /api/v1/catalog/stock-options 401', 'POST /api/v1/sales 401']; it says `Бірка Вхід через Telegram Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.`; keeps ['birka:sale-pending:69aef4c7-db64-4b63-9af6-97e82e5aab31:21f681ac-7078-4091-8ec4-74acdc3f9df5:d7dd5d01-bd8f-4580-9649-5a7479b32726']

- held: Ліна's token refused (401): «Сесію завершено…», «Незавершене збережено.»

Ліна's page opened again: it asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Ліна Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 10 L 6 XL 12 Лоран шоколад шоколад M 12 L 22 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`; keeps ['birka:sale-pending:69aef4c7-db64-4b63-9af6-97e82e5aab31:21f681ac-7078-4091-8ec4-74acdc3f9df5:d7dd5d01-bd8f-4580-9649-5a7479b32726']; the new server holds 1 sales, Ліна's: `0`

- held: opened again from the bot, Ліна is signed in
- DID NOT HOLD: Ліна's kept sale sent once to the new server and recorded once (1 sales); her phone keeps nothing (keeps ['birka:sale-pending:69aef4c7-db64-4b63-9af6-97e82e5aab31:21f681ac-7078-4091-8ec4-74acdc3f9df5:d7dd5d01-bd8f-4580-9649-5a7479b32726'])

The pages' console errors: {'vira': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()']}

## Findings

- the new server runs `1a8a2bb`, the night's sales (0); Віра's row as before; Ліна's made again with a new id
- Ліна's kept sale sent once to the new server and recorded once (1 sales); her phone keeps nothing (keeps ['birka:sale-pending:69aef4c7-db64-4b63-9af6-97e82e5aab31:21f681ac-7078-4091-8ec4-74acdc3f9df5:d7dd5d01-bd8f-4580-9649-5a7479b32726'])
