itmo-tools MCP server
======================

Назначение
- Минимальный локальный MCP-сервер без внешних зависимостей, предоставляет tool make_test для запуска тестов проекта через make.

Установка/запуск
- Локально (только проверка сервера):
  - python3 tools/itmo_tools/server.py
  Сервер ожидает JSON-RPC(via stdio) сообщения MCP-клиента.

Интеграция с OpenCode
- Проектная конфигурация уже добавлена в opencode.json:
  - mcpServers.itmo-tools -> command: python3, args: tools/itmo_tools/server.py
- Проверка загрузки в TUI:
  1) opencode --agent build
  2) /tools — должен появиться сервер itmo-tools и tool make_test

Использование tool make_test
- Вход: { "target": "demo" | "lab" }
- Поведение:
  - demo: make -C practices/practice03/lab/demo test
  - lab:  make -C practices/practice03/lab test
- Выход (json): { ok: boolean, exitCode: number, stdout_tail: string, error?: string }
- Ошибки: неверный target -> ok=false с полем error.

Требования
- Python 3.10+, без сторонних библиотек. make должен быть установлен в системе/WSL.
