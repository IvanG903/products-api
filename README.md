# Products API: учебен проект за Git, GitHub, Pull Request и CI/CD

Малко REST API на Python (FastAPI). Чрез него минаваш сам през пълния работен цикъл на програмиста:
**промяна → branch → commit → pull request → автоматични тестове (CI) → review → merge → build → версия → deploy (CD)**.

Командите са за **Windows PowerShell**. Изпълнявай ги в терминала на VS Code (Ctrl+`).

```
products-api/
├── app/main.py          ← самото API
├── tests/test_api.py    ← автоматичните тестове
├── requirements*.txt    ← нужните библиотеки
└── steps/               ← файлове, които ще добавяш постепенно (по стъпки)
```

---

## Стъпка 1: Подготовка (еднократно)

1. Направи акаунт на https://github.com.
2. Инсталирай Git: https://git-scm.com/download/win (настройките по подразбиране са наред).
3. Кажи на Git кой си (използва се в историята на промените):
   ```powershell
   git config --global user.name "Ivan Georgiev"
   git config --global user.email "твоят-имейл-от-github@example.com"
   git config --global init.defaultBranch main
   ```
4. Провери:
   ```powershell
   git --version
   py -3.15 --version
   ```

> Ако лаптопът е служебен и не ти дава да инсталираш Git, попитай IT. Без Git не става.

---

## Стъпка 2: Първа версия и първи commit

### 2.1. Пусни проекта локално
Разархивирай папката, например в `C:\Users\<ти>\Projects\products-api`, и я отвори във VS Code.

```powershell
py -3.15 -m venv .venv                 # изолирана среда за библиотеките на проекта
.venv\Scripts\Activate.ps1             # активиране (в началото на реда се появява (.venv))
pip install -r requirements-dev.txt
pytest -v                              # трябва да видиш 4 passed
uvicorn app.main:app --reload          # стартира API-то
```
Отвори http://127.0.0.1:8000/docs. Там е интерактивната документация, от която можеш да пробваш всеки endpoint. Спираш сървъра с Ctrl+C.
> **Какво прави `--reload`:** сървърът следи файловете и се рестартира сам при всяко запазване (Ctrl+S).
> Така промените в кода се виждат веднага, без да спираш и пускаш сървъра ръчно.
> Използва се само при разработка, не и в production.
> Пробвай: смени `"Mouse"` на `"Wireless Mouse"` в `app/main.py`, запази и изпълни заявката отново в `/docs`.
> Ако `Activate.ps1` даде грешка за „execution policy“, изпълни веднъж:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2. Качи кода в GitHub
1. В GitHub: **New repository** → име `products-api` → **Public** → **НЕ** слагай отметки за README и .gitignore → **Create**.
2. В терминала (в папката на проекта):
   ```powershell
   git init
   git add .
   git status                    # виж какво ще влезе в commit-а (.venv не трябва да го има)
   git commit -m "Initial version of Products API v1.0.0"
   git remote add origin https://github.com/<твоето-име>/products-api.git
   git push -u origin main
   ```
   При първия push Git ще отвори прозорец за вход в GitHub.
3. Презареди страницата на репозиторито и виж кода си.

**Какво научи:** `init`, `add` (подготвя промени), `commit` (записва ги в историята), `push` (качва ги в GitHub).

---

## Стъпка 3: CI (автоматична проверка при всяка промяна)

### 3.1. Добави pipeline
```powershell
mkdir .github\workflows
copy steps\step3-ci\ci.yml .github\workflows\ci.yml
git add .github
git commit -m "Add CI pipeline"
git push
```
В GitHub отвори таб **Actions**. Ще видиш как се пуска *CI*: инсталира Python, проверява стила и пуска тестовете. Отвори го и разгледай всяка стъпка.

### 3.2. Защити `main`
**Settings → Branches → Add branch ruleset** (или *Add rule*):
- Target: `main`
- ✅ **Require a pull request before merging**
- ✅ **Require status checks to pass** → добави проверката `test`
- ✅ **Block force pushes**

Оттук нататък **никой (и ти също) не може да push-ва директно в main**. Всичко минава през pull request с зелен CI. Точно така работят екипите.

---

## Стъпка 4: Реална промяна през Pull Request ⭐ (най-важната)

**Задача:** продуктите да имат цена (`price`), а списъкът да може да се филтрира: `GET /api/v1/products?max_price=100`.

### 4.1. Нов branch
```powershell
git checkout main
git pull                                  # винаги започвай от най-новата версия
git checkout -b feature/price-filter
```

### 4.2. Направи промяната
Опитай първо сам: добави `price: float` в `Product`, цени на трите продукта и параметър `max_price` във `list_products`. Добави и тест.

<details>
<summary>Покажи решението</summary>

`app/main.py`:
```python
class Product(BaseModel):
    id: int
    name: str
    price: float


PRODUCTS: list[Product] = [
    Product(id=1, name="Laptop", price=1500.0),
    Product(id=2, name="Mouse", price=25.0),
    Product(id=3, name="Keyboard", price=80.0),
]


@app.get("/api/v1/products")
def list_products(max_price: float | None = None) -> list[Product]:
    if max_price is None:
        return PRODUCTS
    return [p for p in PRODUCTS if p.price <= max_price]
```

`tests/test_api.py`: добави най-отдолу:
```python
def test_filter_by_max_price():
    response = client.get("/api/v1/products?max_price=100")
    assert response.status_code == 200
    names = [p["name"] for p in response.json()]
    assert names == ["Mouse", "Keyboard"]
```
</details>

Провери локално:
```powershell
pytest -v
ruff check .
```

### 4.3. Commit и push на branch-а
```powershell
git add .
git commit -m "Add price field and max_price filter"
git push -u origin feature/price-filter
```

### 4.4. Отвори Pull Request
В GitHub ще се появи жълта лента **Compare & pull request** → натисни я.
- Заглавие: `Add price filter to products endpoint`
- Описание: какво променяш и защо. Как да се тества: `/api/v1/products?max_price=100`.
- **Create pull request**.

Виж как CI се пуска сам в долната част на PR-а.

### 4.5. Счупи го нарочно 🔴
В `tests/test_api.py` смени `assert len(response.json()) == 3` на `== 4`, после commit и push. В PR-а:
- CI става **червен**;
- бутонът **Merge е блокиран**;
- в Actions прочети точно къде и защо се е провалил тестът.

Върни `3`, commit и push. CI става **зелен**.

### 4.6. Review и merge
- Таб **Files changed**: разгледай промените. Кликни на `+` до ред и остави коментар (така изглежда code review).
- **Squash and merge** → **Confirm**. Всички commit-и от branch-а стават един чист commit в `main`.
- **Delete branch**.

Локално:
```powershell
git checkout main
git pull
git branch -d feature/price-filter
```

**Какво научи:** branch, PR, CI като „пазач“, review, merge. Това е 80% от ежедневната работа в екип.

---

## Стъпка 5: Build (Docker image)

Направи го отново през PR: branch `feature/docker-build`.
```powershell
git checkout -b feature/docker-build
copy steps\step5-build\Dockerfile Dockerfile
copy steps\step5-build\build.yml .github\workflows\build.yml
git add .
git commit -m "Add Dockerfile and build pipeline"
git push -u origin feature/docker-build
```
PR → зелен CI → merge. След merge-а в **Actions** ще тръгне и *Build*. Той build-ва Docker image и го публикува. Готовият пакет ще видиш в репозиторито, вдясно под **Packages**.

> Ако имаш Docker Desktop, можеш да пробваш и локално:
> `docker build -t products-api .` и после `docker run -p 8000:8000 products-api`

**Какво научи:** разликата между *код* и *артефакт* (image), който може да се пусне навсякъде по един и същи начин.

---

## Стъпка 6: Версии и Releases

Семантично версиониране **MAJOR.MINOR.PATCH**:
| Промяна | Пример | Нова версия |
|---|---|---|
| Поправка на грешка | грешен статус код | 1.1.0 → **1.1.1** |
| Нова функционалност, без да чупи старото | филтър `max_price` | 1.0.0 → **1.1.0** |
| Промяна, която чупи клиентите | смяна на формата на отговора | 1.x → **2.0.0** |

### 6.1. Release 1.1.0
1. С PR смени `API_VERSION = "1.1.0"` в `app/main.py` и направи merge.
2. GitHub → **Releases → Draft a new release** → *Choose a tag* → напиши `v1.1.0` → *Create new tag* → **Generate release notes** → **Publish**.
3. В Actions ще тръгне *Build* и ще публикува image с етикет `1.1.0`.

### 6.2. Breaking change, направен правилно
Задача: новият клиент иска цената в стотинки (`price_cents: int`). Ако просто смениш `/api/v1`, **чупиш всички стари клиенти**. Затова:
- оставяш `/api/v1/products` непроменен;
- добавяш **`/api/v2/products`** с новия формат (отделен модел `ProductV2`);
- пишеш тестове и за двете версии;
- PR → merge → release `v2.0.0`.

---

## Стъпка 7: CD (автоматичен deploy)

1. Направи акаунт на https://render.com (вход с GitHub).
2. **New → Web Service** → избери `products-api` → Runtime: **Docker** → Instance type: **Free** → Create.
3. След няколко минути получаваш адрес от вида `https://products-api-xxxx.onrender.com/docs`.
4. Render по подразбиране прави **auto-deploy при всеки merge в main**. Направи малка промяна през PR (например нов продукт) и виж как сама излиза онлайн.

> Безплатният план „заспива“ при неактивност. Първата заявка след пауза отнема около 30–50 сек.

### Rollback (връщане на лоша промяна)
```powershell
git checkout main
git pull
git checkout -b revert/bad-change
git revert <commit-hash>      # hash-а виждаш с: git log --oneline
git push -u origin revert/bad-change
```
→ PR → merge → автоматичен deploy на поправената версия. Историята остава непокътната.

---

## Стъпка 8: Бонуси

- **Dependabot**: `copy steps\step8-extras\dependabot.yml .github\dependabot.yml` (през PR). Всяка седмица ще ти отваря PR-и за обновяване на библиотеките, които минават през твоя CI.
- **Badge в README**: най-отгоре добави
  `![CI](https://github.com/<твоето-име>/products-api/actions/workflows/ci.yml/badge.svg)`
- **Merge конфликт (упражнение)**: направи два branch-а от `main`, промени **един и същи ред** в `app/main.py` по различен начин в двата и опитай да merge-неш втория PR след първия. GitHub ще покаже конфликт. Разреши го във VS Code (*Accept Current / Incoming / Both*).

---

## Мини речник

| Термин | Какво е |
|---|---|
| **commit** | записана промяна в историята, със съобщение |
| **branch** | отделна линия на работа, без да пипаш `main` |
| **pull request (PR)** | искане промените от branch да влязат в `main`; там става review и CI |
| **CI** (Continuous Integration) | автоматични тестове и проверки при всяка промяна |
| **CD** (Continuous Delivery/Deployment) | автоматично публикуване на одобрената версия |
| **build / артефакт** | готов за пускане пакет (тук Docker image) |
| **tag / release** | „снимка“ на кода с номер на версия |
| **revert** | нов commit, който отменя стар, без да трие историята |
