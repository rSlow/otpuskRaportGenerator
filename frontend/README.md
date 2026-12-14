# Frontend (React + Vite)

```powershell
npm install
npm run dev     # http://localhost:5173, /api проксируется на 127.0.0.1:8000
npm run build   # dist/ для раздачи через nginx
```

Структура:

- `src/components/GeneratorPage.jsx` — состояние формы, расчёт, вкладки, скачивание;
  данные формы сохраняются в `localStorage` и восстанавливаются после перезагрузки
  (кнопка «Сбросить» очищает)
- `src/components/FormPanel.jsx` / `FormExtras.jsx` — левая панель формы
- `src/components/PreviewPanel.jsx` — правая панель с предпросмотром и вкладками
- `src/components/AdminPage.jsx`, `HolidaysPanel.jsx`, `TemplatesPanel.jsx` — админка
- `src/constants.js` — матрица документов (синхронизирована с backend-реестром)
- `src/api.js` — клиент API и скачивание файлов
- `src/utils.js` — форматирование дат, тело запроса
- `src/preview.js` — макет предпросмотра до подключения шаблонов

Предпросмотр: сервер отдаёт готовый `.docx` из `POST /api/preview-file`
(без строгой валидации). Для браузера подчёркнутые табы бланка заменяются
на линии из неразрывных пробелов — docx-preview не умеет табуляцию,
поэтому иначе линии превращаются в штрихи. Файл рисуется через
`docx-preview`; если шаблона нет — встроенный макет с пометкой
«предварительный».
