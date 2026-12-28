function openPopup(){
    localStorage.setItem('isSubscribe', true);
    if (document.getElementById('subscribe_popup')) {
        document.getElementById('subscribe_popup').style.display = 'block';
    }
}

function closePopup(){
    document.getElementById('subscribe_popup').style.display = 'none';
}

window.onload = function () {
    if (!localStorage.getItem('isSubscribe')) {
        setTimeout(function(){
            openPopup();
        }, 5000); // 5 секунд після завантаження сторінки
    }
}

jQuery(function($) {
    $(document).ready(function(){
        $("#subscribe_tup").submit(function(event){
            event.preventDefault();

            let lang = $(this).serializeArray()[0].value;
            let email =  $(this).serializeArray()[1].value;
            let ip = $(this).serializeArray()[2].value;
            const headers = {'X-WP-Nonce': ts_front.nonce };

            jQuery.ajax({
                url: ts_front.ajaxurl, 
                method: 'post',
                data: {
                    action: 'ts_new_subscriber',
                    email: email,
                    lang: lang,
                    ip: ip
                },
                headers: headers,
                success: function (response) {
                    let con = jQuery('#ts-message');
                    con.append(response.message );
                    if(response.status == 'success'){
                        con.addClass('ts-message-success');
                    } else {
                        con.addClass('ts-message-error');
                    }
                    con.removeClass('hidden-ts-message');
                    setTimeout(function(){ closePopup(); }, 2000);
                },
                fail: function (err) {
                    let con = jQuery('#ts-message');
                    con.append(err.message );
                    con.addClass('ts-message-error');
                    con.removeClass('hidden-ts-message');
                    setTimeout(function(){ closePopup(); }, 2000);
                }
            });
        });

        $('#close_popup_tup').on('click', function(){
            closePopup();
        });
    });
});
