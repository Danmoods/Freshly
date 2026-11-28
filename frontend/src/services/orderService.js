import { apiRequest } from "./api";


export function getBookingInfo() {

    return apiRequest("/orders/booking-info");
}


export function createOrder(orderData, token) {

    return apiRequest("/orders/", {

        method: "POST",

        body: orderData,

        token
    });
}


export function getCustomerOrders(token) {

    return apiRequest("/orders/", {
        token
    });
}


export function cancelOrder(orderId, token) {

    return apiRequest(`/orders/${orderId}/cancel`, {

        method: "PATCH",

        token
    });
}