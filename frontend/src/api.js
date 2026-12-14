// Тонкий клиент к FastAPI. В dev /api проксируется Vite на 127.0.0.1:8000.
const BASE = (import.meta.env.VITE_API_BASE || '/api').replace(/\/$/, '');

async function readError(response) {
  try {
    const data = await response.json();
    if (typeof data.detail === 'string') return data.detail;
    if (Array.isArray(data.detail)) {
      return data.detail.map((item) => item.msg || JSON.stringify(item)).join('; ');
    }
  } catch {
    // тело не JSON — покажем статус
  }
  return `Ошибка ${response.status}`;
}

async function request(path, options = {}) {
  const response = await fetch(`${BASE}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
  });
  if (!response.ok) throw new Error(await readError(response));
  if (response.status === 204) return null;
  return response.json();
}

function filenameFromDisposition(headerValue) {
  if (!headerValue) return '';
  const utf8 = /filename\*=UTF-8''([^;]+)/i.exec(headerValue);
  if (utf8) {
    try {
      return decodeURIComponent(utf8[1]);
    } catch {
      return utf8[1];
    }
  }
  const plain = /filename="?([^";]+)"?/i.exec(headerValue);
  return plain ? plain[1] : '';
}

async function download(path, payload, fallbackName) {
  const response = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(await readError(response));
  const blob = await response.blob();
  const filename =
    filenameFromDisposition(response.headers.get('Content-Disposition')) || fallbackName;
  return { blob, filename };
}

export function saveBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export const api = {
  // публичное
  getHeaders: () => request('/headers'),
  getApprovers: () => request('/approvers'),
  getDocuments: () => request('/documents'),
  calculate: (payload) =>
    request('/calculate', { method: 'POST', body: JSON.stringify(payload) }),
  preview: (payload) =>
    request('/preview', { method: 'POST', body: JSON.stringify(payload) }),
  previewFile: (payload) => download('/preview-file', payload, 'preview.docx'),
  generate: (payload) => download('/generate', payload, 'document.docx'),
  generateBundle: (payload) => download('/generate-bundle', payload, 'otpusk_documents.zip'),

  // админка (закрыта basic auth на nginx)
  listHeaders: () => request('/admin/headers'),
  createHeader: (payload) =>
    request('/admin/headers', { method: 'POST', body: JSON.stringify(payload) }),
  updateHeader: (id, payload) =>
    request(`/admin/headers/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteHeader: (id) => request(`/admin/headers/${id}`, { method: 'DELETE' }),

  listHolidays: () => request('/admin/holidays'),
  createHoliday: (payload) =>
    request('/admin/holidays', { method: 'POST', body: JSON.stringify(payload) }),
  deleteHoliday: (id) => request(`/admin/holidays/${id}`, { method: 'DELETE' }),

  listApprovers: () => request('/admin/approvers'),
  createApprover: (payload) =>
    request('/admin/approvers', { method: 'POST', body: JSON.stringify(payload) }),
  updateApprover: (id, payload) =>
    request(`/admin/approvers/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteApprover: (id) => request(`/admin/approvers/${id}`, { method: 'DELETE' }),
};
