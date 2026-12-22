# Сервер Birka: нова версія, повернення назад і відновлення з копії

Для адміністратора, який доглядає за сервером. Продовження сторінки
[про встановлення й щоденну роботу](server-setup-uk.md). Написано
2026-12-22; тут те, що до того дня було лише англійською.

**Команди — ті самі, що в англійських інструкціях**
([сервер](server-runbook.md), [копії](backup-restore-runbook.md)): тест
`backend/tests/unit/test_guide_commands.py` не дає їм розійтися. Якщо текст
десь розходиться, правильна англійська; зміну в кроках роблять в обох.

**На справжньому сервері ще не виконано.** Кожен розділ пройдено на
ноутбуці в Docker, востаннє 2026-12-22
([оновлення й назад](update-across-images-rehearsal-2026-12-22-report.md),
[відновлення](install-restore-rehearsal-2026-12-22-report.md)).

## З чого почати

| Що сталося | Куди |
|---|---|
| Вийшла нова версія | [1. Нова версія](#1-нова-версія) |
| Оновлення зупинилося на помилці | [Якщо оновлення зупинилося](#якщо-оновлення-зупинилося) |
| Після оновлення щось не так, сервер працює | [2. Назад на попередню версію](#2-назад-на-попередню-версію) |
| База на цьому сервері загинула або пошкоджена | [3б](#3б-на-цьому-самому-сервері) |
| Сервера більше немає | [3а](#3а-на-новому-сервері) |
| Сервер просто не відповідає | спершу [«Коли сервер не відповідає»](server-setup-uk.md#коли-сервер-не-відповідає): копію беруть останньою |

Три правила для всіх розділів:
- **Біля команди сказано «не вдалося — зупиніться», і вона не вдалася —
  зупиніться.** Решту блоку не вставляйте: далі команди, які зроблять гірше.
- **Команди виконують із `/srv/birka/infra`.** `BIRKA_RELEASE` живе лише у
  відкритому терміналі: зайшли знову — виконайте рядок `export` ще раз.
- **`<…>` — місце для вашого значення.** Коміт релізу називає розробник; час
  копії — з назви її файла.

## 1. Нова версія

**Коли магазини зачинені,** увечері або вночі (рішення власника
2026-10-03): відкритий застосунок тримає стару версію, доки його не
відкриють знову. Виняток — термінове виправлення безпеки. Спершу прочитайте
звіт релізу: там сказано, чи змінює міграція запис товару або грошей і чи
можна буде повернутися.

```sh
cd /srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C /srv/birka fetch && git -C /srv/birka checkout <коміт нового релізу>   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<домен>/api/v1/ready   # поки API стартує — 502
docker image prune -f && docker builder prune -f --filter until=720h   # те, що лишилося від старих образів
```

Застосунок не відповідає, поки перезапускається: на ноутбуці — від 8 до 19
секунд. `{"status":"ready"}` — оновлення вдалося. Попросіть магазини закрити
Бірку й відкрити знову кнопкою в боті.

**Якщо реліз змінив образ PostgreSQL** (сказано у звіті релізу), спитайте
базу, чи не змінилися правила, за якими вона впорядковує українські назви:

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

`t` — нічого робити не треба. `f` або попередження «collation version
mismatch» — тієї ж ночі перебудуйте індекси, інакше пошук може не бачити
частини товару, і ніхто про це не скаже:

```sh
cd /srv/birka/infra
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
docker compose up -d
```

Якщо `REINDEX` відмовляє («could not create unique index»), зупиніться:
поверніться на попередню версію й покличте розробника.

**Раз на місяць** і після виправлення безпеки в PostgreSQL оновлюйте
інструменти копій:

```sh
docker compose --profile ops build --no-cache ops
```

### Якщо оновлення зупинилося

| Де | Що це означає | Що робити |
|---|---|---|
| `git fetch` або `checkout` | нічого не змінено, є лише нова копія | виправте причину (мережа, доступ до GitHub, назва коміту) і виконайте блок знову. Решту не вставляйте: вона збере стару версію ще раз, і здаватиметься, що оновлено |
| `docker compose pull` | Docker Hub не відповів. Магазини продають на старій версії | спробуйте пізніше або поверніть код: `git checkout` на коміт, що працює |
| `alembic upgrade head` | базу не змінено, стара версія працює | **не виконуйте `up -d`**: новий код на старій базі зупинить магазини. Прочитайте помилку; не виправити одразу — поверніть код на коміт, що працює |
| `up -d`, а `ready` не з’являється за хвилину | `schema` — міграцію не виконано; `database` — база не відповідає | `docker compose ps`, `docker compose logs --since 15m api`; далі таблиця [кроку 8a](server-setup-uk.md#8a-як-дізнатися-що-щось-зламалося) |

## 2. Назад на попередню версію

Є три способи. Беріть перший, який підходить.

| Спосіб | Коли | Що втрачаєте |
|---|---|---|
| **Лише код** | звіт релізу каже, що міграція тільки додавала, або міграції не було | нічого |
| **Код і схема** | звіт релізу каже, що зворотна міграція нічого не губить | нічого; якщо губила б — вона відмовить сама |
| **Усе з копії** | перші два не можна | **усе, записане після копії** |

Не певні — спитайте розробника. Часто швидше й безпечніше дочекатися
виправленої нової версії. Перший сервер встановлюють уже з міграцією `0041`
або новішою, тому правил для давніших тут немає: вони в
[англійській](server-runbook.md#going-back).

Після будь-якого способу попросіть кожен магазин закрити Бірку й відкрити
знову. **Не очищайте дані застосунку на телефонах:** там може бути операція,
яку ще не підтверджено.

### Лише код

```sh
cd /srv/birka/infra
git -C /srv/birka checkout <коміт попереднього релізу>
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<домен>/api/v1/ready
```

### Код і схема

Назву міграції, на яку повертаєтеся, записано поруч із кожною копією.
Потрібна найновіша з тих, що **до** оновлення, — копія, яку зробив перший
рядок оновлення:

```sh
grep -H alembic_revision backups/birka-*Z.json
```

Зворотну міграцію виконує новий код, і лише потім повертають старий:

```sh
docker compose --profile ops run --rm ops       # спершу копія
docker compose --profile ops run --rm --no-deps ops alembic downgrade <міграція попереднього релізу>   # відмовляє — зупиніться
git -C /srv/birka checkout <коміт попереднього релізу>
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # не вдалося — повторюйте: доти новий код працює на старій схемі
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<домен>/api/v1/ready
```

Якщо `downgrade` відмовив, нічого не змінилося: нова версія працює далі. У
базі вже є те, чого стара не вміє зберігати. Лишаються виправлена нова версія
або копія.

### Усе з копії

Це [розділ 3б](#3б-на-цьому-самому-сервері), копія — та, яку зробив перший
рядок оновлення.

## 3. Відновити з нічної копії

**Губиться все, записане після копії:** щонайбільше день. Скажіть власникові
до початку, а не після.

### Відкрити копію

На комп’ютері власника, його ключем. Беріть найновішу ніч, для якої є і
файл `birka-<час>.dump.age`, і `birka-<час>.drill.json` зі словами
`"ok": true`: це означає, що її вже пробували відновити.

```sh
age --decrypt -i birka-backup-key.txt -o birka.dump birka-<час>.dump.age
shasum -a 256 birka.dump        # те саме, що "archive_sha256" у birka-<час>.json
```

| Що каже | Що робити |
|---|---|
| `failed to decrypt and authenticate payload chunk`, або сума інша | цю копію пошкоджено: беріть попередню ніч |
| `no identity matched any of the recipients` | ніч зашифровано давнішим ключем: беріть найновішу після зміни ключа |
| `malformed secret key` або `no secret keys found` | файл ключа скопійовано з помилкою: візьміть його знову з менеджера паролів або флешки |

Передайте копію на сервер однією командою. Так її з першого байта читаєте
лише ви. **Ніколи не кладіть її в `infra/backups/`:** це вся база з іменами й
телефонами, а звідти файли забирає комп’ютер власника.

```sh
ssh <ви>@<сервер> 'umask 077 && cat > ~/birka.dump' < birka.dump
```

### 3а. На новому сервері

1. Підготуйте сервер за [інструкцією встановлення](server-setup-uk.md):
   «Що потрібно», крок 1 із кодом того релізу, на якому працювали магазини
   (можна новішого), і **`.env` із менеджера паролів** замість кроку 2.
   **Міграцію, `scripts.app_role` і крок 4 не виконуйте:** копія
   відновлюється лише в порожню базу.
2. Зберіть і запустіть лише базу:
   ```sh
   export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
   docker compose build
   docker compose --profile ops build ops
   docker compose up -d --wait db
   ```
3. Відновіть. Немає жодного рядка у відповідь — усе вдалося:
   ```sh
   docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
   ```
4. Підніміть схему до коду й дайте ролі застосунку права: у копії їх немає.
   ```sh
   docker compose --profile ops run --rm --no-deps ops alembic upgrade head
   docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
   ```
5. **До запуску — люди:** [«Доступ, змінений після копії»](#доступ-змінений-після-копії).
6. Запустіть і перевірте. Власник входить і відкриває «Залишки».
   ```sh
   docker compose up -d
   curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<домен>/api/v1/ready
   ```
7. **Стерті покупці:** [нижче](#покупці-стерті-після-копії).
8. **Копії на новому сервері.** Доки тут не минула перша ніч, бот і
   «Резервні копії» кажуть, що копій немає:
   ```sh
   mkdir -p backups && sudo chown 10001 backups
   docker compose --profile ops run --rm ops         # перша ніч нового сервера
   docker compose run --rm backup-watch python -m scripts.backup_watch --status   # "OK", код 0
   ```
   Далі cron, користувач лише для читання і комп’ютер власника, як у
   [кроці 8](server-setup-uk.md#8-резервні-копії). Ключ той самий.
9. Видаліть відкриту копію: `rm ~/birka.dump` на сервері й `birka.dump` на
   комп’ютері власника.

### 3б. На цьому самому сервері

База спершу має зникнути, тому порядок інший. Копію вже
[відкрито й передано](#відкрити-копію) в `~/birka.dump`.

1. Збережіть те, що є зараз, зберіть код і зупиніть запис. **Якщо база
   загинула чи пошкоджена, перший `docker compose` пропустіть:** він створив
   би порожню базу й зберіг її як найновішу копію.
   ```sh
   cd /srv/birka/infra
   docker compose --profile ops run --rm ops       # те, що залишаєте
   git -C /srv/birka checkout <коміт релізу, на якому зроблено копію>
   export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
   docker compose pull db caddy   # не вдалося — зупиніться: далі база зникає
   docker compose build && docker compose --profile ops build ops
   docker compose stop api backup-watch            # ніхто не пише
   ```
2. **Поки стару базу ще можна прочитати,** випишіть із неї два списки:
   [зміни доступу](#доступ-змінений-після-копії) і
   [стертих покупців](#покупці-стерті-після-копії). Потім їх узяти нізвідки.
   База загинула — цей крок пропустіть.
3. **Тут база зникає, з усім, що після копії.** Далі копія й права:
   ```sh
   docker compose rm -sf db && docker volume rm birka_db_data   # база й усе, що після копії
   docker compose up -d --wait db
   docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
   docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # у копії прав немає
   ```
4. **До запуску — люди:** [нижче](#доступ-змінений-після-копії).
5. Запустіть і перевірте:
   ```sh
   docker compose up -d
   curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<домен>/api/v1/ready
   ```
6. [Стерті покупці](#покупці-стерті-після-копії), і видаліть `birka.dump` тут
   (`rm ~/birka.dump`) та на комп’ютері власника. Cron і комп’ютер власника
   працюють, як раніше. Якщо база була загинула, зробіть ще першу ніч: 3а,
   крок 8, без `mkdir`.

### Доступ, змінений після копії

Хто де працює, чиї телефони вимкнено і стан магазинів — теж у базі, тож
вертаються такими, як були тієї ночі. **Загублений телефон знову входить,
звільнений знову продає.** Тому це роблять до запуску.

Якщо стару базу ще видно, запитайте в неї. Увійти в базу:

```sh
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB"'
```

```sql
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '<час копії>'
ORDER BY a.created_at;
```

На відновленому сервері, **до `up -d`**, повторіть на слово власника кожну
зміну людей. Першими — вимкнені телефони (`people.signed_out`), по одному
разу на людину:

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by <Telegram ID власника> --telegram-user-id <їхній Telegram ID>
```

Потім ролі, як у [кроці 7](server-setup-uk.md#7-люди). Стан магазину
(заблоковано, в архіві) власник повертає в розділі «Магазини», коли сервер
уже працює.

**Старої бази немає** — прочитайте власникові список, рядок за рядком, і
виправте, що не так. Вимкнених телефонів у ньому не видно: спитайте, чи
губили телефон після тієї ночі. Не певні — вимкніть: людина лише увійде
знову.

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

### Покупці, стерті після копії

Кому вийшов строк, того сервер стирає знову сам, за годину. Кого стерли **на
прохання** після копії, той повернувся: його стирає власник. Якщо стару базу
ще видно, випишіть їх із неї:

```sql
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '<час копії>'
ORDER BY created_at;
```

На відновленому сервері дізнайтеся імена:

```sql
SELECT id, customer_name FROM customer_credit WHERE id IN ('<credit_id>', …);
```

Власник знаходить кожного в розділі «Покупці» й натискає «Стерти дані покупця».
Якщо Бірка каже, що борг не закрито, то його погасили або повернули вже після
копії: спершу запишіть це знову, тоді стирайте. Старої бази немає — власник
повторює, кого пам’ятає.

### Що сказати магазинам

- **Усе, записане після копії, треба внести знову** — із чеків, паперу й
  пам’яті. Як саме записувати, вирішує власник
  ([лист із питаннями](redesign/2026-11-19-owner-pack.md), № 94).
- **Відкрийте Бірку на кожному телефоні.** Операцію, яка не дочекалася
  відповіді, телефон надішле сам, і її буде записано один раз.
- **«… ще не підтверджено» не зникає** — операція стосується того, чого після
  відновлення немає: наприклад, повернення продажу, зробленого після копії.
  Вона тримає цей магазин на цьому телефоні; інші телефони працюють. Даних не
  очищайте, а папір віддайте менеджерові (№ 93 у тому ж листі).
- Чек, який телефон ще показує, не означає, що продаж є: якщо його зробили
  після копії, він зник із рештою.

## Чого тут немає

В англійській, [server-runbook.md](server-runbook.md): правила повернення для
кожної давньої міграції; що саме телефон робить з операцією кожного виду;
[закріплена версія, змінена навмисно](server-runbook.md#a-pinned-version-changed-on-purpose);
[безпека](server-runbook.md#security).
