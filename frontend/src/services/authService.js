import { apiRequest } from "./api";


export function registerCustomer(customerData) {

    return apiRequest("/customers/register", {
        method: "POST",
        body: customerData
    });
}


export function loginCustomer(credentials) {

    return apiRequest("/auth/login", {
        method: "POST",
        body: credentials
    });
}


export function getCurrentCustomer(token) {

    return apiRequest("/auth/me", {
        token
    });
}


export function logoutCustomer(token) {

    return apiRequest("/auth/logout", {
        method: "POST",
        token
    });
}