# Frontend (React + Vite)

```powershell
npm install
npm run dev     # http://localhost:5173, /api проксируется на 127.0.0.1:8000
npm run build   # dist/ для раздачи через nginx
```

Структура:

- `src/components/GeneratorPage.jsx` — состояние формы, расчёт, вкладки, скачивание
- `src/components/FormPanel.jsx` / `FormExtras.jsx` — левая панель формы
- `src/components/PreviewPanel.jsx` — правая панель с предпросмотром и вкладками
- `src/components/AdminPage.jsx`, `HolidaysPanel.jsx`, `TemplatesPanel.jsx` — админка
- `src/constants.js` — матрица документов (синхронизирована с backend-реестром)
- `src/api.js` — клиент API и скачивание файлов
- `src/utils.js` — форматирование дат, тело запроса
- `src/preview.js` — макет предпросмотра до подключения шаблонов

Предпросмотр: если шаблон `.docx` уже загружен, панель получает готовый файл из
`POST /api/preview-file` и рисует его через `docx-preview` (с выравниванием,
шрифтами и отступами бланка); иначе — встроенный макет с пометкой
«предварительный».
