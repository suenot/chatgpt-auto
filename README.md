# ChatGPT Auto Workspace

- [mcp/](mcp/) — Python-сервер `chatgpt-bot`, очередь команд и браузерный воркер.
- [website/](website/) — сайт для разработчиков с описанием алгоритма и справочником по MCP.

```sh
python3 -m http.server 8000 --directory website
```

Откройте [http://localhost:8000](http://localhost:8000).

Существующий LaunchAgent по-прежнему запускает корневой `run.sh`.
Настройки MCP могут использовать корневой `mcp_server.py`. Конфигурация
`mode.json`, браузерный профиль, очередь, результаты и журналы workspace
хранятся в корне. При отдельном checkout MCP данные хранятся рядом с кодом.
Путь можно переопределить переменной `CHATGPT_AUTO_ROOT`.

Для чистого checkout на этом Mac:

```sh
git -c protocol.file.allow=always submodule update --init --recursive
python3 -m venv .venv
.venv/bin/python -m pip install -r mcp/requirements.txt
.venv/bin/python -m camoufox fetch
```

Для первого входа в ChatGPT запустите `.venv/bin/python login.py`.
Git использует два локальных репозитория из `.local-remotes/`. Для клонирования
workspace на другой машине потребуются доступные оттуда remote URL в `.gitmodules`.
