# The phones' driver before and after CodeQL's fix

Before: `phones.mjs` at `2db4c5c6`, as the runs used it. After: as it is now.

| What | Before | After | Same |
|---|---|---|---|
| old till's size L | L · 3 | L · 3 | yes |
| new till's size M | M, вільно 2 | M, вільно 2 | yes |
| a return's line | Оформити повернення: Марсель чорний чорний · 48, 1 шт. | Оформити повернення: Марсель чорний чорний · 48, 1 шт. | yes |
| paper return's button | З паперу · Повернути покупцю 1 500,00 грн | З паперу · Повернути покупцю 1 500,00 грн | yes |
| a debt | Відкрити борг: Ірина Винна, 900 грн | Відкрити борг: Ірина Винна, 900 грн | yes |
| payment recorded (no-break spaces) | Внесок 200,00 грн з паперу записано. / Внесок 200,00 грн з паперу записано вчора. | Внесок 200,00 грн з паперу записано. / Внесок 200,00 грн з паперу записано вчора. | yes |
| payment held | Внесок ще не підтверджено | Внесок ще не підтверджено | yes |

After, `{"starts": "L.·"}` finds 0 button(s): the dot is not a pattern.

Errors after:
- a button that is not there: ok=False, «locator.click: Timeout 300ms exceeded.»;
- an op that does not exist: ok=False, «no such op: nope».

**Every case the same.**
