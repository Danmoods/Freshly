import { apiRequest } from "./api";


export function getDashboard(token) {

    return apiRequest("/admin/dashboard", {
        token
    });
}


export function getCustomers(token) {

    return apiRequest("/admin/customers", {
        token
    });
}


export function getAllOrders(token) {

    return apiRequest("/admin/orders", {
        token
    });
}


export function getAdminOrder(orderId, token) {

    return apiRequest(`/admin/orders/${orderId}`, {
        token
    });
}


export function updateOrderStatus(orderId, status, token) {

    return apiRequest(`/admin/orders/${orderId}/status`, {

        method: "PATCH",

        body: { status },

        token
    });
}


export function getUpcomingDeliveries(token) {

    return apiRequest("/admin/deliveries", {
        token
    });
}


export function getAllFeedback(token) {

    return apiRequest("/admin/feedback", {
        token
    });
}


export function getFeedbackStats(token) {

    return apiRequest("/admin/feedback/stats", {
        token
    });
}