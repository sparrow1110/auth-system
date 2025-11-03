# Система аутентификации и авторизации на основе JWT и RBAC

## Описание проекта

Данный проект представляет собой backend-приложение с собственной системой аутентификации и авторизации, реализованной **без использования встроенных механизмов Django (например, `django.contrib.auth`)**. Вместо этого реализована кастомная модель пользователя, JWT-аутентификация, система ролей и управление доступом на основе **RBAC (Role-Based Access Control)**.

Проект соответствует требованиям тестового задания:  
- Реализована регистрация, вход, выход, обновление профиля, мягкое удаление  
- JWT-токены с чёрным списком  
- Система разграничения прав доступа  
- Mock-объекты бизнес-логики (`products`)  
- API для управления ролями и правилами доступа (только для администратора)

---

## Архитектура системы доступа

### Схема базы данных

```text
User
├── email (уникальный)
├── first_name, last_name, patronymic
├── password_hash (bcrypt)
├── is_active (для мягкого удаления)
└── created_at

Role
├── name (уникальный: admin, manager, user)
└── description

BusinessElement
├── name (уникальный: users, products, shops, orders, rules)
└── description

AccessRule (уникально: role + element)
├── role → Role
├── element → BusinessElement
├── read / read_all
├── create
├── update / update_all
├── delete / delete_all
└── (все bool)

UserRole (многие-ко-многим)
├── user → User
└── role → Role

TokenBlacklist
├── token (уникальный)
├── blacklisted_at
└── expires_at (извлекается из JWT)
```

---

## Принципы авторизации (RBAC)

- **Роли** — группы пользователей с общими правами.
- **Бизнес-элементы** — логические сущности приложения (`users`, `products`, `shops`, `orders`, `rules`).
- **Правила доступа** — определяют, какие действия (`read`, `create`, `update`, `delete`) разрешены для роли над элементом.
- Разделение:
  - `_all` — доступ ко **всем** объектам элемента
  - без `_all` — доступ **только к своим** объектам (по `owner_id`, если бы он был)

> В текущей реализации проверка `owner` не требуется, так как бизнес-объекты — mock.

---

## Функционал

### 1. Пользовательские действия

| Действие       | Endpoint              | Метод | Описание |
|----------------|-----------------------|-------|---------|
| Регистрация    | `/auth/register/`     | POST  | Создаёт пользователя, присваивает роль `user` |
| Вход           | `/auth/login/`        | POST  | Возвращает JWT-токен |
| Выход          | `/auth/logout/`       | POST  | Добавляет токен в чёрный список |
| Профиль        | `/auth/profile/`      | GET   | Возвращает данные пользователя |
| Обновление     | `/auth/profile/`      | PATCH | Изменение ФИО |
| Удаление       | `/auth/profile/`      | DELETE| Мягкое удаление (`is_active = False`) |

---

### 2. Управление доступом (для `admin`)

| Действие       | Endpoint              | Метод | Роль |
|----------------|-----------------------|-------|------|
| Роли           | `/roles/`             | CRUD  | `admin` |
| Правила        | `/rules/`             | CRUD  | `admin` |

> Доступ защищён через `RBACPermission` и `element_name = 'rules'`

---

### 3. Бизнес-объекты (mock)

| Действие       | Endpoint              | Метод | Роль |
|----------------|-----------------------|-------|------|
| Список         | `/products/`          | GET   | `user` (read_all) |
| Детали         | `/products/<id>/`     | GET   | `user` (read) |
| Создание       | `/products/`          | POST  | `user` (create) |
| Обновление     | `/products/<id>/`     | PUT/PATCH | `user` (update) |
| Удаление       | `/products/<id>/`     | DELETE| `user` (delete) |

---

## Аутентификация

- **JWT-токены** (HS256, срок жизни — 24 часа)
- Токен передаётся в заголовке:  
  `Authorization: Bearer <token>`
- При выходе — токен попадает в **чёрный список**
- Middleware проверяет токен и устанавливает `request.user`

---

## Безопасность

- Пароли хранятся в виде **bcrypt-хэша**
- JWT проверяется на валидность и наличие в чёрном списке
- Неактивные пользователи (`is_active=False`) не могут войти
- Ошибки:
  - `401 Unauthorized` — нет/невалидный токен
  - `403 Forbidden` — нет прав на действие

---

## Установка и запуск

### Требования

```txt
Django==5.2.7
djangorestframework==3.15.2
PyJWT==2.9.0
bcrypt==4.2.0
psycopg2-binary==2.9.9
```

### Шаги

1. Склонировать репозиторий
2. Создать `.env` по шаблону `.env.example`
3. Установить зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Применить миграции:
   ```bash
   python manage.py migrate
   ```
5. Загрузить тестовые данные:
   ```bash
   python manage.py seed
   ```
6. Запустить сервер:
   ```bash
   python manage.py runserver
   ```

---

## Тестовые данные

После выполнения команды `python manage.py seed` в базу загружаются:

### Роли
| name     | description       |
|----------|-------------------|
| `admin`  | Администратор     |
| `manager`| Менеджер          |
| `user`   | Пользователь      |

### Бизнес-элементы
| name       |
|------------|
| `users`    |
| `products` |
| `shops`    |
| `orders`   |
| `rules`    |

### Правила доступа

#### Для роли `admin` — **полный доступ** ко всем элементам:
- Все поля (`read`, `read_all`, `create`, `update`, `update_all`, `delete`, `delete_all`) = `True`

#### Для роли `user` — доступ только к `products`:
| Поле          | Значение |
|---------------|----------|
| `read`        | `True`   |
| `create`      | `True`   |
| `update`      | `True`   |
| `delete`      | `True`   |
| `read_all`    | `False`  |
| `update_all`  | `False`  |
| `delete_all`  | `False`  |

> Пользователь может работать **только со своими объектами** (в mock-реализации — все разрешено, так как нет `owner_id`)

### Пользователь
| email               | Пароль     | Роль  |
|---------------------|------------|-------|
| `admin@example.com` | `admin123` | `admin` |

> При регистрации новый пользователь автоматически получает роль `user`.

---

## Примеры запросов

### Регистрация
```bash
POST /auth/register/
{
  "email": "user@example.com",
  "first_name": "Иван",
  "last_name": "Иванов",
  "password": "pass123",
  "password2": "pass123"
}
```

### Вход
```bash
POST /auth/login/
{ "email": "admin@example.com", "password": "admin123" }
→ { "token": "eyJ..." }
```

### Доступ к продуктам
```bash
GET /products/
Authorization: Bearer <token>
→ ["iPhone", "Laptop", "Headphones"]
```

### Управление правилами (admin)
```bash
GET /rules/
Authorization: Bearer <admin_token>
```

---

## Особенности реализации

- **Не используется** `django.contrib.auth`
- **Кастомный middleware** для JWT
- **Мост** между middleware и DRF через `JWTMiddlewareAuthentication`
- **Чёрный список токенов** с автоматическим извлечением `exp`
- **RBACPermission** — проверяет права по методу и пути
- **Mock-ViewSet** для демонстрации авторизации
