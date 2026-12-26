Gorchera Plus 0.6.0 | Руководство на русском
Нужен только GorcheraPlus.exe. Панель управления GorcheraProviders.exe необязательна.
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64: сохраните EXE в постоянной папке. Выберите 1 для Codex, 2 для Claude Code или 3 для ручной настройки JSON. Заранее установите нужный CLI, после регистрации перезапустите клиент. По умолчанию используется пример. Команды Python ниже нужны только для запуска из исходников.
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

Все 23 инструмента MCP работают без исходного Gorchera. Второй выбор: Enter — локальная проверка, 1 — Codex, 2 — Claude Code. Для ИИ нужны вход и согласие на расходы. Файлы не отправляются без --share, который передаёт выбранные входы inspect. Есть параллельные задачи и последовательные цепочки. В review проверьте результат и изменения. Одобрение передаёт результат дальше, не меняя исходники. Перед возобновлением interrupted сверьте записи поставщика. Внешний движок нужен лишь для прежнего run --engine.

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

Запускайте команды из корня репозитория с Python 3.11 или новее. Пример не вызывает модели. Проверьте план и замените PLAN_ID на полученный id.

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. Проверка: plan проверяет пути и размеры файлов, а для задач движка — состояние Git, команды и программы. doctor проверяет связь с отдельно установленным движком.

2. Правила: внесите проверенные инструкции в rules. При заданных rules_file и rules_sha256 изменение документа остановит запуск. Автоматического разбора правил нет.

3. Режимы: inspect фиксирует хеши файлов, verify сверяет их с ожидаемыми. Задачи implement, fix и integrate передаются Gorchera.

4. Маршрут: выбирается первый подходящий включённый профиль Codex или Claude. Остаток квоты в реальном времени не запрашивается.

5. Порядок: все задачи из needs должны завершиться успешно. slots ограничивает число одновременных задач движка от 1 до 8.

6. Ошибки: audit группирует ошибки из массива задач JSON. При зависании в submitting перед повтором проверьте записи движка.

7. Расход: ограничиваются объём входных данных в байтах и длина запроса. Отсутствие данных о токенах не означает нулевой расход.

8. Передача: handoff выводит число задач по состояниям и хеш записи запуска. Черновик RepoPlane не отправляется.

9. Рецензирование: review проверяет представленные обоснования, возражения, ответы и имена моделей. Нерешённые вопросы блокируют зависимые задачи. Модели не вызываются.

10. Мониторинг: dashboard на Tk читает локальное состояние каждую секунду. MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

Задачи движка могут быть платными. Список файлов для записи не обеспечивает изоляцию. Используйте только доверенные репозитории. Проверены связь с движком и имитация задач, но не платные вызовы моделей.

https://github.com/BC-0217/Gorchera-Plus
