# Реальные вызовы Context7

Источник — ответы MCP Context7 в этой сессии (сводка, не сырой экспорт).
Сначала выполнялся resolve-library-id, затем query-docs.

1. **OpenCode** `/anomalyco/opencode`, запрос о V2 `execute.after`, `ToolExecuteCompleted`,
   result/content и location. Документация подтвердила регистрацию
   `ctx.tool.hook("execute.after", ...)`, различение completed/error и изменение
   `event.result`. Версия запрашивалась 2.0.30, сервис вернул страницы 2.0.32;
   формы событий дополнительно сверены с установленным SDK 2.0.30 до его удаления.
   Плагин реально работает в текущем OpenCode, что подтверждает JSONL.
2. **MCP TypeScript SDK** `/modelcontextprotocol/typescript-sdk`, запрос о v1
   McpServer/registerTool, Zod inputSchema, structuredContent/isError и stdio client.
   Ответ использован в server.mjs, client.mjs и протокольном тесте.
   Документы пришли для 1.32.2, установлен и проверен SDK 1.32.3.
3. **Zod** `/colinhacks/zod`, запрос о миграции z.record на Zod 4 и ограничениях.
   Получена документация 4.6.7: record требует схемы ключа и значения,
   z.number отклоняет Infinity/NaN, strictObject запрещает лишние свойства.
   Эти формы использованы при устранении обнаруженной npm audit уязвимости Zod 3.

Официальные страницы OpenCode также прочитаны через webfetch:
- https://opencode.ai/docs/build/plugins/server
- https://opencode.ai/docs/mcp-servers
- https://opencode.ai/docs/skills

Context7 нужен не ради статуса connected: его ответы определили используемый API
hook, транспорта MCP и исправление схемы после смены версии зависимости.
