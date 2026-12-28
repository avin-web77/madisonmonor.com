// cookie params setter and getter
function storeUrlParamsInCookie() {
    let old_cookie_str = getCookie('url_params');
    if(!old_cookie_str) {
        let urlParams = new URLSearchParams(window.location.search); // Отримуємо параметри з URL
        let paramsString = urlParams.toString(); // Перетворюємо на строку
        // Записуємо параметри в куку на 7 днів
        document.cookie = "url_params=" + paramsString + ";path=/;max-age=" + (7 * 24 * 60 * 60);
    }
}

function getCookie(name) {
    let nameEq = name + "=";
    let ca = document.cookie.split(';');
    for (let i = 0; i < ca.length; i++) {
        let c = ca[i].trim();
        if (c.indexOf(nameEq) === 0) return c.substring(nameEq.length, c.length);
    }
    return "";
}

storeUrlParamsInCookie()


