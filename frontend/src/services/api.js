const API_URL =
    import.meta.env.VITE_API_URL ||
    "http://127.0.0.1:5000";


export async function apiRequest(
    endpoint,
    options = {}
) {

    const {
        method = "GET",
        body,
        token,
        signal
    } = options;

    const headers = {};

    if (body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(
        `${API_URL}${endpoint}`,
        {
            method,
            headers,
            signal,
            body: body !== undefined
                ? JSON.stringify(body)
                : undefined
        }
    );

    const data = await response.json().catch(() => null);

    if (!response.ok) {

        const messages = Object.entries(data || {})
            .map(([field, value]) => {

                const message = Array.isArray(value)
                    ? value.join(", ")
                    : typeof value === "object"
                        ? JSON.stringify(value)
                        : value;

                return field === "error" ||
                    field === "detail" ||
                    field === "non_field_errors"
                    ? message
                    : `${field}: ${message}`;
            })
            .join(" | ");

        const error = new Error(
            messages ||
            `Request failed (${response.status})`
        );

        error.status = response.status;

        throw error;
    }

    return data;
}