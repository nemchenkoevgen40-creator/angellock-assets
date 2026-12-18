# LOKUM — убрать дубли Meta Pixel в GTM (контейнер GTM-TF2MPH6F)

## Что сейчас происходит (проверено в браузере 18.12.2026)

Tilda сама отправляет в пиксель события магазина с правильными ID товаров:
`ViewContent`, `AddToCart`, `InitiateCheckout`, `Purchase` — `content_ids` = uid товара или варианта из Tilda.

Поверх этого GTM добавляет копии:

| Событие на сайте | Что уходит в Meta сейчас | Должно быть |
|---|---|---|
| Открытие страницы | PageView ×2 (тег PageView + общий тег на gtm.dom) | PageView ×1 |
| Просмотр товара | ViewContent (Tilda) + лишнее `viewProduct` | ViewContent ×1 |
| В корзину | AddToCart (Tilda) + AddToCart без товара (GTM) + лишнее `addToCart` | AddToCart ×1 |
| Покупка | Purchase (Tilda) + Purchase (GTM) + Purchase (общий тег) | Purchase ×1 |

## Что сделать в GTM (5 минут)

1. Откройте tagmanager.google.com → контейнер **GTM-TF2MPH6F** → «Теги».
2. **Приостановите** (Pause, не удаляйте) три тега типа «Facebook Pixel»:
   - тег с **Event Name = Variable** (event name из таблицы соответствий, «Use GA4 ecommerce» включено);
   - тег со стандартным событием **AddToCart**;
   - тег со стандартным событием **Purchase**.
3. Тег **PageView** (срабатывает на Initialization — All Pages) **оставьте**.
4. Нажмите «Отправить» → «Опубликовать».

GA4-теги (`add_to_cart`, `purchase`, Google tag G-L6WSTKFHX0) не трогайте, они идут в Google Analytics, не в Meta.

## Проверка после публикации

Events Manager → пиксель «LOKUM HOME — Web Pixel» → «Тестовые события» → откройте сайт:
на странице товара должно прийти ровно по одному `PageView` и `ViewContent`, после кнопки «В кошик» — один `AddToCart`, все с `content_ids`.
