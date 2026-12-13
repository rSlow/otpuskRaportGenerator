import { Link, Route, Routes } from 'react-router-dom';

import AdminPage from './components/AdminPage.jsx';
import GeneratorPage from './components/GeneratorPage.jsx';

function NotFound() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>Страница не найдена</h1>
        <Link to="/" className="btn btn--ghost">К генератору</Link>
      </header>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<GeneratorPage />} />
      <Route path="/admin" element={<AdminPage />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
