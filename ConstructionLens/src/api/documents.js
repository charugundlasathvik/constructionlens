import { client } from './client';

export const documentsApi = {
    list: () => client.get('/documents'),
    upload: (file) => {
        const formData = new FormData();
        formData.append('file', file);
        const role = localStorage.getItem('role') || '';
        return fetch('http://localhost:8000/api/v1/documents/upload', {
            method: 'POST',
            headers: {
                'X-User-Role': role,
            },
            body: formData,
        }).then(async (res) => {
            const data = await res.json();
            if (!res.ok) throw new Error(data?.detail || 'Upload failed');
            return data;
        });
    },
    delete: (id) => {
        const role = localStorage.getItem('role') || '';
        return client.delete(`/documents/${id}`, {
            headers: {
                'X-User-Role': role
            }
        });
    },
    reindex: (id) => {
        const role = localStorage.getItem('role') || '';
        return client.post(`/documents/${id}/reindex`, {}, {
            headers: {
                'X-User-Role': role
            }
        });
    }
};
