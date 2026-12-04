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

Чистый checkout:

```sh
git clone --recurse-submodules git@github.com:suenot/chatgpt-auto.git
cd chatgpt-auto
python3 -m venv .venv
.venv/bin/python -m pip install -r mcp/requirements.txt
.venv/bin/python -m camoufox fetch
```

Для первого входа в ChatGPT запустите `.venv/bin/python login.py`.
Репозитории на GitHub (приватные): `suenot/chatgpt-auto`, `suenot/chatgpt-auto-mcp`,
`suenot/chatgpt-auto-website`. URL подмодулей в `.gitmodules` относительные, поэтому
клон по SSH или HTTPS получает их тем же способом. Рабочие файлы (`mode.json`,
`state.json`, `tasks/`, `console/`, `replies/`, профиль браузера) остаются на машине
и в git не попадают.
