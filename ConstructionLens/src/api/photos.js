/**
 * REST API client for Site Photo Management Module.
 */

const BASE_URL = '/api/v1/photos';

export async function fetchPhotos(filters = {}) {
    const params = new URLSearchParams();
    if (filters.category && filters.category !== 'All') params.append('category', filters.category);
    if (filters.user_role && filters.user_role !== 'All') params.append('user_role', filters.user_role);
    if (filters.location) params.append('location', filters.location);
    if (filters.search) params.append('search', filters.search);

    const res = await fetch(`${BASE_URL}?${params.toString()}`);
    if (!res.ok) {
        throw new Error(`Failed to fetch site photos: ${res.statusText}`);
    }
    return res.json();
}

export async function fetchPhotoDashboardStats() {
    const res = await fetch(`${BASE_URL}/dashboard/stats`);
    if (!res.ok) {
        throw new Error(`Failed to fetch photo dashboard stats: ${res.statusText}`);
    }
    return res.json();
}

export async function fetchPhotoById(photoId) {
    const res = await fetch(`${BASE_URL}/${photoId}`);
    if (!res.ok) {
        throw new Error(`Failed to fetch photo details: ${res.statusText}`);
    }
    return res.json();
}

export async function uploadPhoto(formData, userName, userRole) {
    const res = await fetch(`${BASE_URL}/upload`, {
        method: 'POST',
        headers: {
            'X-User-Name': userName || 'Administrator',
            'X-User-Role': userRole || 'PROJECT DIRECTOR',
        },
        body: formData,
    });
    if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || errorData.message || `Upload failed: ${res.statusText}`);
    }
    return res.json();
}

export async function updatePhoto(photoId, payload, userName, userRole) {
    const res = await fetch(`${BASE_URL}/${photoId}`, {
        method: 'PATCH',
        headers: {
            'Content-Type': 'application/json',
            'X-User-Name': userName || 'Administrator',
            'X-User-Role': userRole || 'PROJECT DIRECTOR',
        },
        body: JSON.stringify(payload),
    });
    if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || errorData.message || `Update failed: ${res.statusText}`);
    }
    return res.json();
}

export async function deletePhoto(photoId, userName, userRole) {
    const res = await fetch(`${BASE_URL}/${photoId}`, {
        method: 'DELETE',
        headers: {
            'X-User-Name': userName || 'Administrator',
            'X-User-Role': userRole || 'PROJECT DIRECTOR',
        },
    });
    if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || errorData.message || `Deletion failed: ${res.statusText}`);
    }
    return res.json();
}
