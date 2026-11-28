import { apiRequest } from "./api";


export function getProducts() {

    return apiRequest("/products/");
}


export function getProduct(productId) {

    return apiRequest(`/products/${productId}`);
}


export function createProduct(productData, token) {

    return apiRequest("/products/", {

        method: "POST",

        body: productData,

        token
    });
}


export function updateProduct(productId, productData, token) {

    return apiRequest(`/products/${productId}`, {

        method: "PATCH",

        body: productData,

        token
    });
}


export function archiveProduct(productId, token) {

    return apiRequest(`/products/${productId}`, {

        method: "DELETE",

        token
    });
}