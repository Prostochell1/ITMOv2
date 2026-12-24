# Собственный MCP — вызовы агента

В этой сессии `functions.execute` нашёл namespace `moon-mining` через search,
затем реально вызвал `tools['moon-mining'].validate_contract_parameters` дважды.
Ниже краткая запись наблюдаемых входов и ответов; это не автоматически созданный лог.
Полные вызовы доступны в чате. Каталог точно соответствует fixture skill (maxShips=2).

## Корректный вход

```json
{
  "contractType": "time", "limit": "6,5", "beltName": "Пояс A",
  "ore": "Veldspar", "distance": "0,5", "ships": ["Venture"],
  "placement": "shared", "taxPercent": "5,5",
  "prices": { "Tritanium": "0,0", "Pyerite": "" }
}
```

Ответ:

```json
{
  "valid": true, "errors": {},
  "request": {
    "contractType": "time", "limit": 6.5, "beltName": "Пояс A",
    "ore": "Veldspar", "distance": 0.5, "ships": ["Venture"],
    "placement": "shared", "taxPercent": 5.5,
    "prices": { "Tritanium": 0, "Pyerite": null }
  }
}
```

## Ошибочный вход

Те же параметры, но `limit: "1,2,3"` и `ships: ["Unknown"]`.

```json
{
  "valid": false,
  "errors": {
    "limit": "Укажите число больше нуля и не больше 10000.",
    "ships": "Выберите корабли из каталога."
  },
  "request": null
}
```

Это реальный ошибочный вход, обработанный tool, а не демонстрация одного подключения.
Неправильный **тип** ships и работа после ошибки отдельно проверены реальным
SDK stdio клиентом; машинный отчёт — `mcp-stdio-demo.json`.
