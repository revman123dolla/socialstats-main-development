
$(document).ready(function () {
    $('.profile-row').click(function () {
        var memberId = $(this).data('member-id');
        
        var form = $('<form>', {
            method: 'POST',
            action: '{{ url_for("admin_profile_page") }}' + '?admin_profile_data=' + memberId
        });

        form.appendTo('body').submit();
    });
});
